# OrbitFabric Mission Authoring Lab

**Self-Describing Mission Authoring**

Experimental research into provider-independent external authoring of OrbitFabric Mission Models and Scenarios.

OrbitFabric shall enable external human and AI-assisted authoring systems to discover, construct, validate, refine and deliver Mission Models and Scenarios through versioned, machine-readable and deterministic contracts, without requiring prior OrbitFabric-specific knowledge or dependence on a particular AI provider.

**AI proposes. Core validates. The engineer accepts. Studio reveals.**

## Boundaries

- Research only; no production implementation or release commitment.
- Core owns the Mission Data Contract and validation. Canonical source files remain YAML; JSON is a possible exchange/report format, not a second semantic model.
- External agents propose content; structural/semantic validity is not engineering correctness. Human approval is required for admission of a specific validated revision.
- Local-first; no required AI provider, embedded LLM, JSON/YAML editor, cloud service or remote endpoint.
- Initial scope: Create only. Extend, Revise and Repair are future hypotheses.
- Synthetic or redistributable fixtures only; no confidential, employer/customer, export-controlled or NDA-protected data.
- No changes to Core, Studio, adapters, Reference Mission or Studio Intelligence Lab without separately authorized product work.

## Start here

- [Status](STATUS.md)
- [Research roadmap](ROADMAP.md)
- [Architecture hypotheses](docs/architecture.md)
- [MA-00 experiment mandate](experiments/MA-00.md)

Governance remains with Architecture Lab; this repository owns the experimental detail and evidence. The research is independent of Studio Intelligence Lab, which focuses on adaptive engineering exploration rather than authoring new declared facts.

License selection is pending maintainer decision; public visibility alone is not an open-source license grant.
