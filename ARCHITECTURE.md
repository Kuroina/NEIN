# Architecture

```mermaid
flowchart LR
    A[User request] --> B[Validate and normalize]
    B --> C{Explicit skill ID?}
    C -->|Yes| D[Select first ID]
    C -->|No| E[Rank phrase matches]
    E --> F[Guide or no match]
    D --> F
    F --> G[Host reviews suggestion]
```

The host passes one user request to `route()`. NEIN rejects non-user sources and inputs outside 1–4000 characters. It collapses whitespace, recognizes explicit IDs and ranks other matches by words in the longest matched phrase per skill. Equal scores use an optional preferred skill, then catalog order. No preference is saved. The JSON explanation omits raw prompt text. Solo mode retains the suggested owner and returns direct mode.

The same Python entry point reads guides from the checkout or the portable ZIP application. The builder includes the router, 36 Markdown guides, citation metadata and license notices. Relative references to helper scripts require the source checkout. The router never starts a subprocess or contacts a model.

The example runner maps ten fixed names to reviewed local programs and fixtures. The independent outline command accepts up to 128 KiB of JSON on standard input and 30 notes. A linked note needs a paraphrase, an HTTPS source without query or fragment, and a locator. Links are strings. The helper never fetches them or establishes that they are safe.

Extend the catalog by adding a contract, rule, explicit allowlist entries and a test. Keep the fallback for ambiguous prompts. Patterns can misclassify context or negation.


## Integration boundary

The separate integrate.py command accepts nine known identifiers. Each selects one fixed adapter. No router result is executed automatically. Dedicated subprocesses isolate dependency search paths. Keep the runtime outside Git. Agent Reach reads a user-specified public repository, Pyzotero uses loopback, and local converters operate on explicit files. Treat HTML scenes as executable code and use only trusted runtime folders. See [integration procedures](INTEGRATIONS.md).
