"""Remove instance-specific paths from an exported Galaxy workflow.

Run with the Galaxy-exported .ga file as the first argument and the destination
as the second. The workflow is checked before writing so an unrelated export
cannot silently replace the documented three-tool demonstration.
"""

import json
import sys
from pathlib import Path


def prepare(source: Path, destination: Path) -> None:
    """Validate the three-tool handoff and remove Galaxy's local chromInfo path."""
    workflow = json.loads(source.read_text(encoding='utf-8'))
    steps = workflow['steps']
    expected = ['fair_phyloflow_plan', 'fair_phyloflow_concatenate', 'iqtree']
    actual = [step.get('tool_id') for step in steps.values() if step.get('type') == 'tool']
    if actual != expected:
        raise ValueError(f'Expected the three connected demo tools, got {actual}')
    connections = [steps['1']['input_connections']['alignments'],
                   steps['2']['input_connections']['alignments'],
                   steps['3']['input_connections']['general_options|s']]
    if [(item['id'], item['output_name']) for item in connections] != [
        (0, 'output'), (1, 'selected_alignments'), (2, 'alignment')
    ]:
        raise ValueError('Workflow inputs do not form the expected handoff')
    for step in steps.values():
        if step.get('type') == 'tool':
            state = json.loads(step['tool_state'])
            # Galaxy exports its own temporary reference-data path in this field;
            # none of these nucleotide FASTA tools uses that local reference.
            state.pop('chromInfo', None)
            step['tool_state'] = json.dumps(state)
    workflow['annotation'] = (
        'Exploratory unpartitioned handoff. Review input thresholds, model, '
        'outgroup and branch support before biological interpretation.'
    )
    destination.write_text(json.dumps(workflow, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python prepare_workflow.py SOURCE.ga DESTINATION.ga')
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
