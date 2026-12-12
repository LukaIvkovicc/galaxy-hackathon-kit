# FAIR-PhyloFlow Conda recipe

This candidate packages FAIR-PhyloFlow `0.2.0a1` from its published [alpha
release](https://github.com/LukaIvkovicc/FAIR-PhyloFlow/releases/tag/v0.2.0a1).
The recipe pins the release archive by SHA-256 and is submitted in [Bioconda
PR #73275](https://github.com/bioconda/bioconda-recipes/pull/73275). It is not
yet available from the public Bioconda channel; check the PR's current status.

Build and test it in an isolated Conda build environment:

```bash
# Build into a private channel; conda-build also runs the recipe tests.
conda build packaging/conda --override-channels -c conda-forge -c bioconda \
  --output-folder /path/to/local-channel
```

The recipe tests imports, CLI entry points, the bundled report template and a
real planning run using the upstream example. A `0.2.0a1` candidate was built
locally, and the Galaxy wrappers passed four tests with the package resolved
from a private Conda channel. Tests of the older `0.1.0` package also passed on
SURF. The `0.2.0a1` end-to-end SURF workflow also passed with the CLI installed
separately, rather than resolved from Bioconda. After public publication, verify
installation through the public channels as well.

This recipe installs FAIR-PhyloFlow, not IQ-TREE or a Galaxy workflow. Use the
separate Galaxy IQ-TREE tool and check the workflow's recorded tool versions.
