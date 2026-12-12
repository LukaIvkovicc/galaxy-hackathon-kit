# FAIR-PhyloFlow Conda recipe (locally tested candidate)

This recipe packages the FAIR-PhyloFlow CLI used by the Galaxy wrappers. It is a
locally tested candidate, not an available Bioconda package. The recipe is in
[Bioconda PR #73275](https://github.com/bioconda/bioconda-recipes/pull/73275),
which awaits review after its checks passed.
Galaxy cannot resolve `fair-phyloflow=0.1.0` from Bioconda until the recipe has
been reviewed, merged, built and published there.

The recipe uses the SHA-256-verified archive for the public [v0.1.0 alpha
prerelease](https://github.com/LukaIvkovicc/FAIR-PhyloFlow/releases/tag/v0.1.0).
The tag points to commit `5f979044a1106cd5134d58804c08db645e77dba1`; its
archive was checked against the previously tested commit archive. Avoid
publishing different code later under the same package version and build number.

Build and test the recipe in an isolated Conda build environment with
`conda-build` installed:

```bash
# Build into a local channel; conda-build also runs the recipe's tests.
conda build packaging/conda --override-channels -c conda-forge -c bioconda \
  --output-folder /path/to/local-channel
```

The recipe tests the imports, CLI entry point, planning help, bundled report
template and an actual plan using the upstream example. On 11 December 2026,
`conda-build` 26.9.1 built and tested the package locally using Python 3.12.
Bioconda's official linter then identified a missing downstream compatibility
constraint. After adding `run_exports` and switching to the published tag,
the recipe passed that linter and was rebuilt successfully with its package
tests. The export constrains downstream packages to the 0.1.x series.
On 12 December, Bioconda's Linux CI built and tested the original recipe but
failed its separate container check because that check could not access the
fixture-based smoke-test script. The locally revised recipe moves that test
to Conda's `run_test.py`, preserving it during the package build while keeping
the container commands self-contained. The revised recipe passed Bioconda
lint, rebuilt successfully, and passed the planning smoke test. Its container
commands were checked without fixtures locally, and the revised PR subsequently
passed the Bioconda checks. Those checks cover 0.1.0, not the newer 0.2.0a1
candidate, which has not yet been submitted as a Bioconda release.
Before `run_exports` was added, Galaxy 26.1 ran all four wrapper tests with
Conda dependency resolution enabled against the local channel and the
FAIR-PhyloFlow CLI absent from the launching shell's `PATH`. An initial run
failed because the test configuration
pointed Conda's environments directory away from Galaxy's configured prefix;
the corrected configuration passed. A separate Planemo/Galaxy test on SURF
also passed all four wrapper tests with the package resolved from a private
local channel and the separate CLI installation absent from `PATH`. After
publication, test installation through the public channels as well.

The recipe packages FAIR-PhyloFlow itself; it does not install IQ-TREE, create a
Galaxy workflow, or publish anything. Review the current Bioconda guidelines,
upstream release and maintainer metadata before submitting a recipe upstream.
