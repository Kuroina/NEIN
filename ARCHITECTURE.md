# Architecture

The [developer tools](STUDIO.md) live in `studio.py`. The portable entry point dispatches to the same router and developer commands as the source CLI. Explicit package paths are scoped to one call. Composition uses the existing router for each stage and orders prerequisites before dependents. It never dispatches an integration. The separate source-only `dashboard.py` runs the evaluators against synthetic fixtures.

```mermaid
flowchart LR
    A[User request] --> B[Validate and normalize]
    B --> C[Separate exclusions]
    C --> D{Distinct options?}
    D -->|Yes| E[Compare, honor preference or clarify]
    D -->|No| F[Explicit ID or ranked phrases]
    E --> G[Host reviews decision]
    F --> G
```

The host passes a bounded user request of 1–4000 characters. Local English and Indonesian rules recognize exclusion markers, clause boundaries and alternatives. Negated IDs are removed before matching. An explicit comparison request selects the comparison guide for recognized alternatives. Otherwise a preference can resolve offered alternatives. Without one the router abstains. A generic curiosity match yields to a more specific domain.

The [adaptive engine](ADAPTIVE.md) validates optional local collections and handles explicit feedback. A single affirmative ID overrides phrase ranking. Scheduling intent can outrank the activity being scheduled. Saved feedback applies only to matching built-in ties after one-time preferences. Longer phrases win, followed by a matching preference and then earlier position. Rule order resolves identical spans. The default API retains four fields. With --explain the host can inspect options, excluded IDs and scores without echoing prompt text. A null decision never authorizes execution. These rules do not parse arbitrary grammar or reliably infer the purpose of a multi-step request.

The same Python entry point reads guides from the checkout or the portable ZIP application. The builder includes the router, 36 Markdown guides, citation metadata and license notices. Relative references to helper scripts require the source checkout. Core routing performs no model inference and starts no subprocesses.

The example runner maps ten fixed names to reviewed local programs and fixtures. The independent outline command accepts up to 128 KiB of JSON on standard input and 30 notes. A linked note needs a paraphrase, an HTTPS source without query or fragment, and a locator. Links are strings. The helper never fetches them or establishes that they are safe.

Extend the catalog by adding a contract, rule, explicit allowlist entries and a test. Keep the fallback for ambiguous prompts. Patterns can misclassify context or negation.


## Local playground

`playground.py` binds a random loopback port. A static allowlist serves the UI. Session-bound JSON requests access the catalog, single-skill decisions or composed plans. The server creates a fixed registry at startup. The browser receives text guides and decisions and cannot request arbitrary filesystem paths. The UI never dispatches an adapter. See [Studio](PLAYGROUND.md) for the operating boundary.

## Optional semantic suggestions

Studio can pass a plan to [the semantic engine](SEMANTIC.md) if the user supplies a model directory and selects E5. The engine ranks catalog descriptions locally. A suggestion needs confirmation before it changes a stage. Studio revalidates the edited plan. The browser receives the ranking and explanations. Saved corrections stay in the chosen model folder.

```mermaid
flowchart LR
    A[Studio request] --> B[Core plan]
    B --> C{E5 selected and available?}
    C -->|No| D[Inspect plan]
    C -->|Yes| E[Compare local suggestions]
    E -->|Keep| D
    E -->|Accept| F[Validate edited stages]
    F --> D
```

The model session is released after idle time. Core can take over under resource pressure. Model files, feedback and external integration runtimes are excluded from the portable build.

## Integration boundary

The separate integrate.py command accepts nine known identifiers. Each selects one fixed adapter. No router result is executed automatically. Dedicated subprocesses isolate dependency search paths. Keep the runtime outside Git. Agent Reach reads a user-specified public repository, Pyzotero uses loopback, and local converters operate on explicit files. Treat HTML scenes as executable code and use only trusted runtime folders. See [integration procedures](INTEGRATIONS.md).
