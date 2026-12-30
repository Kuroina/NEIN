# NEIN Studio

Download [nein.pyz](https://github.com/Kuroina/NEIN/releases/latest) and [verify the download](RELEASING.md#verify-a-download). Start the local UI with Python 3.10 or newer.

```sh
python -I nein.pyz --playground
```

Keep the terminal open. Use `--no-browser` to print the private session link without launching a browser. Open the full link on the same machine. Press Ctrl+C in the terminal to stop the server. Restarting creates a new port and key.

![NEIN Studio with a three-step plan and the sample package loaded](ui/preview.png)

## Bahasa Indonesia / English

Pilih **ID** atau **EN** di dekat logo NEIN. Bahasa awal mengikuti browser. Untuk langsung membuka versi Indonesia dari kode sumber, jalankan `python -I -B nein.py --playground --language id`. Pilihan bahasa bertahan saat tab dimuat ulang. Kotak permintaan menerima bahasa Indonesia, Inggris, atau campuran dalam kedua mode.

Coba **Ruang uji → Alur kerja** dengan `benerin kode abis itu cek keamanan`. Pilih **Satu skill** untuk mencoba `gak usah debug tapi cek DOI`. Tambahkan `tunggu dulu` di akhir untuk menahan seluruh rencana. Di **Tolok ukur**, pilih **Bahasa sehari-hari** untuk menelusuri contoh dan mencoba ulang keputusan.

Studio uses browser language by default, with English fallback. The selector remembers your choice in this tab. Changing it keeps the original request, guide text, IDs, benchmark prompts and JSON intact. The 36 built-in skills have Indonesian names and short summaries. Local packages supply their own text. Routing uses deterministic phrase rules in both languages. Studio does not train a model or save request history.

## Inspect one decision

Choose **Single skill**, enter an English or Indonesian request and press Ctrl+Enter or Command+Enter. This mode uses the same built-in rules as the benchmark. It ignores external packages and profiles. Select **JSON** to inspect matches, exclusions and rule strength. Rule scores are heuristics.

## Visualize a workflow

Choose **Workflow** to compose up to twelve stages. Separate them with `then`, `lalu`, `kemudian`, a semicolon or `->`. Indonesian connectors include `abis itu`, `habis itu`, `setelah itu` and `terus` before supported action verbs. Try `debug then draft release notes` with the example collection loaded.

Numbered nodes show plan order. Drag nodes to adjust their layout, use the zoom controls or select the percentage to reset. For more space, open **Workflow canvas**. Arrow keys pan the focused canvas. Shift plus an arrow moves a focused node. Layout changes do not reorder the plan. On small touchscreens, swipe vertically to scroll the page and use the step buttons below the canvas to reach longer plans.

Required steps carry a label. A **Needs** reference identifies the prerequisite even when another step intervenes. Select a step to inspect its role and guide. Use the prerequisite button to jump to its explanation. Ambiguous stages offer choices. An excluded dependency blocks the plan.

## Export a plan

**Export JSON** saves the same document shown in the JSON tab. It contains the original request, including names or sensitive information you typed. Review and redact the file before sharing. Studio does not execute the steps.

For `diagnosing-bugs lalu cek lagi` in Lite, accepting verification gives these fields (other plan fields omitted).

```json
{
  "request": "diagnosing-bugs lalu cek lagi",
  "choices": [
    {"stage": 2, "skills": ["verification-before-completion"], "excluded": []}
  ],
  "executed": false
}
```

Choices refer to the original one-based stage number. A single stage may expand into multiple IDs. Studio validates a working copy, preserving the original text and mapping the resulting steps back to the original stage. An explicit HTML substitution records `acceptedFormat` as `html`. Editing the request or switching router or mode clears these temporary choices. Switching language preserves them. Local correction memory is separate and opt-in.

## Repair a draft

Try `benerin kode lalu cek lagi ya lalu cek DOI`. The preview retains stages 1 and 3. Choose a suggestion for stage 2, or use **Edit stage** to select only that text. The JSON stays at `clarify` until the issues are resolved. Only `ready` describes a complete plan. Both statuses have `executed: false`.

For a slide outline, try `Ringkas catatan kuliah lalu buat slide presentasi`. The local slide renderer targets HTML. Requests for PowerPoint require clarification. Accept the HTML alternative explicitly or edit the stage. No PPT or PPTX file is produced by Studio.

## Load a local registry

From a checkout, run the following command to include the sample package.

```sh
python -I -B nein.py --playground --discover examples
```

The default registry contains 36 built-in guides. The example adds one local skill. For your own collection, point `--discover` at a directory of reviewed [Studio packages](STUDIO.md). Validation checks the schema, licensing template, triggers, dependencies and routing fixtures before the server starts. Restart after changes. Filter by role or source and search by ID, name or description. A local package shows the declared holder, license and test count. Check permissions independently.

## Explore the workspace

Ctrl+K or Command+K searches pages and guides. The neural graph groups registered skills by role. These branches show catalog membership, not execution dependencies. Use the searchable registry for long descriptions. Settings apply to the current tab until reload.

## Inspect the independent benchmark

Use the group and outcome filters to find misses and wrong selections. **Try** loads the original test request in Single skill mode. Compare the expected ID with the actual decision and its explanation. For counts, methodology and limitations, read [EVALUATION.md](EVALUATION.md).

## Local boundary

The server binds to 127.0.0.1 only. Browser assets ship with the application. The session key is carried in the URL fragment and sent to local API calls in a header. Keep it private. Anyone with local access and the link could read every loaded guide. Use only trusted collections and avoid sensitive input. Browser history, extensions, form recovery, terminal output and downloads are outside NEIN's control. Do not expose this development server through a proxy, tunnel or shared interface.
