"""Run the sentence detectors of nar:python on comment blocks, and print the codes of each block as JSON.

stdin has a JSON list of blocks. A block is `{"lines": [...], "eol": bool, "below": str}` with these values:
- the text of each comment line
- whether the comment is at the end of a line of code
- the first line of code below the comment

detect.py writes the blocks one after another into one Python file, so `agentverbs.py` reads each block as a comment of
a source file. `agentverbs.py` reads the line below a comment only to skip `NAR029` on a comment above a field. So below
each block, detect.py writes the line below the block when `FIELD_DECLARATION` matches the line, and `pass` otherwise.

The codes of a block are these:
- the `NAR0xx` codes of `checkFile()`
- `free-modifier` for a sentence of `freeModifierFile()`
- `negated-verb` for a token that spaCy parses with the dependency `neg` on a verb
- `passive` for a token that spaCy parses with the dependency `auxpass` or `nsubjpass`

Run detect.py with the Python of the lint venv. The venv has spaCy and `en_core_web_md`:
    $ ~/.local/share/narrative/lintenv/bin/python tests/benchmark/readme-tables-2026-12/detect.py < blocks.json
"""

from __future__ import annotations

import bisect
import importlib
import json
import sys
import tempfile
from pathlib import Path

import spacy


REPO_ROOT = Path(__file__).resolve().parents[3]
TOOL_DIRS = (REPO_ROOT / 'lang' / 'python' / 'tools', REPO_ROOT / 'core' / 'tools')


def main() -> int:
    # agentverbs.py imports the modules of both directories by bare name
    sys.path[:0] = map(str, TOOL_DIRS)
    agentverbs = importlib.import_module('agentverbs')
    blocks = json.load(sys.stdin)
    source_lines: list[str] = []
    first_lines: list[int] = []
    for block in blocks:
        first_lines.append(len(source_lines) + 1)
        if block['eol']:
            source_lines.append(f'x = 0  # {block["lines"][0]}')
        else:
            source_lines.extend(f'# {line}' for line in block['lines'])
            below = block['below']
            source_lines.append(below.strip() if agentverbs.FIELD_DECLARATION.match(below) else 'pass')
        source_lines.append('')
    codes: list[set[str]] = [set() for _ in blocks]
    reader = agentverbs.CachedReader.open(None)
    with tempfile.TemporaryDirectory() as scratch:
        path = Path(scratch) / 'blocks.py'
        path.write_text('\n'.join(source_lines) + '\n', encoding='utf-8')
        for finding in agentverbs.checkFile(reader, path):
            codes[bisect.bisect_right(first_lines, finding.line) - 1].add(finding.code)
        for line, _phrase, _sentence in agentverbs.freeModifierFile(reader, path):
            codes[bisect.bisect_right(first_lines, line) - 1].add('free-modifier')
    nlp = spacy.load(agentverbs.MODEL)
    texts = [' '.join(block['lines']) for block in blocks]
    for index, doc in enumerate(nlp.pipe(texts, batch_size=256)):
        if any(token.dep_ == 'neg' and token.head.pos_ in ('VERB', 'AUX') for token in doc):
            codes[index].add('negated-verb')
        if any(token.dep_ in ('auxpass', 'nsubjpass') for token in doc):
            codes[index].add('passive')
    json.dump([sorted(block_codes) for block_codes in codes], sys.stdout)
    return 0


if __name__ == '__main__':
    sys.exit(main())
