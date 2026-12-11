#!/usr/bin/env python3
"""Galaxy-to-FAIR-PhyloFlow adapter; no scientific algorithm reimplementation."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import yaml


def report_plan_failure(returncode: int, results: Path) -> None:
    """Explain a failed plan using its temporary selection reports, if present.

    FAIR-PhyloFlow can write complete tables before returning a nonzero readiness
    status. Galaxy still receives that status, but stderr should explain when no
    input passed and summarize the reported reasons before the project is removed.
    """
    print(f'FAIR-PhyloFlow plan exited with code {returncode}.', file=sys.stderr)
    selected = results / '03_loci/selected_loci.tsv'
    excluded = results / '03_loci/excluded_loci.tsv'
    if not (selected.is_file() and excluded.is_file()):
        return
    with selected.open(encoding='utf-8', newline='') as stream:
        selected_rows = list(csv.DictReader(stream, delimiter='\t'))
    with excluded.open(encoding='utf-8', newline='') as stream:
        excluded_rows = list(csv.DictReader(stream, delimiter='\t'))
    if selected_rows or not excluded_rows:
        return
    # Preserve the CLI's exit status: zero selections indicate not-ready input.
    reasons = Counter(
        reason for row in excluded_rows
        for reason in row.get('exclusion_reasons', '').split(';') if reason
    )
    print('No input loci passed the selection requirements. Review the input '
          'alignments, thresholds and optional outgroup.', file=sys.stderr)
    for reason, count in reasons.most_common():
        print(f'  {reason}: {count} locus/loci', file=sys.stderr)


def write_locus_table(source, target, loci, *, manifest=None):
    """Restore input identifiers in a plan TSV and optionally record input hashes.

    ``loci`` maps temporary locus IDs to their Galaxy identifier and staged file.
    The manifest uses the metrics rows so every input decision is represented.
    """
    with source.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        columns = [*reader.fieldnames, 'collection_element_id']
        rows = list(reader)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter='\t')
        writer.writeheader()
        for row in rows:
            row['collection_element_id'] = loci[row['locus_id']][0]
            writer.writerow(row)
    if manifest is not None:
        manifest.parent.mkdir(parents=True, exist_ok=True)
        with manifest.open('w', encoding='utf-8', newline='') as stream:
            writer = csv.writer(stream, delimiter='\t')
            writer.writerow(['locus_id', 'collection_element_id', 'sha256', 'selected', 'exclusion_reasons'])
            for row in rows:
                identifier, staged = loci[row['locus_id']]
                # Galaxy may run the adapter with Python 3.10 even when the CLI
                # uses Python 3.12; stream chunks without relying on file_digest.
                checksum = hashlib.sha256()
                with staged.open('rb') as alignment:
                    for chunk in iter(lambda: alignment.read(1024 * 1024), b''):
                        checksum.update(chunk)
                digest = checksum.hexdigest()
                writer.writerow([row['locus_id'], identifier, digest, row['selected'], row['exclusion_reasons']])
    return rows


def main() -> int:
    """Run the planning CLI and translate its outputs into Galaxy datasets."""
    parser = argparse.ArgumentParser(description=__doc__)
    alignment_args = parser.add_mutually_exclusive_group(required=True)
    alignment_args.add_argument('--alignment', action='append', type=Path)
    alignment_args.add_argument('--galaxy-inputs', type=Path)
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
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--collection-metadata', type=Path)
    args = parser.parse_args()
    if args.min_length < 1 or args.min_taxa < 3 or not 0 <= args.max_missing <= 1:
        parser.error('Invalid thresholds')
    if args.galaxy_inputs:
        inputs = json.loads(args.galaxy_inputs.read_text(encoding='utf-8'))
        alignments = [(entry['identifier'], Path(entry['path'])) for entry in inputs['alignments']]
        outgroup = inputs['outgroup'] or None
    else:
        alignments = [(path.name, path) for path in args.alignment]
        outgroup = args.outgroup or None
        if len(alignments) != len({path.resolve() for _, path in alignments}):
            parser.error('Duplicate alignment paths')
    if not alignments:
        parser.error('Provide at least one aligned FASTA')
    if args.collection_metadata and len(alignments) != len({identifier for identifier, _ in alignments}):
        parser.error('Output collection requires unique input element identifiers')

    with tempfile.TemporaryDirectory(prefix='fair-phyloflow-galaxy-') as tmp:
        wd = Path(tmp)
        fasta_dir = wd / 'alignments'
        fasta_dir.mkdir()
        # Galaxy paths are opaque; keep a stable mapping to collection names while
        # staging safe filenames accepted by the existing project-oriented CLI.
        loci = {}
        for i, (identifier, original) in enumerate(alignments, start=1):
            if not original.is_file():
                parser.error(f'Input file not found: {original}')
            locus_id = f'locus_{i:04d}'
            staged = fasta_dir / f'{locus_id}.fa'
            shutil.copyfile(original, staged)
            loci[locus_id] = (identifier, staged)
        config = {
            'project': {'name': 'galaxy_phyloflow', 'outdir': str(wd / 'results')},
            'domain_pack': 'phylogenomics',
            'domain_profile': 'generic',
            'question': {'type': args.question,
                         'conflict_sensitive': args.question in {'species_delimitation', 'conflict_investigation'},
                         'needs_concordance': args.question in {'species_delimitation', 'conflict_investigation'}},
            'input': {'mode': 'locus_alignments', 'data_type': 'locus_alignments',
                      'alignments_dir': str(fasta_dir),
                      'outgroup': outgroup},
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
            print(result.stderr, file=sys.stderr)
        if result.returncode:
            report_plan_failure(result.returncode, wd / 'results')
            return result.returncode
        # Restore the original collection identifiers without changing the CLI's
        # selection decisions or rewriting the selected FASTA contents.
        tables = wd / 'results/03_loci'
        write_locus_table(tables / 'locus_metrics.tsv', args.metrics, loci, manifest=args.manifest)
        selected = write_locus_table(tables / 'selected_loci.tsv', args.selected, loci)
        write_locus_table(tables / 'excluded_loci.tsv', args.excluded, loci)
        args.route.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(wd / 'results/04_route/recommended_route.txt', args.route)
        if args.collection_metadata:
            # Galaxy discovers a dynamic list from metadata relative to the job
            # directory; staged names avoid using arbitrary identifiers as paths.
            collection_dir = Path('selected_alignments')
            (args.collection_metadata.parent / collection_dir).mkdir(parents=True, exist_ok=True)
            elements = []
            for row in selected:
                identifier, staged = loci[row['locus_id']]
                relative_path = collection_dir / staged.name
                shutil.copyfile(staged, args.collection_metadata.parent / relative_path)
                elements.append({'name': identifier, 'filename': relative_path.as_posix()})
            args.collection_metadata.write_text(
                json.dumps({'selected_alignments': {'elements': elements}}), encoding='utf-8'
            )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
