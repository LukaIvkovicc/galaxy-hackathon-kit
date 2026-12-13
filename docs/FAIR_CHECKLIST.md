# FAIR Tool Framework checklist: Galaxy kit assessment

Assessment date: 13 December 2026. Scope: the Galaxy starter kit at base commit
`00d82da`, plus the local documentation and metadata changes containing this
assessment. The separate FAIR-PhyloFlow core project has its own release,
tests and documentation. This is a self-assessment, not a certification; live
repository, package and review statuses can change.

The categories follow the [FAIR Research Software Checklist](https://fair-toolbox.github.io/framework/checklist.html).
Some checklist items, such as a REST API or a `tests/` directory mirroring
`src/`, are not automatically applicable to a small Galaxy tool repository.

| Area | Evidence in this kit | Remaining work or qualification |
| --- | --- | --- |
| Repositories, registries and archiving | GitHub repository, README and MIT license; core project has a tagged alpha release. | The kit repository was private at assessment time. Review its history before choosing public visibility. No kit release archive or DOI is documented; registry registration and dependency-license compatibility have not been verified. |
| Testing | Two embedded tests per wrapper run under Planemo; the [GitHub Actions run](https://github.com/LukaIvkovicc/galaxy-hackathon-kit/actions/runs/48986369374) passed for `00d82da`. | CI does not run the full workflow or prove scientific validity. Add cases as behavior changes and independently validate scientific results. |
| Software engineering quality | Galaxy definitions, adapters and test data are separated; adapters have docstrings and explanatory comments. Planemo lint runs in CI. | The core and Galaxy source commits are pinned in CI, but all transitive dependencies are not locked. Independent code review and dependency-license compatibility have not been established by this assessment. |
| Documentation | README and tool help cover setup, inputs, outputs, examples and limitations; [CONTRIBUTING.md](../CONTRIBUTING.md) explains development checks. | Not every installation command was re-executed during this assessment; API documentation is not generated. Keep version-specific guidance current. |
| Versioning and packaging | Wrappers declare `0.2.0a1+galaxy0`; the core `v0.2.0a1` tag and candidate Conda recipe are documented. | The [Bioconda PR](https://github.com/bioconda/bioconda-recipes/pull/73275) was open and awaiting review at assessment time. Test public dependency resolution after publication. The kit has no documented release tag or Tool Shed metadata. |
| Demo environment | Three synthetic loci and an interactive Planemo demonstration are provided; a larger yeast run is documented. | The yeast ZIP used in the demonstration is not included. There is no no-setup hosted kit demo or kit container definition. |
| Graphical user interface | Galaxy provides labeled forms, inputs and outputs. The adapters call the core CLI. | A successful technical run is not a full usability evaluation across Galaxy instances. |
| Interoperability | FASTA, TSV, JSON and YAML are used; a Galaxy workflow links the tools to a separate Galaxy IQ-TREE wrapper. | The target Galaxy must provide the required tools and dependencies. A REST API is not an interface offered by this kit. |
| Workflows and provenance | An importable workflow was tested locally and on SURF. The planning manifest records input identifiers, checksums and selection decisions. | The manifest is not the core FAIR package. The complete core `execute`, `report`, `package` and `verify-package` route is not wrapped; the full IQ-TREE workflow is not part of CI. |
| Citation | [CITATION.cff](../CITATION.cff) and [codemeta.json](../codemeta.json) identify the kit; the README links the separate core citation. | The kit has no documented archived-release DOI or kit release version. No author ORCID is recorded in these files. Add verified identifiers and release metadata when available. |

The recommended next steps are to review public-sharing readiness, request
Galaxy community feedback, follow the Bioconda review, and test dependency
resolution after publication. Full workflow automation and further scientific
validation can then be prioritized with the core project's development.
