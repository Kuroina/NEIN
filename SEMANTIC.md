# Optional local semantic routing

Core starts with the standard library and reads no weights. Studio offers Core and [Lite](LITE.md) without models. E5 appears only when the specified directory contains the expected model files. Changing languages does not change the engine. The optional components are outside the repository and portable archive.

## Windows preview

Use an isolated Python 3.12 environment. The versions tested here were onnxruntime 1.32.0, numpy 2.5.5, tokenizers 1.0.1 and psutil 7.2.2. Install them into that environment with pip using binary wheels.

Place [model.onnx](https://huggingface.co/intfloat/multilingual-e5-small/blob/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx/model.onnx) and [tokenizer.json](https://huggingface.co/intfloat/multilingual-e5-small/blob/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx/tokenizer.json) in a trusted local folder outside the checkout. The [E5 model card](https://huggingface.co/intfloat/multilingual-e5-small) specifies MIT. The engine checks the pinned file sizes and SHA-256 digests before first use.

```sh
python -I -B nein.py --playground --language id --models PATH_TO_MODELS --discover examples
```

Select **Semantic · E5** and try `hitung lendutan dan susun slide presentasi`. Inspect both the current plan and the proposed replacement. **Use proposal** records the selected IDs separately and validates a fresh plan. Ranking buttons select one skill for the stage. [Studio exports](PLAYGROUND.md#export-a-plan) retain your request. No skill executes.

## What the engine does

1. **Discovery.** On first use, index two short [intent descriptions](intent_profiles.json) per built-in skill. Validated local packages use their name and description. Restart Studio after changing the catalog. Use normalized mean-pooled E5 embeddings and the query prefix on both sides for semantic similarity. Local packages supply their own descriptions. Single-skill mode ranks built-ins only.
2. **Workflow.** Core resolves explicit connectors. The preview offers a split on supported conjunctions when each clause resolves to a distinct skill. A single unresolved clause can reuse the top E5 match if its distinctive terms are confined to that clause and the full plan validates. Confirm the sequence to apply it.
3. **Confidence.** Rank by cosine similarity plus a term bonus. Count each shared term once and divide its weight by the square root of the number of catalog entries containing it. The bonus equals 0.03 times this sum, capped at 0.045. The displayed gap compares the top two combined scores. These are heuristics, not probabilities.

   For simple unresolved stages, require cosine ≥ 0.86 and a margin ≥ 0.025. With term support ≥ 0.02, require cosine ≥ 0.815, combined score ≥ 0.845 and margin ≥ 0.015. A weak general curiosity or design match may receive an alternative with term support and a margin ≥ 0.025. A second check can support a close result when centered bilingual profile vectors favor the same skill or several distinctive terms favor it over the runner-up. This reuses the same embeddings without another model call. A comma or conjunction alone does not establish a second task. No proposal replaces a step until confirmed. Choices, exclusions, unsupported formats and pauses take priority.
4. **Index refresh.** Build the index in RAM from the current catalog. No model download, training or background scan occurs inside Studio.
5. **Corrections.** Remember a choice only by pressing the save button. Store up to 200 normalized phrase fingerprints and skill IDs in feedback.json in the model folder. A fingerprint can reveal a guessable phrase. Keep the directory private. Matching is exact after case and whitespace normalization, scoped by workflow or single mode. Settings clears all entries. A stored correction is a proposal.
6. **Explanation.** Inspect the source, timing, candidates, and status. JSON can contain local IDs and scores. Review exports before sharing.

The encoder uses two CPU threads and releases its model session and tokenizer after 40 idle seconds. The small catalog matrix stays in process memory for reuse. Request embeddings are discarded. Normal startup requires 2500 MiB available RAM and subsequent ranking checks for 1700 MiB. Resource pressure or a busy engine falls back to Lite in Semantic mode. Integrity errors leave the Core plan in place. These checks are advisory, not OS resource limits.

## Experimental GPU adapter

Disabled by default and in the lightweight launcher. The Windows NVIDIA experiment used [Qwen3 1.7B Q8](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/tree/90862c4b9d2787eaed51d12237eafdfe7c5f6077) under Apache 2.0 and [llama.cpp b13733](https://github.com/ggml-org/llama.cpp/releases/tag/b13733) Vulkan x64 under MIT. The local trial reached high GPU utilization and the initial response failed strict JSON decoding. Output handling has since changed. A successful live GPU end-to-end run remains unverified.

The experimental flag is --allow-qwen. It requires a trusted llama/llama-completion.exe and qwen.gguf in the model folder. Never use an untrusted directory. A one-shot offline process can read a temporary prompt file in that folder, removed when the operation completes normally. Its candidate indices must pass validation. No server is installed. Resource checks can skip inference. The UI returns to Core after an Intelligent request.

## Evaluation

Run `python -I -B test_semantic.py` for model-free contracts. Run `python -I -B semantic_eval.py PATH_TO_MODELS` for the local CPU comparison. The 200 authored fixtures include 180 single-target requests, 10 controls and 10 workflows. Scores distinguish the Core route from the hypothetical result of accepting a proposed replacement. Top-three recall excludes inputs bypassing the ranker. The evaluation ignores personal corrections and never invokes the GPU. These are synthetic development checks. Add `--paraphrases` to test the separate [50 prompts](semantic_paraphrases.json). Use `--holdout` for [60 more regression probes](semantic_holdout.json). The test files are excluded from the app archive.
