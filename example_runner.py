"""Run only reviewed examples. No user-supplied paths or external tools."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
EXAMPLES = {
    'book-to-skill': 'build_skill',
    'nein-communication-and-reflection': 'draft_check',
    'nein-cultural-discovery': 'screen_culture',
    'nein-daily-knowledge': 'daily_topic',
    'nein-english-conversation': 'practice_turn',
    'nein-everyday-curiosity': 'claim_outline',
    'nein-practical-discovery': 'compare_options',
    'nein-trend-research': 'trend_evidence',
    'planning-with-files': 'check_progress',
    'nein-learning-from-sources': 'learning_outline',
}


def paths(skill):
    script = EXAMPLES[skill]
    if script == 'learning_outline':
        return ROOT / 'learning_outline.py', ROOT / 'example.json'
    folder = ROOT / '.agents' / 'skills' / skill
    return folder / 'scripts' / (script + '.py'), folder / 'assets' / 'example.json'


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in EXAMPLES:
        sys.exit('Choose one example: ' + ', '.join(EXAMPLES))
    program, fixture = paths(sys.argv[1])
    sys.exit(subprocess.run([sys.executable, '-I', '-B', program],
                            input=fixture.read_bytes(), timeout=10).returncode)
