"""Offline installation checks. Use only disposable directories and synthetic packages."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "integrations"))
import setup
sys.path.insert(0, str(ROOT))
import integrate


def fixture(folder, name):
    target = setup.location(folder, name)
    setup.write(target / setup.ENTRY[name], b"fixture")
    (target / setup.ENTRY[name]).chmod(0o755)
    setup.write(target / "support.txt", b"content")


class SetupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "clean runtime"

    def test_empty_diagnosis_is_read_only(self):
        result = subprocess.run([sys.executable, "-I", "-B", setup.__file__, "--json",
                                 "--runtime", self.root], capture_output=True)
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        self.assertEqual(set(data["packages"].values()), {"missing"})
        self.assertEqual(len(data["packages"]), 7)
        self.assertEqual(set(data["remedies"]), set(setup.PACKAGES))
        self.assertFalse(self.root.exists())

    def test_redirected_target(self):
        self.root.mkdir()
        target = self.root / "lemo"
        try:
            target.symlink_to(self.root.parent, target_is_directory=True)
        except OSError:
            # Windows without symlink privileges still checks the redirect guard.
            with patch.object(Path, "is_symlink", return_value=True):
                self.assertEqual(setup.state(self.root, "lemo"), "redirected")
        else:
            self.assertEqual(setup.state(self.root, "lemo"), "redirected")

    def test_preflight_preserves_legacy_folder(self):
        fixture(self.root, "pandoc")
        result = subprocess.run([sys.executable, "-I", "-B", setup.__file__, "pandoc",
                                 "--runtime", self.root], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / "pandoc/support.txt").read_bytes(), b"content")

    def test_reuse_and_drift(self):
        with patch.object(setup, "unpack", side_effect=fixture) as fetch:
            for name in setup.PACKAGES:
                with self.subTest(name=name):
                    self.assertEqual(setup.install(self.root, name), "installed")
                    self.assertEqual(setup.install(self.root, name), "reused")
                    folder = setup.location(self.root, name)
                    (folder / "support.txt").write_bytes(b"changed")
                    self.assertEqual(setup.state(self.root, name), "changed")
                    with self.assertRaises(ValueError):
                        setup.install(self.root, name)
                    self.assertEqual((folder / "support.txt").read_bytes(), b"changed")
            self.assertEqual(fetch.call_count, 7)

    def test_failure_is_retryable(self):
        def interrupt(stage, name):
            fixture(stage, name)
            raise OSError("interrupted")
        with patch.object(setup, "unpack", side_effect=interrupt):
            with self.assertRaises(OSError):
                setup.install(self.root, "pandoc")
        self.assertEqual(list(self.root.iterdir()), [])
        with patch.object(setup, "unpack", side_effect=fixture):
            self.assertEqual(setup.install(self.root, "pandoc"), "installed")

    def test_legacy_and_corrupt_receipts(self):
        fixture(self.root, "archify")
        folder = self.root / "archify"
        self.assertEqual(setup.state(self.root, "archify"), "unmanaged")
        with self.assertRaises(ValueError):
            setup.install(self.root, "archify")
        (folder / setup.RECEIPT).write_text("bad")
        self.assertEqual(setup.state(self.root, "archify"), "unreadable")
        (folder / setup.RECEIPT).write_text('{"pin":"old"}')
        self.assertEqual(setup.state(self.root, "archify"), "outdated")
        (folder / setup.ENTRY["archify"]).unlink()
        self.assertEqual(setup.state(self.root, "archify"), "incomplete")

    def test_paths_and_browser(self):
        browser = self.root.parent / "test browser"
        browser.write_bytes(b"fixture")
        browser.chmod(0o755)
        with patch.dict(os.environ, {"NEIN_RUNTIME": str(self.root), "NEIN_BROWSER": str(browser)}):
            self.assertEqual(setup.runtime_path(), self.root)
            self.assertEqual(setup.runtime_path(self.root.parent), self.root.parent)
            self.assertEqual(setup.browser(), browser)
            with patch.object(os, "access", return_value=False):
                self.assertIsNone(setup.browser())
            self.assertIsNone(setup.browser(self.root / "absent"))
        for path in [ROOT, ROOT / "runtime", ROOT.anchor]:
            self.assertRaises(ValueError, setup.runtime_path, path)

    def test_scoped_prerequisites(self):
        with patch.object(setup, "node_ok", return_value=False), patch.object(setup, "browser", return_value=None):
            report = setup.diagnose(self.root, ["lemo"])
            self.assertNotEqual(report["checks"]["node"], "ready")
            self.assertNotEqual(report["checks"]["browser"], "ready")
            self.assertNotIn("node", setup.diagnose(self.root, ["pandoc"])["checks"])

    def test_glibc_floor(self):
        for family, version, expected in [("glibc", "2.28", True), ("glibc", "2.27", False),
                                          ("musl", "1.2", False), ("", "", False)]:
            with patch.object(setup.platform, "libc_ver", return_value=(family, version)):
                self.assertEqual(setup.linux_supported(), expected)

    def test_executable_permissions(self):
        with patch.object(setup, "unpack", side_effect=fixture):
            setup.install(self.root, "pandoc")
        with patch.object(os, "access", return_value=False):
            self.assertEqual(setup.state(self.root, "pandoc"), "not-executable")
            self.assertRaises(ValueError, setup.install, self.root, "pandoc")

    def test_native_variants(self):
        native = setup.native
        for system, arch, expected in [("win32", "AMD64", "windows-x64"),
                                       ("linux", "x86_64", "linux-x64"),
                                       ("darwin", "arm64", "macos-arm64"),
                                       ("darwin", "x86_64", None), ("linux", "aarch64", None)]:
            with patch.object(sys, "platform", system), patch.object(native.platform, "machine", return_value=arch):
                self.assertEqual(native.target(), expected)
                if expected is None:
                    self.assertRaises(ValueError, native.resolve, "pandoc", native.LOCKS / "pandoc.json")
                    continue
                for name in setup.PYTHON_TOOLS:
                    path = native.LOCKS / (name + ".json")
                    files = native.resolve(name, path)["files"]
                    original = json.loads(path.read_bytes())["files"]
                    self.assertEqual(len(files), len(original))
                    for old, new in zip(original, files):
                        self.assertEqual(old["wheel"].split("-")[:2], new["wheel"].split("-")[:2])
                        self.assertTrue(new["url"].endswith("/" + new["wheel"]))
                        self.assertRegex(new["sha256"], r"^[0-9a-f]{64}$")
                ff = native.resolve("lemo", setup.HERE / "lemo-opuscar/dependencies.json")
                self.assertIn({"linux": "manylinux", "win32": "win_amd64", "darwin": "arm64"}[system],
                              ff["ffmpeg_wheel"]["url"])
                self.assertIn({"linux": "linux-amd64", "win32": "windows", "darwin": "arm64-macOS"}[system],
                              native.resolve("pandoc", native.LOCKS / "pandoc.json")["url"])

    def test_plan_all_integrations(self):
        with patch.object(setup, "supported", return_value=True), patch.object(setup, "node_ok", return_value=True), \
                patch.object(setup, "browser", return_value=Path(sys.executable)), \
                patch.object(setup.importlib.util, "find_spec", return_value=True):
            for tool in integrate.IDS:
                result = integrate.plan(tool, self.root)
                self.assertFalse(result["executed"])
                self.assertEqual(result["skill"], tool)
                if tool in integrate.PACKAGES:
                    package = integrate.PACKAGES[tool]
                    self.assertEqual(result["dependencies"]["packages"], {package: "missing"})
                    self.assertEqual(result["setup"][4:], [package, "--runtime", str(self.root)])
                else:
                    self.assertIsNone(result["setup"])
                    self.assertTrue(result["dependencies"]["ready"])
        self.assertFalse(self.root.exists())

    def test_plan_respects_scope(self):
        with patch.object(setup, "diagnose", side_effect=AssertionError):
            choice = integrate.plan("pandoc or librosa", self.root)
            self.assertEqual(choice["reason"], "clarify")
            self.assertIsNone(choice["setup"])
            self.assertIsNone(integrate.plan("do not use pandoc", self.root)["setup"])
        with patch.object(setup, "supported", return_value=False):
            result = integrate.plan("konversi Word", self.root)
            self.assertEqual(result["skill"], "pandoc-local")
            self.assertIsNone(result["setup"])

    def test_plan_cli(self):
        cmd = [sys.executable, "-I", "-B", ROOT / "integrate.py", "--plan", "HTML to Markdown",
               "--runtime", self.root]
        result = json.loads(subprocess.check_output(cmd))
        self.assertEqual(result["skill"], "markitdown-local")
        self.assertFalse(result["executed"])
        self.assertNotEqual(subprocess.run(cmd + ["--reviewed"], capture_output=True).returncode, 0)
        self.assertFalse(self.root.exists())

    def test_node_version(self):
        with patch.object(setup.shutil, "which", return_value="node"):
            for version, expected in [(b"v18.1.0", False), (b"v20.0.0", True), (b"unknown", False)]:
                with patch.object(setup.subprocess, "check_output", return_value=version):
                    self.assertEqual(setup.node_ok(), expected)


if __name__ == "__main__":
    unittest.main()
