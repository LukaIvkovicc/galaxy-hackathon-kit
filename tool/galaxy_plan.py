#!/usr/bin/env python3
"""Galaxy-to-FAIR-PhyloFlow adapter; no scientific algorithm reimplementation."""
from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--alignment', action='append', required=True, type=Path)
    parser.add_argument('--question', required=True, choices=[
        'species_delimitation', 'broad_relationship_inference',
        'clade_placement', 'published_tree_reanalysis',
        'conflict_investigation', 'reticulate_history_screening'])
    parser.add_argument('--min-length', type=int, default=1)
    parser.add_argument('--max-missing', type=float, default=0.5)
    parser.add_argument('--min-taxa', type=int, default=3)
    parser.add_argument('--outgroup', default='')
    parser.add_argument('--metrics', required=True, type=Path)
    parser.add_argument('--selected', required=True, type=Path)
    parser.add_argument('--excluded', required=True, type=Path)
    parser.add_argument('--route', required=True, type=Path)
    args = parser.parse_args()
    if args.min_length < 1 or args.min_taxa < 3 or not 0 <= args.max_missing <= 1:
        parser.error('Invalid thresholds')
    if len(args.alignment) != len(set(str(p.resolve()) for p in args.alignment)):
        parser.error('Duplicate alignment paths')

    with tempfile.TemporaryDirectory(prefix='fair-phyloflow-galaxy-') as tmp:
        wd = Path(tmp)
        fasta_dir = wd / 'alignments'
        fasta_dir.mkdir()
        for i, original in enumerate(args.alignment, start=1):
            if not original.is_file():
                parser.error(f'Input file not found: {original}')
            shutil.copyfile(original, fasta_dir / f'locus_{i:04d}.fa')
        config = {
            'project': {'name': 'galaxy_phyloflow', 'outdir': str(wd / 'results')},
            'domain_pack': 'phylogenomics',
            'domain_profile': 'generic',
            'question': {'type': args.question,
                         'conflict_sensitive': args.question in {'species_delimitation', 'conflict_investigation'},
                         'needs_concordance': args.question in {'species_delimitation', 'conflict_investigation'}},
            'input': {'mode': 'locus_alignments', 'data_type': 'locus_alignments',
                      'alignments_dir': str(fasta_dir),
                      'outgroup': args.outgroup or None},
            'analysis': {'route': 'auto', 'allow_concatenation': True,
                         'require_concordance': args.question in {'species_delimitation', 'conflict_investigation'},
                         'min_alignment_length': args.min_length,
                         'max_mean_missing_fraction': args.max_missing,
                         'min_taxa_per_locus': args.min_taxa,
                         'threads': 1},
            'execution': {'execute_when_available': False},
            'fair': {'capture_provenance': True, 'create_methods_report': True, 'package_outputs': True},
        }
        config_path = wd / 'project.yaml'
        config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding='utf-8')
        result = subprocess.run(['fair-phyloflow', 'plan', str(config_path)], capture_output=True, text=True, check=False)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=__import__('sys').stderr)
        if result.returncode:
            return result.returncode
        produced = wd / 'results'
        for source, target in [
            (produced / '03_loci/locus_metrics.tsv', args.metrics),
            (produced / '03_loci/selected_loci.tsv', args.selected),
            (produced / '03_loci/excluded_loci.tsv', args.excluded),
            (produced / '04_route/recommended_route.txt', args.route),
        ]:
            if not source.is_file():
                raise RuntimeError(f'FAIR-PhyloFlow did not produce expected output: {source}')
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
