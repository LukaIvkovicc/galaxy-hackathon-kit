# FAIR-PhyloFlow to IQ-TREE Galaxy workflow

`fair_phyloflow_to_iqtree.ga` connects a Galaxy list of aligned nucleotide FASTAs
to **Assess and plan loci → Concatenate selected loci → IQ-TREE**. Import the
file through Galaxy's **Workflows** page. The Galaxy instance must have all
three tools and their dependencies installed; the IQ-TREE wrapper is supplied
separately, not by this kit.

This example records planning wrapper `0.1.0+galaxy2`, concatenation wrapper
`0.1.0+galaxy0`, and Galaxy IUC IQ-TREE wrapper `2.4.0+galaxy1` backed by
IQ-TREE 2.4.0. It uses broad relationship inference, minimum alignment length
`1`, maximum mean missing fraction `0.5`, minimum taxa `3`, and no outgroup.
The export records the earlier 0.1.0 FAIR-PhyloFlow wrappers. If an instance
only provides the 0.2.0a1 wrappers, update the tool versions in Galaxy's
workflow editor and test the resulting workflow before relying on it.
IQ-TREE uses nucleotide data, one thread, unpartitioned `GTR+G`, seed `1729`,
and no bootstrap support analysis. Edit and save the workflow to change these
example settings; for the yeast filtering demonstration, set the planning
minimum length to `1000`. The settings and resulting tree are exploratory, not
an established biological analysis. IQ-TREE may change taxon identifiers;
inspect its job stdout and report.

On 11 December 2026, the workflow was extracted from a successful three-locus
yeast run on SURF Galaxy 26.1. The sanitized export was imported into that
same instance and rerun: all three jobs succeeded and the tree contained all
five expected renamed taxa. The full 106-locus workflow invocation and imports
into other Galaxy versions or a public Tool Shed deployment remain untested.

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
instance-specific `chromInfo` fields, and adds an interpretation note. Review
tool versions and parameters and re-import and test the resulting file before
sharing it. Extracted workflow metadata and paths should be reviewed for private
information whenever a new export is used.
