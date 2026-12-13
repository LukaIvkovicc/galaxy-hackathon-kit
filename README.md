# FAIR-PhyloFlow Galaxy starter kit

Two Galaxy tools bring the planning and concatenation stages of [FAIR-PhyloFlow](https://github.com/LukaIvkovicc/FAIR-PhyloFlow) into a Galaxy history. They assess and prepare aligned nucleotide FASTA loci. The example Galaxy workflow passes the resulting alignment to the separately available Galaxy IQ-TREE tool for tree inference. Additional FAIR-PhyloFlow stages, including its full execution route, reporting and FAIR packaging, are not yet wrapped in Galaxy. Integrating these stages would bring more of FAIR-PhyloFlow's analysis and provenance workflow into Galaxy.

1. **Assess and plan loci** calls `fair-phyloflow plan`, reports locus metrics and filtering decisions, recommends a route, and returns a provenance table and the selected FASTAs as a named list collection.
2. **Concatenate selected loci** calls `fair-phyloflow run --no-execute` to produce a supermatrix and suggested command text. It uses collection order and pads missing taxa with gaps.

A reviewer can connect the selected collection from the first tool to the second, then pass the supermatrix to a Galaxy IQ-TREE tool. This handoff has been tested locally and on SURF. The IQ-TREE Galaxy tool and its software dependency must be available separately in the target Galaxy instance.

## Quick guide for Galaxy reviewers

- **Try the tools:** follow [Dependency and setup](#dependency-and-setup) and [Run and test locally](#run-and-test-locally), then use the [synthetic demonstration](#synthetic-demonstration).
- **Try the workflow:** import the [example workflow](workflows/README.md) into a Galaxy instance with the two wrappers and the separately installed IQ-TREE tool.
- **Check the evidence:** the [yeast demonstration](#published-yeast-demonstration) records the SURF Galaxy 26.1 end-to-end run. The [verification section](#verification-and-remaining-work) distinguishes it from earlier checks.
- **Understand the scope:** this alpha wraps `plan` and the preparation portion of `run --no-execute`. Core execution, reporting, FAIR packaging and package verification are not Galaxy tools in this kit. The route and tree settings are exploratory.
- **Installation status:** the pinned core version is not yet available through public Bioconda; [the recipe is under review](https://github.com/bioconda/bioconda-recipes/pull/73275). Public dependency resolution and the target Galaxy installation still need testing.

## What is in this repository

- `tool/fair_phyloflow_plan.xml` and `tool/galaxy_plan.py`: Galaxy planning interface and CLI adapter.
- `tool/fair_phyloflow_concatenate.xml` and `tool/galaxy_concatenate.py`: Galaxy concatenation interface and CLI adapter.
- `test-data/`: small synthetic aligned FASTAs, a malformed-alignment fixture and an expected concatenation.
- `workflows/`: an importable exploratory three-tool Galaxy workflow and its regeneration instructions.
- [CONTRIBUTING.md](CONTRIBUTING.md): development setup, tests and review guidance.
- [FAIR checklist assessment](docs/FAIR_CHECKLIST.md): dated evidence and remaining work against the FAIR Tool Framework checklist.

The adapters stage a temporary project and call the existing FAIR-PhyloFlow CLI. They do not duplicate its scientific algorithms. The planning output retains Galaxy collection element names and records a SHA-256 checksum and decision for each input.

## Dependency and setup

The wrappers declare `fair-phyloflow=0.2.0a1`. This alpha release is not currently published on Bioconda. For a development instance, install the tagged FAIR-PhyloFlow prerelease in an environment accessible to Galaxy jobs, then start Planemo with dependency resolution disabled. Other Galaxy deployments need a reproducible dependency setup.

The [Conda recipe](packaging/conda/README.md) pins the published source archive and includes a CLI planning smoke test. A local candidate package and all four Galaxy wrapper tests passed with Galaxy resolving the package from a private channel. [Bioconda PR #73275](https://github.com/bioconda/bioconda-recipes/pull/73275) is the submission path; verify its current checks and publication status before relying on public dependency resolution.

For example, on Linux or macOS, use Python 3.12 to create an environment and install Planemo and the alpha prerelease:

```bash
# Use Python 3.12, as in the automated wrapper tests.
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install 'planemo==0.75.48' 'git+https://github.com/LukaIvkovicc/FAIR-PhyloFlow.git@v0.2.0a1'
fair-phyloflow --help
planemo --version
```

Planemo may use a separate environment for Galaxy itself. Verify that **Galaxy jobs**, not just the launching shell, can find `fair-phyloflow` and the Python dependencies used by the adapters. A pinned application commit alone does not pin every installed dependency.

## Run and test locally

From the kit directory, with Planemo available and FAIR-PhyloFlow on the Galaxy job's `PATH`:

```bash
# Verify both wrappers, then keep the preview process running while using Galaxy.
planemo lint tool
planemo test --no_dependency_resolution --test_data test-data tool
planemo serve --no_dependency_resolution tool
```

Use the Galaxy checkout or installation options appropriate to your Planemo setup. `planemo test` writes reports in the current directory unless output paths are specified. `planemo serve` prints the address to open and runs until stopped with Ctrl+C. A disposable instance can lose its history when stopped: export anything you need first.

The [GitHub Actions workflow](.github/workflows/galaxy-tests.yml) lints both tools and runs their four embedded tests using a pinned Galaxy 26.1 branch commit, Planemo 0.75.48 and the `0.2.0a1` core source commit. The [first hosted wrapper-test run passed](https://github.com/LukaIvkovicc/galaxy-hackathon-kit/actions/runs/48986369374). CI is also configured to test the exported planning → concatenation → IQ-TREE workflow on a small synthetic collection; this test passed locally with Galaxy 26.1 and IQ-TREE 2.4.0. Check the current Actions run for its hosted result. These tests use separately installed dependencies and disable Galaxy dependency resolution, so they do not test installation from the public Bioconda package. Third-party Python dependencies are not locked.

On the SURF Research Cloud workspace used for the hackathon, the environments were activated with `planemo-on` followed by `conda activate "$HOME/fair-phyloflow-env"`. Galaxy listened on `127.0.0.1:9090` on the workspace and was viewed through a local SSH tunnel on port `9092`. Those historical settings used FAIR-PhyloFlow 0.1.0; install the 0.2.0a1 release in a suitable job environment for the current wrappers. They are not a general deployment recipe.

## Synthetic demonstration

1. Upload **only** `locus_01.fa`, `locus_02.fa`, and `locus_03.fa` from `test-data/` as FASTA, then build a list collection in that order. Do not include the expected-output or uneven-alignment fixtures.
2. In **FAIR-PhyloFlow: assess and plan loci**, choose the collection and broad relationship inference; set minimum length `10`, maximum mean missing fraction `0.5`, minimum taxa `3`, and outgroup `taxon_d`.
3. Expect the first two loci in the selected table and collection, the third in the excluded table with `missing_outgroup:taxon_d`, a provenance row per input, and `route=concatenation`.
4. Review the recommendation and, if concatenation is appropriate, provide the selected FASTA collection to **FAIR-PhyloFlow: concatenate selected loci**. For this example the result contains four sequences of 40 positions each.

If **Run Tool** is disabled, make sure the FASTAs are recognized as `fasta` and grouped into a list collection. If no locus passes the planning filters, FAIR-PhyloFlow returns a not-ready error; Galaxy stderr summarizes the exclusion reasons. Review the inputs, thresholds and outgroup before rerunning. The second tool rejects input loci omitted by FAIR-PhyloFlow validation rather than silently making a partial supermatrix. Each input must contain at least three distinct taxa.

## Published yeast demonstration

The separate `Rokas-yeast-Galaxy.zip` used for the demo is not included in this repository. It contains 106 aligned FASTA loci derived from the [Rokas yeast benchmark](https://github.com/bpp/bpp/blob/master/examples/yeast/README.md). Its README records the original source and conversion. Upload `alignments/*.fa` as a list collection and retain the dataset provenance.

For the previously checked example, use broad relationship inference, minimum alignment length `1000`, maximum mean missing fraction `0.5`, minimum taxa `3`, and no outgroup. The source files and those settings produced **62 selected and 44 excluded loci**; a direct adapter handoff of the 62 loci produced five sequences of **94,101 positions**, matching an independent concatenation. The `1000` threshold demonstrates filtering and is not established as biologically optimal. On 12 December 2026, the full 106-locus workflow passed on SURF Galaxy 26.1 with the 0.2.0a1 wrappers and IQ-TREE 2.4.0. All 106 input checksums, selection decisions, the complete supermatrix and five tree labels were independently checked.

## Understanding the results

Each metrics row describes one aligned locus. Alignment length is the number of columns; the taxon count is the number of distinct FASTA identifiers. Mean missing fraction is the average, across input sequences, of the fraction of characters that are `-`, `N`, or `?`; other ambiguity codes are not counted. A valid alignment passes the implemented structural checks, which do not prove orthology or biological correctness. An outgroup must match an input FASTA identifier exactly.

Selection reflects the supplied thresholds. The route suggestion is rule-based guidance driven by the question and configuration, not a demonstration that the recommended approach is optimal. Internal locus IDs are mapped to original Galaxy collection identifiers in the reports and provenance table.

The concatenation output has **no partition file**. If using Galaxy IQ-TREE, choose an unpartitioned analysis unless a separate partition file has been prepared and verified. In the local Galaxy checks, IQ-TREE changed `^` to `_` in yeast tip labels; inspect its job stdout to ensure labels remain uniquely traceable. The prepared command text references the adapter's temporary project layout and is not an executable Galaxy workflow; running it elsewhere requires recreating its paths and installing the needed binaries.

## Local Galaxy IQ-TREE handoff

The following initial IQ-TREE handoff checks used FAIR-PhyloFlow 0.1.0; the later 0.2.0a1 SURF run is described above. The local integration check used Galaxy 26.1, the [Galaxy IUC IQ-TREE wrapper at revision `1625770e5e30`](https://github.com/galaxyproject/tools-iuc/blob/1625770e5e30/tools/iqtree/iqtree.xml) (`2.4.0+galaxy1`), and IQ-TREE 2.4.0 already on the Galaxy job's `PATH`. This older upstream wrapper produced lint warnings and was added only to a separate disposable test instance; it is not shipped with the kit. Dependency resolution was disabled, so this is not a clean installation test.

One Galaxy API test passed three yeast loci through **Plan → selected collection → Concatenate → IQ-TREE**. The resulting supermatrix matched an independent assembly of five taxa and 4,716 sites; the tree contained all five expected renamed taxa. A separate Galaxy IQ-TREE job accepted the independently checked 62-locus supermatrix and reported five sequences and 94,101 sites, with all five expected taxa in its tree. The latter test uploaded the supermatrix directly; it does not prove that the entire 106-locus pipeline was run within Galaxy in that test.

Both exploratory tree jobs used nucleotide data, one thread, an unpartitioned `GTR+G` model, seed `1729`, and no bootstrap analysis. IQ-TREE reported the fitted model as `GTR+F+G4`. These settings demonstrate the handoff, not an optimal analysis or support for the resulting relationships. IQ-TREE's composition test flagged all five sequences in the 62-locus run. The [IQ-TREE FAQ](https://iqtree.github.io/doc/Frequently-Asked-Questions) describes this as an exploratory diagnostic; inspect the alignment and consider suitable models and partitioning before interpreting the tree. Do not remove sequences solely because of the test.

On SURF, the updated wrappers also passed all four Planemo tests with the CLI installed separately. A three-locus yeast collection passed through both tools and IQ-TREE in Galaxy; its five-sequence, 4,716-site supermatrix matched an independent assembly and the tree contained all expected renamed taxa. A separate SURF IQ-TREE job accepted the previously verified 62-locus supermatrix and reported five sequences with 94,101 sites and all five expected taxa. Those checks used 0.1.0; the updated 0.2.0a1 workflow was subsequently verified end to end on all 106 loci as described above.

An [importable Galaxy workflow](workflows/README.md) connects these three steps. The earlier 0.1.0 workflow was re-imported and run on the three-locus collection on SURF. The updated 0.2.0a1 export was re-imported and run locally; a copy with the minimum length changed to 1000 passed the full 106-locus run on SURF. Review its example thresholds and tree settings before use; IQ-TREE must be installed separately in the destination Galaxy.

## Verification and remaining work

The historical integration checks below used FAIR-PhyloFlow 0.1.0 from commit `5f979044a1106cd5134d58804c08db645e77dba1`. Local checks on 11 December 2026 used Planemo 0.75.48 and Galaxy 26.1 with the separately installed CLI. The two concatenation tests passed, including gap padding and rejection of an uneven alignment. The planning tests passed for named outputs and for an expected not-ready failure when no loci meet the thresholds. An initial run exposed that this failure lacked a useful message; after the adapter fix, the affected Galaxy tests passed on rerun. A separate local Galaxy API test submitted the synthetic collection to planning, passed its two selected loci to concatenation, and verified the resulting four sequences against an independent 40-position reference. This checks the Galaxy handoff without claiming a browser-submitted run. The original planning wrapper completed a 106-locus browser-submitted run on SURF; the updated tools and IQ-TREE have since been checked there via the API as described above.

Before community release: repeat the full 106-locus end-to-end handoff in the target public Galaxy installation; expand edge-case and independent scientific checks; publish and test a resolvable dependency package; and review Tool Shed metadata and citation with the Galaxy community. The files are research prototypes and the synthetic or yeast demonstrations alone do not validate evolutionary conclusions.

## License and citation

This Galaxy kit is available under the [MIT License](LICENSE). To cite the kit, use its [citation metadata](CITATION.cff); to cite the underlying FAIR-PhyloFlow software, use the [core project's citation metadata](https://github.com/LukaIvkovicc/FAIR-PhyloFlow/blob/v0.2.0a1/CITATION.cff). The kit also provides machine-readable [CodeMeta metadata](codemeta.json). The DOI in the Galaxy tool descriptions cites Galaxy, not a FAIR-PhyloFlow research paper.

References: [Galaxy tool development training](https://training.galaxyproject.org/training-material/topics/dev/tutorials/tool-from-scratch/tutorial.html), [Planemo](https://planemo.readthedocs.io/), [Galaxy IUC standards](https://galaxy-iuc-standards.readthedocs.io/en/latest/), and the [Galaxy IQ-TREE wrapper](https://github.com/galaxyproject/tools-iuc/tree/main/tools/iqtree).
