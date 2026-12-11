# Galaxy hackathon starter kit — FAIR-PhyloFlow planning and concatenation

**Status: prototype.** The planning tool returns selected FASTA alignments and provenance; a second tool prepares a concatenated alignment. The combined workflow on SURF and public distribution remain to be verified.

## What is inside

- `tool/fair_phyloflow_plan.xml`: Galaxy tool definition, with a collection-based test.
- `tool/galaxy_plan.py`: adapter that stages input FASTA files, generates `project.yaml`, invokes the existing `fair-phyloflow plan`, and returns planning reports, provenance, and a collection of selected FASTA alignments.
- `tool/fair_phyloflow_concatenate.xml` and `tool/galaxy_concatenate.py`: a Galaxy wrapper around `fair-phyloflow run --no-execute` that prepares a supermatrix and command text.
- `test-data/`: synthetic alignments, an expected supermatrix and an invalid-alignment fixture.

Both tools take a Galaxy **list collection** with one already-aligned nucleotide FASTA per locus. **Plan** accepts a scientific question, selection thresholds and an optional outgroup; it reports metrics, explains selection decisions and returns a filtered collection with a provenance manifest. **Concatenate selected loci** turns that collection into a single alignment for tree inference. Neither tool runs tree inference.

## Local validation

The original wrapper (`0.1.0+galaxy0`) passed Planemo lint and a Galaxy test using Planemo 0.75.48. A saved Planemo test report records **one passing test** in Galaxy 26.1, with no test failures or errors. The test uses three synthetic loci and checks all four outputs for expected text, including `locus_0003` in the excluded output and `route=concatenation` in the route output.

On 10 December 2026, a repeat Galaxy 26.1 test of `0.1.0+galaxy0` passed (1/1) with dependency resolution disabled and the project environment explicitly on `PATH`. A temporary diagnostic copy of the adapter recorded the executable actually selected by the Galaxy job as `/home/luka/projects/fair-phyloflow/.venv/bin/fair-phyloflow`; that editable installation points to the clean local checkout at commit `5f979044a1106cd5134d58804c08db645e77dba1`. The diagnostic copy only added executable-path logging. The original test report was preserved.

To repeat the test on this machine, select both environments explicitly from the kit directory:

```bash
PATH=/home/luka/projects/fair-phyloflow/.venv/bin:/home/luka/projects/.venvs/planemo/bin:$PATH \
  planemo test --install_galaxy --no_dependency_resolution \
  --test_data test-data tool
```

The command above tests both wrappers. It writes Planemo reports in the current directory and can replace existing reports. Use `--test_output` and `--test_output_json` to choose other paths if needed. The test used a separately installed FAIR-PhyloFlow command with dependency resolution disabled. This verifies the supplied example in that local environment; it does not establish that another Galaxy installation can resolve the dependency or that the scientific recommendations are empirically validated. A browser-submitted yeast run of the original planning wrapper completed on SURF; the updated collection output and concatenation tool still need a full handoff test there.

The updated wrapper (`0.1.0+galaxy1`) passed Planemo lint and its three-locus Galaxy 26.1 test locally on 11 December 2026. The test checks the original input identifiers, the two selected FASTA files, an exclusion reason, the provenance output and the route. An initial run exposed that Galaxy's Python 3.10 lacks `hashlib.file_digest`; the adapter now streams SHA-256 calculations in a compatible way, and the repeat test passed. This does not yet verify the full yeast collection on SURF.

On 11 December 2026 both wrappers passed Planemo lint and all three Galaxy 26.1 tests locally: the planning collection test, concatenation with gap padding, and rejection of an uneven alignment. These tests do not establish that the full yeast workflow or the IQ-TREE handoff works on SURF.

## Open the local Galaxy preview

On the machine where the existing Planemo environment was created:

```bash
source /home/luka/projects/.venvs/planemo/bin/activate
cd /home/luka/projects/galaxy-hackathon-kit/galaxy-hackathon-kit
PATH=/home/luka/projects/fair-phyloflow/.venv/bin:$PATH \
  planemo serve --install_galaxy --no_dependency_resolution tool
```

Leave the terminal running and open the address printed by Planemo. The port depends on availability; local previews have used `http://127.0.0.1:9090` and `http://127.0.0.1:9091`. Press Ctrl+C in the terminal to stop the server. These absolute paths are specific to the existing local setup; adjust them on another machine. The Galaxy execution environment must also have access to the installed `fair-phyloflow` command and its Python dependencies.

For an interactive example, upload only `locus_01.fa`, `locus_02.fa`, and `locus_03.fa` from `test-data` as FASTA, then build a list collection in that order. Select it in **FAIR-PhyloFlow: assess and plan loci**, and use broad relationship inference, minimum length `10`, maximum missing fraction `0.5`, minimum taxa `3`, and outgroup `taxon_d`. The synthetic test expects the first two loci selected, the third excluded, and the concatenation route recommended. The selected FASTAs retain their Galaxy collection identifiers; the provenance table records identifiers, SHA-256 checksums and selection decisions.

If **Run Tool** is disabled in an empty history, upload the input files and build the FASTA list collection first.

## Published yeast demonstration

The separate `Rokas-yeast-Galaxy.zip` supplied with the demo contains 106 aligned FASTA loci derived from the [Rokas yeast benchmark](https://github.com/bpp/bpp/blob/master/examples/yeast/README.md). The archive's README describes the source and conversion. Upload its `alignments/*.fa` files as a Galaxy list collection; keep the archive and source metadata with the results.

For a filtering demonstration, select broad relationship inference, leave the outgroup blank, set minimum alignment length to `1000`, maximum missing fraction to `0.5`, and minimum taxa to `3`. A local adapter check on the supplied 106 files returned 62 selected and 44 excluded, verified every input SHA-256, and checked that every selected output was byte-for-byte identical to its input. These numbers are specific to those inputs and settings, not a biological validation or a guarantee for other datasets. The original planner completed this yeast run on SURF. The updated collection output and downstream handoff still need checking there.

## From selected loci to a tree

Review the route suggestion and choose concatenation explicitly. Select the planning tool's **selected FASTA alignments** collection in **FAIR-PhyloFlow: concatenate selected loci**. It calls `fair-phyloflow run --no-execute`, returning a supermatrix and suggested command text. It follows collection order, pads taxa absent from a locus with gaps, and fails if an input locus is omitted. Each input must have at least three taxa.

The synthetic gap-padding test produces four 40-position sequences. A local adapter handoff of the 62 selected yeast loci produced five sequences of 94,101 positions; independent concatenation matched every sequence. To continue in Galaxy, provide the supermatrix to an existing IQ-TREE tool and choose an **unpartitioned** analysis: this wrapper does not produce a partition file. In a reported local IQ-TREE 2.4.0 check using `GTR+G`, seed `1729`, and two threads, IQ-TREE changed `^` to `_` in yeast tip labels. Use its log to verify that each tree tip still maps uniquely to an input taxon.

The **prepared analysis commands** are a reference from `run --no-execute`, not a directly runnable Galaxy workflow: the temporary project is removed when the job finishes. To reuse the script outside Galaxy, recreate its relative layout with the script in `04_route/` and the exported FASTA in `05_trees/concatenated_alignment.fasta`, and install the binaries for commands you run. Review the commands before executing them. Keep the planning manifest, alignment, tree and IQ-TREE log together. The Galaxy handoff to IQ-TREE has not yet been verified here.

## Local adapter smoke test

Install FAIR-PhyloFlow in a suitable Python environment, then return to the kit directory before running the adapter. Use a known source revision when reproducing a particular test; the local FAIR-PhyloFlow checkout inspected on 10 December 2026 was at `5f979044a1106cd5134d58804c08db645e77dba1`, although the saved Galaxy report does not itself record the installed revision.

```bash
git clone https://github.com/LukaIvkovicc/FAIR-PhyloFlow.git
cd FAIR-PhyloFlow
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
# Replace this with the path to your copy of the kit.
cd /path/to/galaxy-hackathon-kit
python tool/galaxy_plan.py \
  --alignment test-data/locus_01.fa \
  --alignment test-data/locus_02.fa \
  --alignment test-data/locus_03.fa \
  --question broad_relationship_inference \
  --min-length 10 --max-missing 0.5 --min-taxa 3 --outgroup taxon_d \
  --metrics /tmp/locus_metrics.tsv \
  --selected /tmp/selected_loci.tsv \
  --excluded /tmp/excluded_loci.tsv \
  --route /tmp/recommended_route.txt
```

## Next checks and limitations

- Verify the updated plan collection and concatenation tools together on SURF, then confirm a handoff to Galaxy IQ-TREE.
- `fair-phyloflow=0.1.0` is not currently published on Bioconda. The XML requirement describes a desired dependency; the local test used an existing installation instead. Agree on a reproducible dependency strategy for distribution.
- Internally the adapter stages inputs as `locus_0001`, `locus_0002`, etc. The reports map these IDs to the original Galaxy collection element identifiers, which are also used for the selected output collection.
- The automated Galaxy test covers one synthetic example, including output element names and files. Add cases for invalid inputs, empty selections, thresholds and other questions before wider distribution.
- Input files are expected to be aligned FASTA and are validated by FAIR-PhyloFlow. Synthetic fixtures do not provide scientific validation, and the route recommendation is guidance rather than a biologically validated optimal model decision.
- Tool Shed or IUC submission needs further review of dependencies, tests, metadata, licensing and packaging. A more Galaxy-native CLI could eventually accept explicit input and output paths without project-level side effects.

## Useful references

- Galaxy training: https://training.galaxyproject.org/training-material/topics/dev/tutorials/tool-from-scratch/tutorial.html
- Planemo: https://planemo.readthedocs.io/
- XML schema: https://docs.galaxyproject.org/en/latest/dev/schema.html
- IUC standards: https://galaxy-iuc-standards.readthedocs.io/en/latest/best_practices/tool_xml.html
- Existing IQ-TREE wrapper: https://github.com/galaxyproject/tools-iuc/tree/main/tools/iqtree
