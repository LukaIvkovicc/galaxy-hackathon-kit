# FAIR-PhyloFlow to IQ-TREE Galaxy workflow

`fair_phyloflow_to_iqtree.ga` connects a Galaxy list of aligned nucleotide FASTAs
to **Assess and plan loci → Concatenate selected loci → IQ-TREE**. Import the
file through Galaxy's **Workflows** page. The Galaxy instance must have all
three tools and their dependencies installed; the IQ-TREE wrapper is supplied
separately, not by this kit.

This example records planning and concatenation wrappers `0.2.0a1+galaxy0`
and Galaxy IUC IQ-TREE wrapper `2.4.0+galaxy1` backed by IQ-TREE 2.4.0. It uses
broad relationship inference, minimum alignment length `1`, maximum mean
missing fraction `0.5`, minimum taxa `3`, and no outgroup.
IQ-TREE uses nucleotide data, one thread, unpartitioned `GTR+G`, seed `1729`,
and no bootstrap support analysis. Edit and save the workflow to change these
example settings; for the yeast filtering demonstration, set the planning
minimum length to `1000`. The settings and resulting tree are exploratory, not
an established biological analysis. IQ-TREE may change taxon identifiers;
inspect its job stdout and report.

The earlier `0.1.0` workflow was extracted from a successful three-locus
yeast run on SURF Galaxy 26.1 and rerun there after sanitization. On 12 December
2026, the updated `0.2.0a1` workflow was exported from a local Galaxy 26.1
instance, sanitized, re-imported and rerun on three yeast loci. All three jobs
succeeded; the five-taxon, 4,716-site supermatrix matched an independent
assembly and the tree contained the five expected renamed taxa. A copy with
minimum length `1000` was then run on all 106 loci on SURF Galaxy 26.1 using
the separately installed 0.2.0a1 CLI: 62 were selected and 44 excluded. The
106 input checksums, selection decisions, complete 94,101-site supermatrix and
five tree labels were independently verified. Imports into other Galaxy
versions or a public Tool Shed deployment remain untested.

## Source and regeneration

The maintained `.ga` file originates from Galaxy's **Extract Workflow** action
on a successful three-tool history. When regenerating it, extract the three
jobs in execution order with the original input collection, export the result,
and run:

```bash
# Remove the server's temporary reference-data paths after checking connections.
python workflows/prepare_workflow.py exported.ga workflows/fair_phyloflow_to_iqtree.ga
```

`prepare_workflow.py` checks the three tool IDs and connections, removes the
instance-specific `chromInfo` fields, adds an interpretation note, and labels
the selected loci, exclusions, supermatrix and tree as workflow outputs. Review
tool versions and parameters and re-import and test the resulting file before
sharing it. Extracted workflow metadata and paths should be reviewed for private
information whenever a new export is used.

## Automated workflow test

The adjacent `fair_phyloflow_to_iqtree-tests.yml` tests the exported workflow
with three small synthetic alignments: two pass the missing-data filter and one
is excluded. It checks the selected element names and files, the exclusion
reason, the expected gap-padded supermatrix, and a tree containing all four
taxa. GitHub Actions uses IQ-TREE 2.4.0 and the external IUC wrapper revision
`1625770e5e30e775063dd0f7a8c9af0bcb27815e`; the wrapper is downloaded for the
test and is not included in this kit.

To run the same test locally, install the pinned core CLI, Planemo and IQ-TREE,
and download `iqtree.xml` and `iqtree_macros.xml` from that IUC revision into the
same directory. From the kit root, set `GALAXY_ROOT` to a Galaxy checkout and
`IQTREE_GALAXY_WRAPPER` to the downloaded `iqtree.xml`. Ensure the CLI and
IQ-TREE are available on Galaxy jobs' `PATH`, then run:

```bash
# Load both kit tools and the separately supplied IQ-TREE tool in test Galaxy.
planemo test --galaxy_root "$GALAXY_ROOT" \
  --no_dependency_resolution --no_shed_install \
  --extra_tools tool --extra_tools "$IQTREE_GALAXY_WRAPPER" \
  workflows/fair_phyloflow_to_iqtree.ga
```

This exercises the Galaxy handoff with synthetic data; dependency resolution
and the complete FAIR-PhyloFlow execution and packaging route remain separate.
