# NEIN Studio

Download [nein.pyz](https://github.com/Kuroina/NEIN/releases/latest) and start the local UI with Python 3.10 or newer.

```sh
python -I nein.pyz --playground
```

Keep the terminal open. Use `--no-browser` to print the private session link without launching a browser. Open the full link on the same machine. Press Ctrl+C in the terminal to stop the server. Restarting creates a new port and key.

![NEIN Studio with a three-step plan and the sample package loaded](ui/preview.png)

## Inspect one decision

Choose **Single skill**, enter an English or Indonesian request and press Ctrl+Enter or Command+Enter. This mode uses the same built-in rules as the benchmark. It ignores external packages and profiles. Select **JSON** to inspect matches, exclusions and rule strength. Rule scores are heuristics.

## Visualize a workflow

Choose **Workflow** to compose up to twelve stages. Separate them with `then`, `lalu`, `kemudian`, a semicolon or `->`. Try `debug then draft release notes` with the example collection loaded.

Arrows show plan order. Required steps carry a label. A **Needs** reference identifies the prerequisite even when another step intervenes. Select a step to inspect its role and guide. Use the prerequisite button to jump to its explanation. Ambiguous stages offer choices. An excluded dependency blocks the plan.

**Export JSON** downloads the plan, including skill IDs and explanations. It omits request text and guide contents. Check the output before sharing. Studio does not execute a skill, install software or edit a profile.

## Load a local registry

From a checkout, run the following command to include the sample package.

```sh
python -I -B nein.py --playground --discover examples
```

The default registry contains 36 built-in guides. The example adds one local skill. For your own collection, point `--discover` at a directory of reviewed [Studio packages](STUDIO.md). Validation checks the schema, licensing template, triggers, dependencies and routing fixtures before the server starts. Restart after changes. Filter by role or source and search by ID, name or description. A local package shows the declared holder, license and test count. Check permissions independently.

## Inspect the independent benchmark

Use the group and outcome filters to find misses and wrong selections. **Try** loads the original test request in Single skill mode. Compare the expected ID with the actual decision and its explanation. For counts, methodology and limitations, read [EVALUATION.md](EVALUATION.md).

## Local boundary

The server binds to 127.0.0.1 only. Browser assets ship with the application. The session key is carried in the URL fragment and sent to local API calls in a header. Keep it private. Anyone with local access and the link could read every loaded guide. Use only trusted collections and avoid sensitive input. Browser history, extensions, form recovery, terminal output and downloads are outside NEIN's control. Do not expose this development server through a proxy, tunnel or shared interface.
