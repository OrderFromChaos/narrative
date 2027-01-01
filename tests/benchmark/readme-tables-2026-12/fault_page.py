"""Write results/no-skill-faults.html: examples of the comment faults of the no-skill arm, with the flagged words marked.

The examples are the blocks of reviews/none/ that `markRows()` of comment_table.py marks for each of eight rows. Each
example has the code around the comment from the review file, and the code of the nar run of the same task at the same
place: the lines around the line most like the line below the no-skill comment.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/fault_page.py
"""

from __future__ import annotations

import difflib
import html
import json
import random
import re
import sys
import types
from dataclasses import dataclass
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PAGE_PATH = HERE / 'results' / 'no-skill-faults.html'
RUNS_DIR = Path.home() / '.cache' / 'narrative-eval' / 'cleanup'
MIN_MATCH_LENGTH = 25
CONTEXT_BEFORE = 6
CONTEXT_AFTER = 4
THEME_PATH = Path.home() / '.claude/plugins/cache/narrative/nar/91889b1c1f8e/skills/page/a11y-dark.css'
EXAMPLES_PER_ROW = 3
SEED = 'no-skill-faults'
# the least similarity of two lines of code for the nar comment to count as a comment of the same place
SAME_PLACE_RATIO = 0.85
ABSOLUTE = r'\b(?:every|never|whole|exactly)\b'
# each row: the mark of comment_table.py, the title, the reason, and the regex of the flagged words. A row without a
# regex marks the whole comment, because the detector reports the sentence and not the words
ROWS = (
    ('NAR029', 'Sentence without a verb', 'A label without a verb leaves the claim to the reader.', None),
    ('semicolon', 'Semicolon', 'Two facts spliced into one line.', r';'),
    (
        'absolutes: every, never, whole, exactly',
        '`every`, `never`, `whole`, `exactly`',
        'A claim about each case, which the code often can\'t back.',
        ABSOLUTE,
    ),
    ('colon', 'Clause joined by a colon', 'A label, a colon, and the fact after the colon.', r'\b[A-Za-z_][\w ]*:'),
    (
        'NAR017',
        'Agent verb on a subject that can\'t act',
        'Code or data described as a person who acts.',
        None,
    ),
    (
        'NAR025',
        '`no`, `nothing` or `none` on a noun',
        'The negation sits on a noun, and not on the verb.',
        r'\b(?:no|nothing|none|nobody)\b',
    ),
    (
        'free-modifier',
        'Free modifier',
        'A phrase without a verb after a comma, which can attach to the wrong noun.',
        r',\s[^,;:.]*$',
    ),
    ('NAR022', '`it` or `its` after two nouns', 'The pronoun has two possible nouns.', r'\bits?\b'),
)
# flags that a reader can dispute, by the start of the comment
NOTES = {
    'None: the formula': 'A label on a value, a form that human code uses too.',
    'EMPTY: a formula': 'The detector reads `gives` as an act of a person.',
}


def main() -> int:
    comment_table = importComment()
    none_items = reviewItems('none')
    blocks = comment_table.sessionBlocks('none')
    comment_table.markRows('none', blocks)
    if len(blocks) != len(none_items):
        print(f'fault_page.py: {len(blocks)} blocks and {len(none_items)} review items', file=sys.stderr)
        return 1
    chooser = random.Random(SEED)
    # an item shows in one section only
    used: set[int] = set()
    sections = []
    for mark, title, reason, pattern in ROWS:
        hits = [item for block, item in zip(blocks, none_items, strict=True) if block.marks.get(mark)]
        fresh = [item for item in hits if id(item) not in used]
        paired = [item for item in fresh if samePlace(item)]
        unpaired = [item for item in fresh if item not in paired]
        chooser.shuffle(paired)
        chooser.shuffle(unpaired)
        chosen = (paired + unpaired)[:EXAMPLES_PER_ROW]
        used.update(id(item) for item in chosen)
        examples = [exampleOf(item, pattern, samePlace(item)) for item in chosen]
        sections.append({'title': title, 'reason': reason, 'count': len(hits), 'examples': examples})
    PAGE_PATH.write_text(renderPage(sections, len(blocks)), encoding='utf-8')
    print(PAGE_PATH)
    return 0


def importComment() -> types.ModuleType:
    """Import comment_table.py. claudish_table.py looks up a .lintenv of the repository at import, and the worktree
    doesn't have one, so the import runs claudish_table.py without the lookup. The page doesn't use the lookup.
    """
    source_path = REPO_ROOT / 'tests/benchmark/round10/cycles/claudish_table.py'
    source = source_path.read_text(encoding='utf-8')
    source = source.replace("SITE = next((REPO / '.lintenv/lib').glob('python3*/site-packages'))", 'SITE = None')
    source = re.sub(r'\nmain\(\)\n', '\n', source)
    claudish = types.ModuleType('claudish_table')
    claudish.__file__ = str(source_path)
    exec(compile(source, str(source_path), 'exec'), claudish.__dict__)  # noqa: S102 - the file of this repository
    sys.modules['claudish_table'] = claudish
    sys.path.insert(0, str(HERE))
    import comment_table  # noqa: PLC0415 - after the stand-in of claudish_table

    return comment_table


@dataclass(frozen=True)
class ReviewItem:
    task: str
    place: str
    # each line of the code around the comment: the line number, the text, and whether the line is part of the comment
    lines: list[tuple[int, str, bool]]

    @property
    def below(self) -> str:
        last = max(index for index, (_, _, marked) in enumerate(self.lines) if marked)
        following = (text for _, text, _ in self.lines[last + 1 :])
        return next((text.strip() for text in following if text.strip() and not text.lstrip().startswith('#')), '')

    @property
    def text(self) -> str:
        return ' '.join(text.split('#', 1)[1].strip() for _, text, marked in self.lines if marked and '#' in text)


def reviewItems(arm: str) -> list[ReviewItem]:
    """Read the items of the review files of one arm, in the order and by the skip rule of `reviewBlocks()`."""
    items = []
    paths = sorted((HERE / 'reviews' / arm).glob('P*.md'), key=lambda path: int(path.stem[1:]))
    for path in paths:
        for part in re.split(r'\n### ', path.read_text(encoding='utf-8'))[1:]:
            code = re.search(r'```python\n(.*?)```', part, re.S)
            if code is None:
                continue
            lines = [
                (int(line[3:7]), line[8:], line.startswith('>>'))
                for line in code.group(1).splitlines()
                if len(line) >= 8
            ]
            item = ReviewItem(path.stem, part.split('\n', 1)[0].split('. ', 1)[1], lines)
            if item.text:
                items.append(item)
    return items


def samePlace(item: ReviewItem) -> ReviewItem | None:
    """The code of the nar run of the same task around the line most like the line below the no-skill comment.

    The search covers the package files of the nar run's copy, and leaves out tests and the fixture.
    """
    repo = RUNS_DIR / f'readme-{item.task}-nar' / 'repo'
    best, best_ratio = None, SAME_PLACE_RATIO
    # a short line such as `return None` matches many places of the other run
    if len(item.below) < MIN_MATCH_LENGTH:
        return None
    for path in sorted(repo.rglob('*.py')):
        parts = set(path.relative_to(repo).parts)
        if parts & {'tests', 'fixture', '.venv'} or path.name.startswith('test_'):
            continue
        lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
        for index, line in enumerate(lines):
            if not line.strip() or abs(len(line.strip()) - len(item.below)) > len(item.below):
                continue
            ratio = difflib.SequenceMatcher(None, item.below, line.strip()).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                first = max(0, index - CONTEXT_BEFORE)
                last = min(len(lines), index + CONTEXT_AFTER + 1)
                context = [(number + 1, lines[number], False) for number in range(first, last)]
                best = ReviewItem(item.task, f'{path.relative_to(repo)}:{index + 1}', context)
    return best


def exampleOf(item: ReviewItem, pattern: str | None, nar_item: ReviewItem | None) -> dict[str, object]:
    return {
        'task': item.task,
        'place': item.place,
        'code': codeOf(item, pattern),
        'note': next((note for start, note in NOTES.items() if item.text.startswith(start)), ''),
        'nar': codeOf(nar_item, None, mark=False) if nar_item else None,
        'nar_place': nar_item.place if nar_item else '',
    }


def codeOf(item: ReviewItem, pattern: str | None, *, mark: bool = True) -> dict[str, object]:
    """The code lines of an item, and the flagged spans: a line index and the flagged text of the comment of the line."""
    texts = [text for _, text, _ in item.lines]
    flags = []
    for index, (_, text, marked) in enumerate(item.lines):
        if not (mark and marked and '#' in text):
            continue
        comment = '#' + text.split('#', 1)[1]
        if pattern is None:
            flags.append({'line': index, 'text': comment[1:].strip()})
            continue
        flags += [{'line': index, 'text': match.group(0)} for match in re.finditer(pattern, comment, re.IGNORECASE)]
    return {'first': item.lines[0][0], 'text': '\n'.join(texts), 'flags': flags}


def renderPage(sections: list[dict[str, object]], block_count: int) -> str:
    theme = THEME_PATH.read_text(encoding='utf-8')
    body = []
    for section in sections:
        body.append(f'<section><h2>{inline(str(section["title"]))}</h2>')
        body.append(
            f'<p class="lead">{inline(str(section["reason"]))} <span class="count">{section["count"]} of '
            f'{block_count} comment blocks.</span></p>'
        )
        for example in section['examples']:  # type: ignore[attr-defined]
            body.append('<div class="example">')
            body.append(
                f'<div class="side"><div class="label">No skill · {example["task"]} · '
                f'{html.escape(example["place"])}</div>{codeBlock(example["code"])}</div>'
            )
            if example['nar']:
                body.append(
                    f'<div class="side"><div class="label">With the skill · {example["task"]} · '
                    f'{html.escape(example["nar_place"])}</div>{codeBlock(example["nar"])}</div>'
                )
            else:
                body.append(
                    '<div class="side empty"><div class="label">With the skill</div><p>The code of this place differs too much '
                    'in the run with the skill to match.</p></div>'
                )
            if example['note']:
                body.append(f'<p class="note">Disputed flag: {inline(example["note"])}</p>')
            body.append('</div>')
        body.append('</section>')
    return PAGE_TEMPLATE.replace('/*THEME*/', theme).replace('<!--BODY-->', '\n'.join(body)).replace(
        '<!--COUNT-->', f'{block_count:,}'
    )


def codeBlock(code: dict[str, object]) -> str:
    payload = html.escape(json.dumps(code), quote=True)
    return f'<pre><code class="language-python" data-code="{payload}"></code></pre>'


def inline(text: str) -> str:
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', html.escape(text))


PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>No-skill comment faults</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
<style>
html { background: #1b1b1f; }
body { background: #1b1b1f; color: #e4e4e7; font: 15px/1.5 system-ui, sans-serif; max-width: 1400px; margin: 2em auto;
  padding: 0 1.5em; }
h1 { font-size: 1.6em; margin-bottom: 0.2em; }
h2 { font-size: 1.25em; margin: 2em 0 0.3em; border-bottom: 1px solid #3f3f46; padding-bottom: 0.2em; }
p.lead { margin: 0.2em 0 1em; color: #d4d4d8; }
.count { color: #a1a1aa; }
.example { display: grid; grid-template-columns: 1fr 1fr; gap: 1em; margin: 0 0 1.4em; }
.side { min-width: 0; }
.label { font-size: 0.85em; color: #a1a1aa; margin-bottom: 0.3em; }
.empty p { color: #a1a1aa; font-style: italic; }
pre { margin: 0; border-radius: 6px; overflow-x: auto; }
pre code.hljs { padding: 0.7em 0.9em; font-size: 13px; line-height: 1.45; }
.ln { color: #71717a; user-select: none; display: inline-block; width: 3.2em; }
mark { background: #fde047; color: #18181b; border-radius: 2px; padding: 0 1px; }
.note { grid-column: 1 / -1; margin: 0; font-size: 0.9em; color: #fbbf24; }
code { font-family: ui-monospace, monospace; }
p code, h2 code { background: #2e2e34; padding: 0 0.3em; border-radius: 3px; }
/*THEME*/
</style>
</head>
<body>
<h1>No-skill comment faults</h1>
<p>Opus 5.5 without the Narrative skill wrote <!--COUNT--> <code>#</code> comment blocks on 19 of the 20 round 10
tasks. Each section has one fault of the comment table, the number of blocks with the fault, and examples with the
flagged words <mark>marked</mark>. Beside each example is the code of the run with the skill at the same place of the same
task, matched by the line of code below the comment.</p>
<!--BODY-->
<p class="count">The flags come from the checks of <code>nar:python</code> at master <code>91889b1</code> and the regexes
of <code>claudish_table.py</code>. A section without a word-level match marks the whole comment, because the check
reports the sentence. The runs are in <code>tests/benchmark/readme-tables-2026-12/reviews/</code>.</p>
<script>
function escapeHtml(text) {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;');
}
for (const element of document.querySelectorAll('code[data-code]')) {
  const code = JSON.parse(element.dataset.code);
  // without highlight.js, such as in a preview without network, color the comment of each line only
  const lines = window.hljs
    ? hljs.highlight(code.text, {language: 'python'}).value.split('\\n')
    : code.text.split('\\n').map((line) => {
      const at = line.indexOf('#');
      return at < 0 ? escapeHtml(line)
        : escapeHtml(line.slice(0, at)) + '<span class="hljs-comment">' + escapeHtml(line.slice(at)) + '</span>';
    });
  for (const flag of code.flags) {
    const target = escapeHtml(flag.text);
    const line = lines[flag.line];
    const at = line.lastIndexOf(target);
    if (at >= 0) {
      lines[flag.line] = line.slice(0, at) + '<mark>' + target + '</mark>' + line.slice(at + target.length);
    }
  }
  element.innerHTML = lines.map((line, index) => '<span class="ln">' + (code.first + index) + '</span>' + line)
    .join('\\n');
  element.classList.add('hljs');
}
</script>
</body>
</html>
"""


if __name__ == '__main__':
    sys.exit(main())
