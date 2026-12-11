#!/usr/bin/env python3
"""Prepare a supermatrix through the FAIR-PhyloFlow CLI."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml


def main() -> int:
    """Build a supermatrix from Galaxy inputs and return CLI-generated commands.

    Galaxy supplies collection identifiers and data paths as JSON. Temporary
    project files are discarded after the alignment and command text are copied.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--galaxy-inputs', type=Path, required=True)
    parser.add_argument('--alignment', type=Path, required=True)
    parser.add_argument('--commands', type=Path, required=True)
    args = parser.parse_args()
    alignments = json.loads(args.galaxy_inputs.read_text(encoding='utf-8'))
    if not alignments:
        parser.error('Provide at least one selected FASTA alignment.')

    with tempfile.TemporaryDirectory(prefix='fair-phyloflow-concatenate-') as tmp:
        workdir = Path(tmp)
        input_dir = workdir / 'alignments'
        input_dir.mkdir()
        outputs = workdir / 'results'
        # Preserve collection order with safe, sortable names understood by the
        # project CLI; keep identifiers separately for understandable errors.
        staged_inputs = {}
        for index, entry in enumerate(alignments, start=1):
            staged_name = f'locus_{index:08d}.fa'
            shutil.copyfile(entry['path'], input_dir / staged_name)
            staged_inputs[staged_name] = entry['identifier']

        # Accept all valid supplied loci: filtering belongs to the previous
        # planning step, while malformed alignments must still cause a failure.
        config = {
            'project': {'name': 'galaxy_phyloflow', 'outdir': str(outputs)},
            'domain_pack': 'phylogenomics',
            'domain_profile': 'generic',
            'question': {'type': 'broad_relationship_inference'},
            'input': {
                'mode': 'locus_alignments',
                'data_type': 'locus_alignments',
                'alignments_dir': str(input_dir),
            },
            'analysis': {
                'route': 'concatenation',
                'min_alignment_length': 1,
                'min_taxa_per_locus': 3,
                'max_mean_missing_fraction': 1.0,
            },
            'execution': {'execute_when_available': False},
        }
        config_path = workdir / 'project.yaml'
        config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding='utf-8')
        result = subprocess.run(
            ['fair-phyloflow', 'run', str(config_path), '--no-execute'], check=False
        )
        if result.returncode:
            return result.returncode

        # Do not silently build a supermatrix from only part of the input list.
        tree_dir = outputs / '05_trees'
        selected_dir = tree_dir / 'selected_loci_alignments'
        omitted = [
            label for name, label in staged_inputs.items() if not (selected_dir / name).is_file()
        ]
        if omitted:
            parser.error('Input loci failed FAIR-PhyloFlow validation: ' + json.dumps(omitted))

        shutil.copyfile(tree_dir / 'concatenated_alignment.fasta', args.alignment)
        shutil.copyfile(outputs / '04_route/reproducible_commands.sh', args.commands)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
