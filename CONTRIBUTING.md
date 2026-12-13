# Contributing to the Galaxy kit

This kit integrates the FAIR-PhyloFlow CLI with Galaxy; scientific algorithms
belong in the [core project](https://github.com/LukaIvkovicc/FAIR-PhyloFlow).
The kit is an alpha integration, and contributions that improve reproducibility,
documentation, error messages and test coverage are welcome.

## Layout and scope

- `tool/*.xml` defines Galaxy inputs, outputs, help and embedded tests.
- `tool/galaxy_*.py` stages Galaxy inputs, calls the pinned CLI and translates
  its results back into Galaxy datasets. Preserve collection identifiers and
  the original FASTA bytes where the interface promises them.
- `test-data/` contains the synthetic input and expected-output fixtures.
- `workflows/` contains the exploratory three-tool Galaxy workflow and the
  script used to sanitize exports from a successful Galaxy history.
- `packaging/conda/` contains a candidate recipe for the core CLI; it is not
  itself a public package or a Galaxy Tool Shed installation.

## Setup and checks

Follow the [README setup](README.md#dependency-and-setup) to install Planemo
and FAIR-PhyloFlow `0.2.0a1` in an environment accessible to Galaxy jobs. From
the repository root, run:

```bash
# Lint both wrappers, then run their embedded tests in a Galaxy instance.
planemo lint tool
planemo test --no_dependency_resolution --test_data test-data tool
```

Planemo can download a Galaxy instance or use an existing checkout via
`--galaxy_root`. The [CI workflow](.github/workflows/galaxy-tests.yml) records
the exact core and Galaxy source commits used for the automated wrapper tests.
It also runs the exported workflow with a pinned external Galaxy IQ-TREE wrapper
and IQ-TREE binary. These tests disable Galaxy dependency resolution; they do not
verify installation of the core CLI from public Bioconda. See the
[workflow instructions](workflows/README.md) for versions and how to run its test.

For a wrapper fix or feature, add or update an embedded XML test when the
behavior can be exercised in Galaxy. Test failures as well as successful
outputs when appropriate. For changes to the exported workflow, use its
documented generator, inspect the result for private paths, and re-import and
test the changed workflow in Galaxy. Keep explanatory comments and help text
consistent with the implementation.

## Changes and review

Describe the user-visible change, any compatibility implications and the checks
run when proposing a change. Prefer review by another person when available.
The GitHub Actions job lints both tools and runs their tests and the synthetic
end-to-end workflow test on pushes and pull requests.

When adopting a new core release, review the CLI contract, update the version
requirements and CI pin, and test the wrappers and workflow together. Update
the workflow's recorded tool versions when appropriate; do not assume a core
release or Bioconda update automatically changes installed Galaxy instances.
Keep the README, `CITATION.cff` and `codemeta.json` consistent when creating a
kit release. Do not invent a DOI or version for an unreleased kit.
