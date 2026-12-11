# FAIR-PhyloFlow 0.1.0 — release notes record

The [v0.1.0 alpha prerelease](https://github.com/LukaIvkovicc/FAIR-PhyloFlow/releases/tag/v0.1.0)
uses source commit `5f979044a1106cd5134d58804c08db645e77dba1`. This is a research prototype;
the scientific decisions and outputs require domain review before drawing
biological conclusions.

FAIR-PhyloFlow brings together phylogenomic planning, execution and research
provenance. This first version includes:

- Validation and planning for curated inputs and aligned nucleotide loci,
  including locus metrics, explicit selection decisions and route guidance.
- Concatenation of selected alignments and generation of analysis commands.
- An IQ-TREE 2 execution route with resumable tasks and recorded evidence.
- Reports, checksums, FAIR-oriented metadata and package verification.

External phylogenetic tools are separate dependencies. Not all advertised tool
adapters perform automated execution; see the project's capability documents
for support levels. Planning recommendations and demonstration results do not
establish that a biological inference is correct.

For this candidate, the pinned source archive passed the project's local
`make check` suite: lint, type checking, 67 tests, branch coverage of 83%,
distribution builds and package metadata checks. The Galaxy kit has separately
tested planning and concatenation wrappers on a local machine and SURF.

The project prerelease is public. Bioconda availability still requires a
reviewed recipe submission and a successful Bioconda build and publication.
