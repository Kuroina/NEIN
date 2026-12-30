# Lite and contextual routing · 0.10.0 local candidate

Run `python -I -B nein.py --playground --language id` from this checkout. Pick **Lite** in Studio. Try each example in Workflow mode.

| Input | What to inspect |
| --- | --- |
| `diagnosing-bugs lalu cek lagi` | Keep the first step. Confirm verification for stage two. |
| `pitch waveform spectrum` | Review a weighted word match for audio analysis. |
| `thesis distortion` | Two unrelated subjects have similar support. Choose a guide or edit the request. |
| `Zotero atau Pandoc?` | Core retains the explicit choice. |

The CLI and the default Studio mode still use Core. The local Studio endpoints accept `mode="lite"` for single and workflow requests. The execution flag stays false. Choosing a suggestion replaces that stage in the editor and validates the entire plan again.

## Decision rules

- **Context.** Only the immediately preceding explicit, resolved stage can supply context. A proposed step, implicit prerequisite or earlier conversation cannot do so. Short software verification, privacy and study follow-ups use a limited bilingual vocabulary. A reference to another object needs a new description. These checks also apply in Semantic mode.
- **Evidence.** On first use Lite indexes the built-in bilingual intent profiles in memory. A shared word contributes the inverse square root of its catalog frequency. Repeated words count once. An unknown word of 6–32 letters may contribute 65% weight when exactly one similar spelling has a trigram Dice score of at least 0.70 and differs in length by at most one. Custom packages continue through Core.
- **Confidence.** Require two matched terms, one exact, at least half the informative words covered, score at least 1.5 and runner-up below 70% of the winning score. The minimum lead increases from 0.55 to 0.85 for weak exact evidence. These thresholds are heuristics. Scores are neither probabilities nor comparable with E5 cosine similarity.
- **Clarification.** Offer up to three candidates for inspection. Weak, tied or compound evidence never promotes a lexical proposal. Explicit alternatives, exclusions, pauses and format conflicts stay with Core. Lite leaves existing decisions intact, including mistakes.
- **Resources.** Core needs no model. Lite uses the standard library and caches only the catalog. In Semantic mode a busy encoder or resource guard switches to Lite. Model integrity errors do not trigger that fallback. E5 still loads on demand, uses two CPU threads and releases its session after 40 idle seconds. No Qwen or network service is needed.

## Local comparison

The 40 [synthetic probes](lite_probes.json) were written before implementation and kept separate from tuning. They include 24 single skills, six workflows and ten controls. The author also worked on the router. This is an internal comparison. The fixture is now visible and future reruns are regression checks.

| Mode | Correct | Wrong | Unresolved | Wrong on controls | Median ms | Sampled RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Core | 23 | 3 | 14 | 0 | 0.70 | 27.3 |
| Lite | 30 | 3 | 7 | 0 | 2.05 | 27.8 |
| Semantic E5 | 32 | 6 | 2 | 3 | 96.34 | 820.3 |

The 0.9.1 archive scored 23 with Core and 32 with E5 under the same scoring procedure. All modes matched three of six workflows. There is no measured E5 or workflow gain on this set. Lite added seven correct decisions with no extra wrong selections. E5 made three unwanted suggestions on controls. Keep confirmation enabled.

On the known 200 development cases Core matched 152 and Lite matched 175. A less conservative coverage rule reached 179 but suggested guitar tone settings for a woodworking request. The stricter rule was chosen before scoring the 40 probes. The existing E5 evaluation returned 195/200.

The evaluator accepts primary proposals together, recomposes the request and compares ordered IDs. Missing stages are unresolved. A control expects no selected steps. Candidate buttons alone do not count as proposals. No personal corrections are used. Times include planning and any revalidation, exclude the first request and omit browser and process startup. First requests took 1.01 ms, 6.28 ms and 3194.6 ms respectively. RSS is sampled after requests with optional psutil. Each mode ran in a separate Python process on one Windows laptop. Actual peaks may be higher.

## Reproduce

```sh
python -I -B test_lite.py
python -I -B lite_eval.py core
python -I -B lite_eval.py lite
python -I -B lite_eval.py lite --development
```

For optional E5 use [the model setup](SEMANTIC.md) and run `python -I -B lite_eval.py semantic --models PATH_TO_MODELS`. Inspect fallback counts before comparing. An application can stay in Core or Lite indefinitely without installing model packages.
