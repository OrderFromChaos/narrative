r"""Flag comments and docstrings whose subject cannot act, cut or joined clauses, and unclear pronouns.

NAR017 is an agent verb on a subject that cannot act. NAR020 is a clause without a subject before `, so`:
`Named, so a recreated container gets it back`. The rewrite has a subject:
`Named volumes persist when a container is recreated`. A subordinate clause before `, so` is flagged too:
`Whether some terms differ by mode, so the mode is an input`. That sentence doesn't have a main clause before `, so`.

NAR021 is a clause that `as` or `, where` joins to a sentence: `a float, as in the machines' code`, `As the EBF.`,
`as the recipe works it out`, and in a comment `the values it takes, where the spec has no range`. To fix a NAR021
finding, cut the clause, or make the clause's fact a new sentence.

NAR025 is `no`, `nothing`, `none`, or `nobody` on a subject or an object, or after `is`: `writes nothing`,
`is no proof`, `no invoice is sent twice`. To fix a NAR025 finding, put the negation on the verb:
`doesn't write a file`. A negation in a phrase after a preposition, such as `a time with no offset`, is left out, and so
is the Python value `None`.

NAR026 is a condition as a phrase after `at`, `with`, `without`, `beside`, `against`, `on`, `under`, or `over` and a
comma, at the start of a sentence: `With a full disk, export() deletes the partial file`. To fix a NAR026 finding, write
the condition as a clause after `when` or `if`. An opener with a platform, such as `On Windows,`, is left out.

NAR029 is a sentence without a verb in a comment or a docstring: `Such as an upgrade chip.`, `In tooltip order.`,
`The parser and the word lists, loaded once per run.` on a class. A sentence that opens with a verb, such as
`Returns the cached copy.`, has a verb. A passage on a field or a constant, a list item, the text of a `@param`,
`@return` or `@throws` tag, and an entry under `Args:` or `Returns:` are left out, and so are a label before a colon, a
parenthesis and a divider. To fix a NAR029 finding, write a sentence with a subject and a verb, or cut the sentence.

NAR022 is `it` or `its` after two or more singular nouns in one sentence:
`PumpController extends MachineBase, and it ticks every second`. A reader can take the pronoun for either noun, even
when only one of the nouns makes sense. A noun for a person, such as `reader`, is not counted, because `it` never stands
for a person. A span in backticks counts as a noun. To fix a NAR022 finding, cut `its` when the sentence means the same
without `its`. Otherwise repeat the noun that the pronoun stands for, as a possessive such as `the worker's` for `its`,
or split the sentence.

`a period ranks by its newest snapshot` makes a period rank, and `the report names it` makes a report speak. A subject
acts when it is a person, an animal, a role such as `caller`, or a pronoun for one. A noun made from a verb with no
person sense in common use, such as `solver`, is the name of a program and cannot act. A verb counts as mental when its
most frequent WordNet sense is cognition, communication, or perception, or when the verb is on MIND_EXTRA. A verb counts
as an agent verb when VerbNet puts the verb's most frequent sense in a class in which each frame has an animate subject:
`the default config sends the job`, `the fallback places the file`. Verbs on LITERAL never count, and `show` is fine
after a noun on PAGE_PARTS: `the table below shows the totals`. A British spelling is read as the American one that the
word lists use: `honour` as `honor`.

There are six ways to read a subject and its verb, because the parse of a terse comment is often wrong on words that are
both noun and verb (`a plan marks`):
- the dependency parse: a nominal subject of a verb, with `that` and `which` read as the noun their clause attaches to
- a coordinated verb takes the subject of the verb's clause: `the file is malformed, or names a zone`
- a verb joined by `and` or `or` to a verb of the same form takes the subject of the other verb:
  `the scan can stop early and list no files`
- an `-ing` modifier with an object takes the noun before the modifier as subject: `a policy deciding it`
- agreement: after a singular determiner, a noun followed by an `-s` word makes that word a verb
- a modal: `a policy can judge`
The coordination and agreement readings take mental verbs only. They read an `-s` word as a verb without the parse, and
agent verbs such as `bill` and `rule` are also nouns. A passive verb with `by` and a verb such as `pick` in
`tries to pick` are not read: on the test corpus, most such pairs are verbs that code performs, such as
`keyed by resource id`.

It imports spaCy and loads its `en_core_web_md` model, both pinned in requirements-lock.txt. verify.py runs it with the
interpreter of the lint venv.

A directory expands to the source files of the language that codeprose.py reads. A Markdown, HTML, or plain text file is
checked when the file is named, through prose.py.

Usage, with the shared lint venv of SKILL.md (Scripts\python.exe in place of bin/python on Windows):
    $ ~/.local/share/narrative/lintenv/bin/python agentverbs.py src/ README.md docs/report.html
    src/join.py:73: NAR017 'period ranks': agent verb on a subject that cannot act
    src/store.py:12: NAR020 'Named': clause with no subject before ", so"
    src/tiers.py:30: NAR021 'as in': clause joined by "as" or ", where". Cut the clause, or make its fact a new sentence
    src/pump.py:8: NAR022 'it runs': pronoun after two or more singular nouns. Cut `its` when the sentence means...
    src/export.py:14: NAR025 'writes nothing': no, nothing or none on a subject or an object. Put the negation on...
    src/export.py:20: NAR026 'With a full disk': a condition as a phrase before a comma. Write a clause after when or if
    README.md:40: NAR017 'table shows': agent verb on a subject that cannot act
    $ ~/.local/share/narrative/lintenv/bin/python agentverbs.py --review src/ README.md
    src/join.py:40: 'path breaks'
    $ ~/.local/share/narrative/lintenv/bin/python agentverbs.py --pronouns src/
    $ ~/.local/share/narrative/lintenv/bin/python agentverbs.py --free-modifiers src/
    src/queue.py:7: ', in one list for each tenant': 'The retry jobs, in one list for each tenant.'
    src/join.py:52: it: 'Its newest snapshot wins.' after 'A period has several snapshots.'
    $ ~/.local/share/narrative/lintenv/bin/python agentverbs.py --lines sample.txt
    $ ~/.local/share/narrative/lintenv/bin/python agentverbs.py --score gold.tsv
    precision 1.00, recall 0.91 (29 of 32 found, 0 false)

A line with `# noqa: NAR017`, `# noqa: NAR020`, `# noqa: NAR021`, `# noqa: NAR022`, `# noqa: NAR025`,
`# noqa: NAR026`, or a bare `# noqa` is skipped for that code. In a page, the comment is `<!-- noqa: NAR017 -->`.

`--review` lists every other subject that cannot act, with its verb, for the manual prose review: a verb that is not
stative, such as `breaks` or `stays`, and a verb on LITERAL unless the verb has a direct object and code as the subject:
`the spec runs it` is listed, `PlanLoader reads the plan file` is not. A verb whose subject receives, such as `gets`, is
never listed. An `-s` word after another noun is on the list too when only a verb fits there and spaCy tags a noun:
`the path breaks`. A reader decides whether the subject can perform the verb. The list isn't a finding, and the exit
code is 0.

`--pronouns` lists every sentence with `it`, `its`, or a standalone `that`, each after the sentence before. spaCy
doesn't resolve coreference, so a reader names the noun for each pronoun. The list isn't a finding, and the exit code is
0.

`--free-modifiers` lists every sentence with a free modifier: a phrase without a verb after a comma, that opens with a
preposition, a past participle or a number, such as `, in one list for each tenant`. A reader writes the phrase as a
clause or a separate sentence, or cuts the phrase. A phrase after `and`, `or`, `but`, `so`, or `then`, a list of numbers
and a list of prepositions are left out. The list isn't a finding, and the exit code is 0.

Each of the three lists stops after 1000 entries, and the last line of the list is the command for the next 1000:
--from-pair N with --review, --from-pronoun N with --pronouns, and --from-modifier N with --free-modifiers. --since and
--all-sentences remove the limit.

--since REF limits the checks and the lists to passages with a line that the diff against merge-base(HEAD, REF) adds or
changes.

--cache PATH stores spaCy results in PATH between runs. Each entry is keyed by passage text. The cache is discarded when
agentverbs.py, words.json, spaCy, or the spaCy model changes, and spaCy is loaded only when a passage is not in the
cache.

Exit codes:
    0  nothing flagged, or a review or pronoun list printed
    1  at least one line flagged
    2  git failed for --since, or REF isn't a commit
"""

from __future__ import annotations

import argparse
import bisect
import hashlib
import importlib.metadata
import itertools
import json
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar, cast

import codeprose
import prose
import spacy
import wording
from prose import Passage
from spacy.language import Language
from spacy.tokens import Doc, Token


CODE = 'NAR017'
MESSAGE = 'agent verb on a subject that cannot act'
FRAGMENT_CODE = 'NAR020'
FRAGMENT_MESSAGE = 'clause with no subject before ", so"'
CONNECTIVE_CODE = 'NAR021'
CONNECTIVE_MESSAGE = 'clause joined by "as" or ", where". Cut the clause, or make its fact a new sentence'
PRONOUN_CODE = 'NAR022'
PRONOUN_MESSAGE = (
    'pronoun after two or more singular nouns. Cut `its` when the sentence means the same without `its`. '
    "Otherwise repeat the noun, as a possessive such as `the worker's` for `its`, or split the sentence"
)
NEGATION_CODE = 'NAR025'
NEGATION_MESSAGE = 'no, nothing or none on a subject or an object. Put the negation on the verb'
OPENER_CODE = 'NAR026'
OPENER_MESSAGE = 'a condition as a phrase before a comma. Write a clause after when or if'
VERBLESS_CODE = 'NAR029'
VERBLESS_MESSAGE = 'sentence without a verb. Write a sentence with a subject and a verb, or cut the sentence'
WORDS_PATH = Path(__file__).resolve().parent / 'words.json'
MODEL = 'en_core_web_md'

# verbs whose most frequent WordNet sense is not a mind class, but which make their subject a mind
MIND_EXTRA = frozenset({'keep', 'hold', 'carry', 'own', 'want', 'need', 'find', 'mark', 'treat', 'care'})
# what code does, and stative verbs for a relation rather than an act
LITERAL = frozenset({
    'return', 'raise', 'read', 'write', 'call', 'skip', 'parse', 'yield', 'print', 'log', 'match',
    'compare', 'accept', 'reject', 'contain', 'count', 'sort', 'map', 'have', 'be', 'fail', 'admit',
    'split', 'follow', 'drop', 'stop', 'start', 'run', 'pass', 'take', 'mean', 'imply', 'indicate',
    'look', 'seem', 'appear', 'specify', 'require', 'signal', 'point', 'check', 'will', 'decode',
    'encode', 'subtract', 'refer', 'resolve', 'iterate', 'compute', 'rewrite', 'use', 'open', 'close',
    'copy', 'shadow', 'nest', 'implement', 'put', 'import', 'reach', 'remove', 'collect', 'load',
    'feed', 'receive', 'meet',
})  # fmt: skip
# verbs of a relation, never an act. reviewPairs() skips them for every subject
RELATION_VERBS = frozenset({'be', 'have', 'will'})
# verbs whose subject receives and doesn't act: `every block of the column gets the sky light`. reviewPairs() skips them
# for every subject
RECEIVING_VERBS = frozenset({'get', 'receive', 'gain'})
# nouns for a piece of code. A LITERAL verb with a direct object and a subject on this list is an operation of code
CODE_NOUNS = frozenset({
    'method', 'function', 'class', 'this', 'test', 'loader', 'call', 'constructor', 'override', 'lambda',
    'script', 'check', 'helper', 'query', 'regex', 'pattern', 'command', 'task', 'loop', 'field', 'record',
    'interface', 'module', 'program', 'tool', 'code', 'getter', 'setter',
})  # fmt: skip
ROLES = frozenset({
    'i', 'you', 'we', 'he', 'she', 'they', 'who', 'someone', 'nobody', 'everyone', 'user', 'caller',
    'reader', 'developer', 'operator', 'customer', 'maintainer', 'reviewer', 'whoever', 'anyone',
    'anybody', 'somebody', 'person', 'people', 'agent', 'subagent',
})  # fmt: skip
# noun.person in WordNet, but programs in code
PROGRAMS = frozenset({
    'scanner', 'exporter', 'importer', 'writer', 'sender', 'receiver', 'listener', 'watcher',
    'worker', 'server', 'client', 'scheduler', 'runner', 'checker', 'validator', 'formatter',
    'handler', 'parser', 'loader', 'reporter',
})  # fmt: skip
SINGULAR_DETERMINERS = frozenset({'a', 'an', 'each', 'every', 'this', 'its', 'one'})
# a container verb counts only with an object. `a file holds bytes` counts, `a rule holds` doesn't  # noqa: NAR016
CONTAINER_VERBS = frozenset({'hold', 'keep', 'carry', 'own'})
# an object or clause that makes a verb take the VerbNet frame with an animate subject
AGENT_OBJECTS = frozenset({'dobj', 'iobj', 'dative', 'ccomp', 'xcomp', 'prt'})
MODALS = frozenset({'can', 'cannot', 'could', 'would', 'will', 'may', 'might', 'must', 'should'})
# matches:
# `raw_at`
# `f()`
# `mixedCase`
# rejects:
# `plain`
IDENTIFIER = re.compile(r'[_()`.\[\]]|[a-z][A-Z]')
# a quoted span is code or an example, and isn't a sentence of the comment
# matches:
# a span in backticks
# `'name'`
# rejects:
# `don't`
QUOTED = re.compile(r"`[^`]*`|(?<!\w)'[^'\n]+'(?!\w)")
AGREEMENT_WINDOW = 5
# nouns for a part of the page, which may take `show`: `the table below shows the totals`
PAGE_PARTS = frozenset({
    'table', 'figure', 'diagram', 'graph', 'chart', 'plot', 'image', 'screenshot', 'example',
    'comparison', 'illustration', 'page',
})  # fmt: skip
# British spellings, and the American ones that WordNet lists: `honour`, `recognise`, `analyse`
SPELLINGS = (('our', 'or'), ('ise', 'ize'), ('yse', 'yze'))
SO_JOIN = re.compile(r',\s+so\b')
# a clause opened by one of these words is subordinate, and isn't a main clause before `, so`
SUBORDINATORS = frozenset({'whether', 'if', 'because', 'when', 'while', 'although', 'though', 'unless', 'since'})
# matches:
# `a float, as in the machines' code`
# rejects:
# `stored as in-memory rows`
AS_IN = re.compile(r'\bas in\b(?!-)', re.IGNORECASE)
# matches:
# `the values it takes, where the spec has no range`
WHERE_JOIN = re.compile(r',\s+where\b')
# `as` in these phrases compares two things, and doesn't open a clause: `the same as`, `such as`
COMPARING_AS = frozenset({'same', 'such', 'well', 'soon', 'long', 'far', 'much', 'many'})
PRONOUN_OBJECTS = frozenset({'it', 'them'})
# a pronoun that NAR022 checks, and the tags of a singular noun that the pronoun could stand for
CHECKED_PRONOUNS = frozenset({'it', 'its'})
SINGULAR_NOUN_TAGS = frozenset({'NN', 'NNP'})
# a span in backticks is masked as this word, and stands for a name in the code
MASK_WORD = 'value'
# a name in a javadoc tag, kept in the backticks by codeprose.py of Java. reviewPairs() reads the name bare
# matches:
# `{@link #lang}`
# `{@code ModifierKind}`
# `{@linkplain PlanReader the reader}`
# rejects:
# `lang`
JAVADOC_NAME = re.compile(r'`\{@(?:code|link|linkplain) ([^`}]+)\}`')
# a word between two of these is a mention, such as `"it"`, and not a pronoun
QUOTE_MARKS = frozenset({'"', '\u201c', '\u201d'})
FINITE_TAGS = frozenset({'VBZ', 'VBP', 'VBD', 'MD'})
# the parse of a longer clause before `, so` is unreliable
FRAGMENT_MAX_WORDS = 8
# matches:
# ` * @param planPath where the plan file is`
# ` * @return the plans, sorted by name`
DOC_TAG = re.compile(r'^\s*(?:\*\s*)?@(?:param|return|throws|exception)\b')
# matches:
# `    Returns:`
DOC_SECTION = re.compile(r'^\s*(?:Args|Arguments|Returns|Yields|Raises|Attributes|Keys)\s*:\s*$')
# a declaration of a field or a constant, after a comment on the declaration
# matches:
# `    private final LongSupplier getter;`
# `    public static final ModifierKind COIL = new IntKind("coil");`
# `CACHE_DIR = Path('.narrative_cache')`
# `    line: int`
# `    NONE,`
# `    COIL("coil", 1),`
# rejects:
# `    public long get() {`
# `def main() -> int:`
FIELD_DECLARATION = re.compile(
    r'^\s*(?:(?:public|private|protected|static|final|transient|volatile|@\w+(?:\([^)]*\))?)\s+)*'
    r'[\w<>\[\], .?]+\s+[A-Za-z_]\w*\s*(?:=|;)'
    r'|^\s*[A-Z][A-Z0-9_]*\s*(?:\(.*\))?\s*[,;]?\s*(?:\{\s*)?$'
    r'|^\s*[A-Za-z_][\w.]*\s*(?::\s*[^=(]+)?=(?!=)'
    r'|^\s*[a-z_]\w*\s*:\s*[\w\[\]|., ]+$',
)
# the start of a comment line, or the end of a block comment between a comment and the declaration below
COMMENT_LINE = re.compile(r'^\s*(?:#|//|/?\*|\*/)')
# the comment marker at the start of a line, with the space after the marker: `# `, `// `, `/** `, ` * `
COMMENT_MARK = re.compile(r'^\s*(?:#+|/{2,}|/\*+|\*(?!/))\s?')
# a word or a run of symbols that isn't a sentence: an editor region, a divider
# matches:
# `region Setters`
# `--- Auto-layout ---`
MARKER = re.compile(r'(?:end)?region\b|[-=#*~]{3,}')
# the roles of a noun that a negation must not have: the subject, the object, and the noun after `is`
NEGATED_DEPS = frozenset({'nsubj', 'nsubjpass', 'dobj', 'attr', 'oprd'})
NEGATING_PRONOUNS = frozenset({'nothing', 'none', 'nobody'})
# matches:
# `With a full disk, export() deletes the partial file`
# `at 1,000 requests per second, the queue grows`
# rejects:
# `When the disk is full, export() deletes the partial file`
# `at least one finding, or the code does not compile`
CONDITION_OPENER = re.compile(
    r'^(?:at(?!\s+(?:least|most|once|first|last|all|times)\b)|with|without|beside|against|on|under|over)\s+[^,.;:]{1,80},',
    re.IGNORECASE,
)
# matches:
# `On Windows,`
# `Under Python 3.10,`
PLATFORM_OPENER = re.compile(
    r'^(?:on|under|with)\s+(?:Windows|Linux|macOS|Mac|POSIX|Unix|Solaris|FreeBSD|BSD|Android|iOS|Python|Java|JDK|Forge|Minecraft)\b',
    re.IGNORECASE,
)
# the words that open a phrase after a comma without making the phrase a free modifier
LIST_WORDS = frozenset({'and', 'or', 'but', 'so', 'then', 'nor'})


def main() -> int:
    """Check the paths given, list their subject and verb pairs for review, or flag or score a text file.

    Returns:
        1 when a line is flagged, otherwise 0. Scoring and the review list always return 0.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('paths', nargs='*', type=Path)
    parser.add_argument('--lines', type=Path, help='flag each line of a plain text file')
    parser.add_argument('--score', type=Path, help='score against a label<TAB>text file')
    parser.add_argument('--review', action='store_true', help='list every other subject that cannot act, with its verb')
    parser.add_argument('--pronouns', action='store_true', help='list every sentence with a pronoun, for the review')
    parser.add_argument('--free-modifiers', action='store_true', help='list every sentence with a free modifier')
    parser.add_argument('--from-pair', type=int, default=1, help='with --review, start the list at this pair')
    parser.add_argument('--from-pronoun', type=int, default=1, help='with --pronouns, start the list at this sentence')
    parser.add_argument('--from-modifier', type=int, default=1, help='with --free-modifiers, start at this sentence')
    parser.add_argument('--all-sentences', action='store_true', help='with a review list, list every entry')
    parser.add_argument('--since', help='check only the passages changed since merge-base(HEAD, SINCE)')
    parser.add_argument('--cache', type=Path, help='a file that keeps the spaCy results between runs')
    args = parser.parse_args()

    reader = CachedReader.open(args.cache)
    if args.score:
        return scoreLabels(reader, args.score)
    try:
        changed = wording.readChangedLines(args.since, Path.cwd(), *codeprose.GIT_PATTERNS) if args.since else None
    except wording.GitError as exc:
        print(f'agentverbs.py: {exc}', file=sys.stderr)
        return 2

    checked_files = discoverFiles(args.paths)
    if changed is not None:
        checked_files = [path for path in checked_files if wording.isPage(path) or path.resolve() in changed]
    paged = changed is None and not args.all_sentences
    cache_arguments = ['--cache', str(args.cache)] if args.cache else []
    if args.review:
        listed = [
            f'{checked_file}:{line}: {pair!r}'
            for checked_file in checked_files
            for line, pair in reviewFile(reader, checked_file, wording.changedLinesOf(changed, checked_file))
        ]
        if paged:
            option = ['agentverbs.py', '--review', '--from-pair']
            arguments = [*args.paths, *cache_arguments]
            listed = wording.listPage(listed, args.from_pair, unit='pairs', option=option, arguments=arguments)
        print(*listed, sep='\n')
        reader.save()
        return 0
    if args.pronouns:
        listed = []
        for checked_file in checked_files:
            for entry in pronounFile(reader, checked_file, wording.changedLinesOf(changed, checked_file)):
                after = f' after {entry.previous!r}' if entry.previous else ''
                listed.append(f'{checked_file}:{entry.line}: {entry.pronouns}: {entry.sentence!r}{after}')
        if paged:
            option = ['agentverbs.py', '--pronouns', '--from-pronoun']
            arguments = [*args.paths, *cache_arguments]
            listed = wording.listPage(listed, args.from_pronoun, unit='sentences', option=option, arguments=arguments)
        print(*listed, sep='\n')
        reader.save()
        return 0
    if args.free_modifiers:
        listed = [
            f'{checked_file}:{line}: {phrase!r}: {sentence!r}'
            for checked_file in checked_files
            for line, phrase, sentence in freeModifierFile(
                reader,
                checked_file,
                wording.changedLinesOf(changed, checked_file),
            )
        ]
        if paged:
            option = ['agentverbs.py', '--free-modifiers', '--from-modifier']
            arguments = [*args.paths, *cache_arguments]
            listed = wording.listPage(listed, args.from_modifier, unit='sentences', option=option, arguments=arguments)
        print(*listed, sep='\n')
        reader.save()
        return 0
    if args.lines:
        flagged = 0
        for text in args.lines.read_text(encoding='utf-8').splitlines():
            hits = [
                *reader.agentVerbs(text),
                *(f'{head},' for head in reader.fragments(text)),
                *reader.connectives(text, page=False),
                *reader.ambiguousPronouns(text),
                *reader.negations(text),
                *conditionOpeners(text),
            ]
            if hits:
                flagged += 1
                print(f'{text}   <- {"; ".join(hits)}')
        return 1 if flagged else 0

    findings: list[Finding] = []
    for checked_file in checked_files:
        findings.extend(checkFile(reader, checked_file, wording.changedLinesOf(changed, checked_file)))
    reader.save()
    messages = {
        CODE: MESSAGE,
        FRAGMENT_CODE: FRAGMENT_MESSAGE,
        CONNECTIVE_CODE: CONNECTIVE_MESSAGE,
        PRONOUN_CODE: PRONOUN_MESSAGE,
        NEGATION_CODE: NEGATION_MESSAGE,
        OPENER_CODE: OPENER_MESSAGE,
        VERBLESS_CODE: VERBLESS_MESSAGE,
    }
    for finding in findings:
        message = messages[finding.code]
        print(f'{finding.checked_file}:{finding.line}: {finding.code} {finding.hit!r}: {message}')
    return 1 if findings else 0


def scoreLabels(reader: CachedReader, labels_path: Path) -> int:
    """Compare the check with hand labels: `agent` or `ok`, a tab, then the line.

    Returns:
        0, after printing precision, recall, and every disagreement.
    """
    found = false = missed = labelled = 0
    for row in labels_path.read_text(encoding='utf-8').splitlines():
        label, text = row.split('\t', 1)
        hits = reader.agentVerbs(text)
        labelled += label == 'agent'
        if hits and label == 'agent':
            found += 1
        elif hits:
            false += 1
            print(f'false: {text}   <- {"; ".join(hits)}')
        elif label == 'agent':
            missed += 1
            print(f'missed: {text}')

    precision = found / max(found + false, 1)
    recall = found / max(labelled, 1)
    print(f'precision {precision:.2f}, recall {recall:.2f} ({found} of {labelled} found, {false} false)')
    return 0


def discoverFiles(paths: list[Path]) -> list[Path]:
    """Expand each directory to the source files below it, and keep each file named.

    A page below a directory is left out, so a run over `src/` does not check every README and vendored HTML file in the
    directory.

    Returns:
        The files to check, in the order given.
    """
    files: list[Path] = []
    for target in paths:
        files.extend(wording.findFiles(target, *codeprose.GIT_PATTERNS) if target.is_dir() else [target])
    return files


def checkFile(reader: CachedReader, checked_file: Path, changed_lines: set[int] | None = None) -> list[Finding]:
    """Flag every comment and docstring passage of a source file, or every passage of a page.

    A passage is checked as one text, so a sentence wrapped over several lines is parsed whole. In a source file, a noqa
    on any line of a passage silences that code for the whole passage. A paragraph of a page can run to many sentences,
    so in a page a noqa silences only the findings on the line of the noqa. `changed_lines` limits the check to passages
    with a changed line.

    Returns:
        One finding per agent verb and per clause with no subject, on the line of the finding's last word.
    """
    source = checked_file.read_text(encoding='utf-8')
    if checked_file.suffix.lower() in prose.PROSE_SUFFIXES:
        suppressed = prose.suppressedCodes(source)
        passages = changedPassages(prose.readPassages(checked_file), changed_lines)
        findings = passageFindings(reader, checked_file, passages, {}, page=True)
        return [f for f in findings if not (suppressed.get(f.line, set()) & {f.code, 'ALL'})]
    passages = changedPassages(
        codeprose.readCommentPassages(source, checked_file.suffix),
        changed_lines,
    )
    codes = (CODE, FRAGMENT_CODE, CONNECTIVE_CODE, PRONOUN_CODE, NEGATION_CODE, OPENER_CODE, VERBLESS_CODE)
    silenced = {code: silencedLines(source, code) for code in codes}
    findings = passageFindings(reader, checked_file, passages, silenced, page=False)
    for passage in sentencePassages(source, passages):
        if not silenced[VERBLESS_CODE] & set(passage.lines):
            findings.extend(
                Finding(checked_file, passage.lineOf(hit), VERBLESS_CODE, hit) for hit in reader.verbless(passage.text)
            )
    return sorted(findings, key=lambda finding: finding.line)


def passageFindings(
    reader: CachedReader,
    checked_file: Path,
    passages: list[Passage],
    silenced: dict[str, set[int]],
    *,
    page: bool,
) -> list[Finding]:
    """Flag each passage, leaving out a code for every passage with a line in that code's silenced set.

    Returns:
        The findings in passage order.
    """
    findings: list[Finding] = []
    for passage in sorted(passages, key=lambda passage: passage.lines[0]):
        lines = set(passage.lines)
        hits = (
            (CODE, reader.agentVerbs),
            (FRAGMENT_CODE, reader.fragments),
            (CONNECTIVE_CODE, lambda text: reader.connectives(text, page=page)),
            (PRONOUN_CODE, reader.ambiguousPronouns),
            (NEGATION_CODE, reader.negations),
            (OPENER_CODE, conditionOpeners),
        )
        for code, find in hits:
            if not silenced.get(code, set()) & lines:
                findings.extend(Finding(checked_file, passage.lineOf(hit), code, hit) for hit in find(passage.text))
    return findings


def reviewFile(
    reader: CachedReader,
    checked_file: Path,
    changed_lines: set[int] | None = None,
) -> list[tuple[int, str]]:
    """List the subject and verb pairs of one file for review, leaving out what a NAR017 noqa silences.

    `changed_lines` limits the list to passages with a changed line.

    Returns:
        The line and the `subject verb` of each pair, in passage order.
    """
    source = checked_file.read_text(encoding='utf-8')
    page = checked_file.suffix.lower() in prose.PROSE_SUFFIXES
    if page:
        passages = changedPassages(prose.readPassages(checked_file), changed_lines)
        silenced = {number for number, codes in prose.suppressedCodes(source).items() if codes & {CODE, 'ALL'}}
    else:
        passages = changedPassages(
            codeprose.readCommentPassages(source, checked_file.suffix),
            changed_lines,
        )
        silenced = silencedLines(source, CODE)
    pairs: list[tuple[int, str]] = []
    for passage in sorted(passages, key=lambda passage: passage.lines[0]):
        # a noqa in a source file covers the whole passage, in checkFile() too
        if not page and silenced & set(passage.lines):
            continue
        for pair in reader.reviewPairs(passage.text):
            if (line := passage.lineOf(pair)) not in silenced:
                pairs.append((line, pair))
    return pairs


def pronounFile(reader: CachedReader, checked_file: Path, changed_lines: set[int] | None = None) -> list[PronounLine]:
    """List each sentence of one file with a pronoun, for the review.

    `changed_lines` limits the list to passages with a changed line.

    Returns:
        One entry per sentence, in passage order.
    """
    source = checked_file.read_text(encoding='utf-8')
    if checked_file.suffix.lower() in prose.PROSE_SUFFIXES:
        passages = changedPassages(prose.readPassages(checked_file), changed_lines)
    else:
        passages = changedPassages(
            codeprose.readCommentPassages(source, checked_file.suffix),
            changed_lines,
        )
    listed: list[PronounLine] = []
    for passage in sorted(passages, key=lambda passage: passage.lines[0]):
        # Passage.text is the lines joined by single spaces. ends is the offset after each line, for bisect_right()
        ends = list(itertools.accumulate(len(text) + 1 for text in passage.texts))
        cursor = 0
        for pronouns, sentence, previous in reader.pronounSentences(passage.text):
            cursor = max(passage.text.find(sentence, cursor), 0)
            line = passage.lines[bisect.bisect_right(ends, cursor)]
            listed.append(PronounLine(line, pronouns, sentence, previous))
    return listed


def freeModifierFile(
    reader: CachedReader,
    checked_file: Path,
    changed_lines: set[int] | None = None,
) -> list[tuple[int, str, str]]:
    """List each sentence of one file with a free modifier, for the review.

    When `changed_lines` is given, only the passages with a changed line are listed.

    Returns:
        The line, the phrase and the sentence of each free modifier, in passage order.
    """
    source = checked_file.read_text(encoding='utf-8')
    if checked_file.suffix.lower() in prose.PROSE_SUFFIXES:
        passages = changedPassages(prose.readPassages(checked_file), changed_lines)
    else:
        passages = changedPassages(codeprose.readCommentPassages(source, checked_file.suffix), changed_lines)
    listed: list[tuple[int, str, str]] = []
    for passage in sorted(passages, key=lambda passage: passage.lines[0]):
        for phrase, sentence in reader.freeModifiers(passage.text):
            listed.append((passage.lineOf(phrase.lstrip(', ')), phrase, sentence))
    return listed


def conditionOpeners(text: str) -> list[str]:
    """Find each sentence that opens with a condition as a phrase before a comma: `With a full disk, ...`.

    Returns:
        The phrase before the comma, per sentence.
    """
    hits: list[str] = []
    for sentence in re.split(r'(?<=[.!?])\s+', text.strip()):
        if (opener := CONDITION_OPENER.match(sentence)) and not PLATFORM_OPENER.match(sentence):
            hits.append(opener.group(0).rstrip(',').strip())
    return hits


def changedPassages(passages: list[Passage], changed_lines: set[int] | None) -> list[Passage]:
    return [passage for passage in passages if changed_lines is None or changed_lines & set(passage.lines)]


def sentencePassages(source: str, passages: list[Passage]) -> list[Passage]:
    """Leave out the passages that NAR029 doesn't read: a passage on a field or a constant, a list item, the text of a
    javadoc tag, and an entry of a docstring section such as `Returns:`.

    A noun phrase is allowed in each of those passages, because each passage is about one value.

    Returns:
        The passages of full sentences, in the order given.
    """
    lines = source.splitlines()
    kept: list[Passage] = []
    for passage in passages:
        first = lines[passage.lines[0] - 1] if passage.lines[0] <= len(lines) else ''
        below = next(
            (line for line in lines[passage.lines[-1] :] if line.strip() and not COMMENT_LINE.match(line)),
            '',
        )
        above = itertools.takewhile(lambda line: line.strip(), reversed(lines[: passage.lines[0] - 1]))
        in_section = any(DOC_SECTION.match(line) for line in above)
        # a docstring is below its declaration, so only a comment can be on a field
        on_field = bool(COMMENT_LINE.match(first) and FIELD_DECLARATION.match(below))
        # the reader of a language may not mark a numbered item of a docstring, such as `4. verify.py writes …`
        numbered = bool(prose.LIST_MARKER.match(COMMENT_MARK.sub('', first).strip()))
        if passage.list_item or numbered or DOC_TAG.match(first) or in_section or on_field:
            continue
        # the reader joins a docstring paragraph and the paragraph's `Args:` or `Returns:` section into one passage.
        # Each entry of the section is about one value
        header = next(
            (index for index, number in enumerate(passage.lines) if DOC_SECTION.match(lines[number - 1])),
            None,
        )
        if header is None:
            kept.append(passage)
        elif header > 0:
            kept.append(Passage(passage.lines[:header], passage.texts[:header], passage.list_item, passage.heading))
    return kept


def silencedLines(source: str, code: str) -> set[int]:
    silenced: set[int] = set()
    for number, line in enumerate(source.splitlines(), start=1):
        if (pragma := codeprose.NOQA.search(line)) and (pragma['codes'] is None or code in pragma['codes']):
            silenced.add(number)
    return silenced


def pronounHit(pronoun: Token) -> str:
    """Name a NAR022 hit by the pronoun and a word beside the pronoun, so Passage.lineOf() finds the line of the hit.

    Returns:
        `it ticks` when the next word is a word of the text, else `and it`, else the pronoun alone.
    """
    doc = pronoun.doc
    after = doc[pronoun.i + 1] if pronoun.i + 1 < len(doc) else None
    before = doc[pronoun.i - 1] if pronoun.i > 0 else None
    if after is not None and after.is_alpha and after.text != MASK_WORD:
        return f'{pronoun.text} {after.text}'
    if before is not None and before.is_alpha and before.text != MASK_WORD:
        return f'{before.text} {pronoun.text}'
    return pronoun.text


def quotedWord(token: Token) -> bool:
    """Tell a word in double quotes, such as `"it"`, which is a mention of the word and not a use."""
    doc = token.doc
    if token.i == 0 or token.i + 1 >= len(doc):
        return False
    return doc[token.i - 1].text in QUOTE_MARKS and doc[token.i + 1].text in QUOTE_MARKS


def standaloneThat(token: Token) -> bool:
    # `that` is a pronoun when the parse doesn't attach `that` to a noun. `return that` is an example
    return token.lower_ == 'that' and token.tag_ == 'DT' and token.dep_ != 'det'


def americanSpelling(word: str, verbs: frozenset[str]) -> str:
    """Give the American spelling of a British verb. VerbNet lists `honor`, and WordNet lists both.

    Returns:
        The American spelling when it is a verb, otherwise the word.
    """
    for british, american in SPELLINGS:
        if british in word and (spelled := word.replace(british, american)) in verbs:
            return spelled
    return word


### vocabulary #########################################################################################


def bareNames(text: str) -> MaskedText:
    """Mask each span in backticks, and write each name in a javadoc tag bare: `{@link PlanReader#read(Path)}` as
    `read`.

    The label of a link is read as prose in place of the name: `{@linkplain PlanReader the reader}` as `the reader`.

    Returns:
        The masked text, and the span of each bare name in the masked text. A label isn't a bare name.
    """
    pieces: list[str] = []
    names: list[range] = []
    length = 0
    last = 0
    for span in QUOTED.finditer(text):
        pieces.append(text[last : span.start()])
        length += span.start() - last
        found = JAVADOC_NAME.fullmatch(span.group(0))
        reference, _space, label = found.group(1).strip().partition(' ') if found else ('', '', '')
        word = label.strip() or re.split(r'[.#]', reference.split('(')[0])[-1] or MASK_WORD
        if found and not label.strip() and word != MASK_WORD:
            names.append(range(length, length + len(word)))
        pieces.append(word)
        length += len(word)
        last = span.end()
    pieces.append(text[last:])
    return MaskedText(''.join(pieces), names)


@dataclass(frozen=True)
class MaskedText:
    """`MaskedText` is the text of a passage with each span in backticks masked, and the span of each bare name."""

    text: str
    names: list[range]


@dataclass(frozen=True)
class Finding:
    checked_file: Path
    line: int
    code: str
    hit: str


@dataclass(frozen=True)
class PronounLine:
    """A `PronounLine` is one entry of the pronoun list of the review."""

    line: int
    pronouns: str
    sentence: str
    previous: str


@dataclass(frozen=True)
class SentenceReader:
    """The parser and the word lists, loaded once per run."""

    nlp: Language
    animate_nouns: frozenset[str]
    mind_verbs: frozenset[str]
    agent_verbs: frozenset[str]
    stative_verbs: frozenset[str]
    verbs: frozenset[str]

    @classmethod
    def load(cls, words_path: Path) -> SentenceReader:
        words = json.loads(words_path.read_text(encoding='utf-8'))
        mind = (frozenset(words['mind_verbs']) | MIND_EXTRA) - LITERAL
        agent = frozenset(words['agent_verbs']) - LITERAL
        animate = (frozenset(words['animate_nouns']) | ROLES) - PROGRAMS
        stative = frozenset(words['stative_verbs'])
        return cls(spacy.load(MODEL), animate, mind, agent, stative, frozenset(words['verbs']))

    def agentVerbs(self, text: str) -> list[str]:
        """Find each subject that cannot act, paired with a verb for a mental act or an agent's act.

        Returns:
            One `subject verb` string per hit, in sentence order.
        """
        doc = self.nlp(QUOTED.sub('value', text))
        hits = {
            **self._parsedSubjects(doc),
            **self._sharedSubjects(doc),
            **self._participleSubjects(doc),
            **self._coordinatedSubjects(doc),
            **self._agreeingSubjects(doc),
            **self._modalSubjects(doc),
        }
        return [hits[index] for index in sorted(hits) if not self._pagePartShows(doc, index, hits[index])]

    def _pagePartShows(self, doc: Doc, index: int, hit: str) -> bool:
        """Tell whether a hit is a page part, such as a table, with the verb `show`: `the table shows`.

        Returns:
            True when the verb is `show` and the subject is on PAGE_PARTS.
        """
        words = hit.split()
        verb = next((t for t in doc[index:] if t.text == words[-1]), None)
        subject = next((t for t in reversed(doc[: index + 1]) if t.text == words[0]), None)
        if verb is None or subject is None:
            return False
        return self._lemma(verb) == 'show' and subject.lemma_.lower() in PAGE_PARTS

    def reviewPairs(self, text: str) -> list[str]:
        """Find each subject that cannot act with a verb that is not stative and not an operation of code.

        A verb on LITERAL is an operation of code only with a direct object and code as the subject:
        `PlanLoader reads the plan file`. `A saved index reads as the first mode` and `the mode that runs recipeMap` are
        listed. A name in a javadoc tag is read bare, and isn't code for this test:
        `{@link #lang} and {@link #translate} take the last part of a key` is listed as `lang take`. A pair that
        agentVerbs() flags is left out, because it is already a finding.

        Returns:
            One `subject verb` string per pair, in sentence order.
        """
        masked = bareNames(text)
        doc = self.nlp(masked.text)
        flagged = set(self.agentVerbs(text))
        pairs: list[str] = []
        for token in doc:
            verb = token.head
            # `A saved index reads as the first mode` is tagged as a noun phrase with the root noun `reads`. A root noun
            # with a subject is a verb
            misread_noun = verb.dep_ == 'ROOT' and verb.tag_ == 'NNS' and self._stem(verb) in self.verbs
            if token.dep_ != 'nsubj' or (verb.pos_ != 'VERB' and not misread_noun):
                continue
            lemma = self._stem(verb) if misread_noun else self._lemma(verb)
            skipped = lemma in RELATION_VERBS or lemma in RECEIVING_VERBS or lemma in self.stative_verbs
            # a bare name is a name in the code. The parse of the name is sound, and the name isn't a person, even when
            # spaCy reads `lang` as a surname
            in_name = any(token.idx in name for name in masked.names)
            if skipped or (not in_name and self._misreadSubject(token, verb)):
                continue
            operation = lemma in LITERAL and self._codeSubject(token) and any(c.dep_ == 'dobj' for c in verb.children)
            if operation and not in_name:
                continue
            page_part = lemma == 'show' and token.lemma_.lower() in PAGE_PARTS
            can_act = not in_name and self._canAct(token)
            if not page_part and not can_act and (pair := f'{token.text} {verb.text}') not in flagged:
                pairs.append(pair)
        for subject, verb in self._compoundMisreadings(doc):
            if self._stem(verb) == 'show' and subject.lemma_.lower() in PAGE_PARTS:
                continue
            if (pair := f'{subject.text} {verb.text}') not in flagged and not self._canAct(subject):
                pairs.append(pair)
        return pairs

    def _compoundMisreadings(self, doc: Doc) -> list[tuple[Token, Token]]:
        """Find a noun and an `-s` word that the parse reads as one compound noun: `the path breaks`.

        In `a config value steers, but nothing else does`, the parse makes `steers` a noun with the modifier `value`.
        After a determiner, the `-s` word is a verb when nothing after the `-s` word could take the `-s` word as
        modifier.

        Returns:
            Each subject and verb, for a verb that is neither literal nor stative.
        """
        pairs: list[tuple[Token, Token]] = []
        for word in doc:
            if not word.lower_.endswith('s') or word.tag_ not in ('NNS', 'VBZ') or word.i == 0:
                continue
            stem = self._stem(word)
            if stem not in self.verbs or stem in LITERAL | RECEIVING_VERBS or stem in self.stative_verbs:
                continue
            noun = doc[word.i - 1]
            determined = any(t.dep_ in ('det', 'poss') for t in doc[word.left_edge.i : noun.i])
            ends_phrase = word.dep_ in ('ROOT', 'conj', 'advcl', 'ccomp') or word.i == len(doc) - 1
            # `the moves of its main line`: a word before `of` is a noun
            before_of = word.i + 1 < len(doc) and doc[word.i + 1].lower_ == 'of'
            compound = noun.dep_ in ('compound', 'amod') and noun.pos_ in ('NOUN', 'PROPN') and noun.head == word
            if compound and determined and ends_phrase and not before_of:
                pairs.append((noun, word))
        return pairs

    def fragments(self, text: str) -> list[str]:
        """Find each clause before `, so` that doesn't have a subject and is not a noun phrase or a command.

        `Named, so…` and `In float, so…` count. `constant-time comparison, so…` is a label, and `Sort by key, so…` is an
        imperative, so neither counts. A subordinate clause is flagged even with a subject, because the sentence then
        has no main clause before `, so`: `Whether some terms differ, so…`.

        Returns:
            The words before `, so` of each such clause, in sentence order.
        """
        heads: list[str] = []
        for clause in re.split(r'(?<=[.!?;])\s+', QUOTED.sub('value', text)):
            joint = SO_JOIN.search(clause)
            head = clause[: joint.start()].strip() if joint else ''
            if not head or len(head.split()) > FRAGMENT_MAX_WORDS:
                continue
            doc = self.nlp(head)
            root = next(token for token in doc if token.dep_ == 'ROOT')
            has_subject = any(token.dep_ in ('nsubj', 'nsubjpass', 'expl', 'csubj') for token in doc)
            has_finite_verb = any(token.tag_ in FINITE_TAGS for token in doc)
            label = root.pos_ in ('NOUN', 'PROPN', 'PRON', 'NUM')
            command = doc[0].tag_ == 'VB' or root.tag_ in ('VB', 'VBG')
            interjection = doc[0].pos_ == 'INTJ'
            subordinate = any(c.dep_ == 'mark' and c.lower_ in SUBORDINATORS for c in root.children)
            if subordinate or not (has_subject or has_finite_verb or label or command or interjection):
                heads.append(head)
        return heads

    def verbless(self, text: str) -> list[str]:
        """Find each sentence without a verb, other than a label before a colon, a parenthesis, and a divider.

        A sentence has a verb when a word of the sentence is a finite verb, when the sentence opens with a verb, such as
        `Returns the cached copy.`, or when spaCy reads the verb as a plural noun: `a plan marks the node`.

        Returns:
            The first four words of each such sentence, in sentence order.
        """
        hits: list[str] = []
        for sentence in self.nlp(QUOTED.sub(MASK_WORD, text)).sents:
            words = [token for token in sentence if token.is_alpha]
            content = [token for token in words if token.lower_ != MASK_WORD and not token.is_stop]
            stripped = sentence.text.strip()
            structure = stripped.endswith(':') or (stripped.startswith('(') and stripped.rstrip('.').endswith(')'))
            # a list line, or a label of up to six words before a colon, such as `NAR018: a possessive followed by own`.
            # NAR029 skips such a line, because the label rule covers a label before a colon
            entry = bool(re.match(r'[-*]\s|(?:[\w`.\-]+\s){0,5}[\w`.\-]+:\s', stripped))
            if len(words) < 2 or not content or structure or entry or MARKER.match(stripped):
                continue
            finite = any(token.tag_ in FINITE_TAGS for token in sentence)
            # the tag of a verb with a subject can be the tag of a participle, such as `come` in
            # `the lines of a finding come from …`
            with_subject = any(
                token.pos_ == 'VERB' and any(child.dep_ in ('nsubj', 'nsubjpass') for child in token.children)
                for token in sentence
            )
            command = any(token.dep_ == 'ROOT' and token.tag_ == 'VB' for token in sentence)
            opener = words[0].text[:1].isupper() and (words[0].tag_ in ('VB', 'VBZ', 'VBP') or self._isVerb(words[0]))
            # a one-line comment starts in lowercase, so in the spaCy parse, a command such as `retry on a timeout` or
            # `sort by date` can have the tag of an adjective or an adverb. A noun before `of`, such as
            # `cache of the rows`, isn't a command
            following = words[0].nbor(1) if words[0].i + 1 < sentence.end else None
            opener = opener or (
                words[0].i == sentence.start
                and words[0].is_lower
                and words[0].tag_ not in ('NN', 'NNS')
                and self._isVerb(words[0])
                and following is not None
                and (following.pos_ == 'DET' or (following.pos_ == 'ADP' and following.lower_ != 'of'))
            )
            # `a span in backticks counts as a noun`, `value and value converge`,
            # `files before 2025/04/03 lack the column`: a verb that the parse tags as a noun, after a noun or a number
            # and before a word that can't follow a noun in a noun phrase. After a number, only an article counts,
            # because `One step of a chain` is a noun phrase
            plural_verb = any(
                (
                    token.tag_ == 'NNS'
                    or (token.tag_ == 'NN' and token.i > sentence.start and token.nbor(-1).text == MASK_WORD)
                    or (
                        token.tag_ == 'NN'
                        and token.i > sentence.start
                        and token.nbor(-1).pos_ == 'NUM'
                        and token.i + 1 < sentence.end
                        and token.nbor(1).pos_ == 'DET'
                    )
                )
                and self._isVerb(token)
                and token.i > sentence.start
                and token.nbor(-1).pos_ in ('NOUN', 'PROPN', 'NUM', 'ADJ')
                and (token.i + 1 >= sentence.end or token.nbor(1).pos_ in ('ADP', 'DET', 'ADV', 'PART', 'PUNCT', 'NUM'))
                for token in sentence
            )
            # `value and value count`: the parse makes the verb the root noun of a coordinated noun phrase
            coordinated = any(
                token.dep_ == 'ROOT'
                and token.tag_ in ('NN', 'NNS')
                and self._isVerb(token)
                and any(any(grandchild.dep_ == 'cc' for grandchild in child.children) for child in token.lefts)
                for token in sentence
            )
            plural_verb = plural_verb or coordinated
            misread = any(verb.sent == sentence for _subject, verb in self._compoundMisreadings(sentence.as_doc()))
            if not (finite or with_subject or command or opener or plural_verb or misread):
                hits.append(' '.join(sentence.text.split()[:4]))
        return hits

    def connectives(self, text: str, *, page: bool) -> list[str]:
        """Find each clause that `as` or `, where` joins to a sentence.

        Three forms of `as` are flagged: `as in` (`a float, as in the machines' code`), a sentence that opens with `As`
        and doesn't have a verb (`As the EBF.`), and `as` before a verb whose object is `it` or `them`
        (`as the recipe works it out`). `the same as` and `such as` compare, and in `as you write it` a person acts, so
        neither is flagged. In a page, `, where` often opens a definition and `As` opens a heading such as
        `As a plugin`, so only a comment is checked for those two.

        Returns:
            One hit per connective, in sentence order.
        """
        masked = QUOTED.sub('value', text)
        hits = ['as in' for _ in AS_IN.finditer(masked)]
        if not page:
            hits.extend(', where' for _ in WHERE_JOIN.finditer(masked))
        for sentence in self.nlp(masked).sents:
            words = [token for token in sentence if not token.is_space]
            if not words:
                continue
            if not page and words[0].text == 'As' and not any(token.tag_ in FINITE_TAGS for token in words):
                hits.append(' '.join(token.text for token in words[:3] if not token.is_punct))
            for word in words:
                if word.lower_ != 'as' or word.tag_ != 'IN' or word.i + 1 >= len(word.doc):
                    continue
                if (word.i > 0 and word.doc[word.i - 1].lower_ in COMPARING_AS) or word.nbor(1).lower_ == 'in':
                    continue
                if (verb := self._verbWithPronounObject(word, sentence.end)) is not None:
                    pronoun = next(c.text for c in verb.children if c.dep_ == 'dobj')
                    hits.append(f'as {verb.text} {pronoun}')
        return hits

    def _verbWithPronounObject(self, word: Token, sentence_end: int) -> Token | None:
        """Find the finite verb after `as` whose object is `it` or `them`, with no punctuation between.

        spaCy can attach `as` to the noun before `as` (`the tier as the terms count it`), so the verb is searched for by
        position in the sentence. A verb whose subject can act is left out: `as you write it`.

        Returns:
            The verb, or None.
        """
        for token in word.doc[word.i + 1 : sentence_end]:
            # a hyphen joins a compound such as `per-tier`, and doesn't end a clause. An `and` between two verbs ends
            # the `as` phrase: `keeps the output as javac.log and reads it`
            if (token.is_punct and token.tag_ != 'HYPH') or (token.dep_ == 'cc' and token.head.pos_ in ('VERB', 'AUX')):
                return None
            if token.pos_ != 'VERB' or token.tag_ not in FINITE_TAGS:
                continue
            objects = [c for c in token.children if c.dep_ == 'dobj']
            subjects = [c for c in token.children if c.dep_ == 'nsubj']
            if objects and objects[0].lower_ in PRONOUN_OBJECTS and not any(self._canAct(s) for s in subjects):
                return token
        return None

    def ambiguousPronouns(self, text: str) -> list[str]:
        """Find each `it` or `its` after two or more singular nouns in the same sentence.

        spaCy doesn't resolve coreference, so the noun that the pronoun stands for is unknown here. Two candidates are
        enough for a reader to mix them up. A noun that modifies the next noun, such as `push` in `push flag`, isn't a
        candidate. An empty subject, such as `It` in `It is raining`, is left out when spaCy tags the word so.

        Returns:
            The pronoun with the next word, or with the word before when the next word is code, per hit.
        """
        hits: list[str] = []
        for sentence in re.split(r'(?<=[.!?])\s+', text.strip()):
            words = self.nlp(QUOTED.sub(MASK_WORD, sentence))
            for token in words:
                if token.lower_ not in CHECKED_PRONOUNS or token.dep_ == 'expl' or quotedWord(token):
                    continue
                candidates = [
                    noun
                    for noun in words[: token.i]
                    if noun.tag_ in SINGULAR_NOUN_TAGS
                    and noun.dep_ != 'compound'
                    and noun.lemma_.lower() not in self.animate_nouns
                ]
                if len(candidates) >= 2:
                    hits.append(pronounHit(token))
        return hits

    def negations(self, text: str) -> list[str]:
        """Find each `no`, `nothing`, `none`, or `nobody` on a subject or an object, or after `is`.

        A noun or a pronoun joined by `and` or `or` takes the role of the first noun of the join. A negation in a phrase
        after a preposition, such as `with no offset`, has another role and is left out. `None` is read as the Python
        value, except before `of`.

        Returns:
            The negation with the noun, or the verb with the negating pronoun, per hit.
        """
        doc = self.nlp(QUOTED.sub(MASK_WORD, text))
        hits: list[str] = []
        for token in doc:
            if token.text == 'None' and (token.i + 1 >= len(doc) or doc[token.i + 1].lower_ != 'of'):
                continue
            negated = token.head if token.lower_ == 'no' and token.dep_ == 'det' else token
            if negated is token and token.lower_ not in NEGATING_PRONOUNS:
                continue
            role = negated
            while role.dep_ == 'conj' and role.head is not role:
                role = role.head
            if role.dep_ not in NEGATED_DEPS:
                continue
            hits.append(f'{token.text} {negated.text}' if negated is not token else f'{role.head.text} {token.text}')
        return hits

    def freeModifiers(self, text: str) -> list[list[str]]:
        """Find each phrase without a verb after a comma, that opens with a preposition, a past participle or a number.

        The phrase is the text from a comma to the next comma or to the end of the sentence. A phrase that opens with a
        word on LIST_WORDS, a phrase of one word, the rest of a list of numbers, such as `32 and 40 blocks` after `24`,
        and the rest of a list of prepositions, such as `out of or across the column` after `into`, are left out.

        Returns:
            The phrase with the comma, and the sentence, per hit. Each hit is a list, because JSON doesn't have a tuple
            type.
        """
        hits: list[list[str]] = []
        for sentence in self.nlp(QUOTED.sub(MASK_WORD, text)).sents:
            segments: list[list[Token]] = [[]]
            for token in sentence:
                if token.text == ',':
                    segments.append([])
                else:
                    segments[-1].append(token)
            for before, segment in itertools.pairwise(segments):
                words = [token for token in segment if not token.is_punct]
                if len(words) < 2 or words[0].lower_ in LIST_WORDS:
                    continue
                if any(token.pos_ in ('VERB', 'AUX') and token.tag_ != 'VBN' for token in words):
                    continue
                # the rest of a list of numbers: `at drops of 24, 32 and 40 blocks`
                if words[0].pos_ == 'NUM' and before and before[-1].pos_ == 'NUM':
                    continue
                # the rest of a list of prepositions with one object: `moves into, out of or across the column`
                if before and before[-1].pos_ == 'ADP':
                    continue
                if words[0].pos_ == 'ADP' or words[0].tag_ == 'VBN' or words[0].pos_ == 'NUM':
                    hits.append([', ' + ' '.join(token.text for token in words), sentence.text.strip()])
        return hits

    def pronounSentences(self, text: str) -> list[tuple[str, str, str]]:
        """List each sentence with `it`, `its`, or `that` as a pronoun, each with the sentence before.

        spaCy doesn't resolve coreference, so the list is for a review by a reader. `that` is listed only as a
        standalone pronoun: `return that` is listed, and `that file` and `the file that` aren't.

        Returns:
            The pronouns, the sentence, and the previous sentence (empty for the first), in order.
        """
        # the text is split before masking, so the code spans in the list are as written
        sentences = [sentence for sentence in re.split(r'(?<=[.!?])\s+', text.strip()) if sentence]
        found: list[tuple[str, str, str]] = []
        for index, sentence in enumerate(sentences):
            words = self.nlp(QUOTED.sub('value', sentence))
            pronouns = [token.lower_ for token in words if token.lower_ in ('it', 'its') or standaloneThat(token)]
            if pronouns:
                found.append((', '.join(dict.fromkeys(pronouns)), sentence, sentences[index - 1] if index else ''))
        return found

    def _parsedSubjects(self, doc: Doc) -> dict[int, str]:
        hits: dict[int, str] = {}
        for token in doc:
            if token.dep_ != 'nsubj' or token.head.pos_ not in ('VERB', 'AUX'):
                continue
            verb = token.head
            if self._misreadSubject(token, verb):
                continue
            if not self._canAct(token) and self._needsMind(verb):
                hits[verb.i] = f'{token.text} {verb.text}'
        return hits

    def _sharedSubjects(self, doc: Doc) -> dict[int, str]:
        """Read a verb that doesn't have a subject and is joined to another verb as taking the subject of the other
        verb.

        In `the scan can stop early and list no files`, `list` has the subject `scan`. When the subject is a clause such
        as `parsing the file`, the subject is an event, which cannot act.

        Returns:
            Verb index to `subject verb`.
        """
        hits: dict[int, str] = {}
        for verb in doc:
            # a participle is passive or shares an auxiliary, and `value` stands in for quoted code
            if verb.dep_ != 'conj' or verb.pos_ != 'VERB' or verb.tag_ == 'VBN' or verb.lower_ == 'value':
                continue
            if any(c.dep_ in ('nsubj', 'nsubjpass', 'csubj', 'expl') for c in verb.children):
                continue
            head = verb.head
            # `and` or `or` joins two verbs of the same form: `can stop and list`, `kept and showed`. A parse that joins
            # `scanned` to `report`, or clauses with no conjunction, is a misreading
            joined = verb.tag_ == head.tag_ and any(
                t.dep_ == 'cc' and t.head in (head, verb) for t in doc[head.i + 1 : verb.i]
            )
            while head.dep_ == 'conj' and head.head.i != head.i:
                head = head.head
            subject = next((c for c in head.children if c.dep_ in ('nsubj', 'nsubjpass', 'csubj')), None)
            # an imperative doesn't have a subject. Its parse sometimes takes the object for one
            imperative = head.tag_ == 'VB' and not any(c.dep_ in ('aux', 'auxpass') for c in head.children)
            if not joined or imperative or subject is None or not self._needsMind(verb):
                continue
            if subject.dep_ == 'csubj' and subject.tag_ != 'VBG':
                continue
            if subject.dep_ != 'csubj' and (self._misreadSubject(subject, head) or self._canAct(subject)):
                continue
            hits[verb.i] = f'{subject.text} {verb.text}'
        return hits

    def _participleSubjects(self, doc: Doc) -> dict[int, str]:
        """Read the noun before an `-ing` modifier as the modifier's subject: `a policy deciding which files stay`.

        A modifier with no object, such as `missing` in `the sections missing from this file`, is an adjective and is
        left out.

        Returns:
            Verb index to `subject verb`.
        """
        hits: dict[int, str] = {}
        for verb in doc:
            if verb.dep_ != 'acl' or verb.tag_ != 'VBG' or self._canAct(verb.head) or not self._needsMind(verb):
                continue
            if not any(c.dep_ in AGENT_OBJECTS for c in verb.children):
                continue
            # in `the escape hatch: marking the parameters`, the colon ends the noun phrase
            if not any(t.is_punct for t in doc[verb.head.i + 1 : verb.i]):
                hits[verb.i] = f'{verb.head.text} {verb.text}'
        return hits

    def _isVerb(self, word: Token) -> bool:
        return any(form in self.verbs or form in LITERAL for form in (word.lemma_.lower(), self._stem(word)))

    def _lemma(self, verb: Token) -> str:
        return americanSpelling(verb.lemma_.lower(), self.verbs)

    def _stem(self, word: Token) -> str:
        # `names` → `name`, `recognises` → `recognize`
        return americanSpelling(word.lower_[:-1], self.verbs)

    def _needsMind(self, verb: Token) -> bool:
        lemma = self._lemma(verb)
        if lemma in CONTAINER_VERBS:
            # in `the periods its rule keeps`, the object stands before the relative clause
            return verb.dep_ in ('relcl', 'ccomp') or any(c.dep_ in ('dobj', 'attr') for c in verb.children)
        if lemma in self.mind_verbs:
            return True
        # in VerbNet, the animate subject belongs to the sense with an object: `a rule applies` is not `apply a rule`
        return lemma in self.agent_verbs and any(c.dep_ in AGENT_OBJECTS for c in verb.children)

    def _misreadSubject(self, subject: Token, verb: Token) -> bool:
        """Recognise a parse whose subject and verb are not a subject and a verb.

        Terse comments yield imperatives read as subjects, noun compounds read as clauses, and list items read as
        subjects of the verb after the list.

        Returns:
            True when the pair is a misreading and must not be flagged.
        """
        children = list(verb.children)
        clause_start = subject.i == 0 or subject.nbor(-1).pos_ in ('PUNCT', 'CCONJ')
        imperative_opener = clause_start and subject.lower_ in self.verbs and not list(subject.children)
        bare_verb_word = subject.lower_ in self.verbs and subject.tag_ == 'NN' and not list(subject.children)
        # `the code see`: a base-form verb doesn't follow a singular subject, so the pair isn't a subject and a verb
        disagrees = (
            subject.tag_ in ('NN', 'NNP') and verb.tag_ in ('VB', 'VBP') and not any(c.dep_ == 'aux' for c in children)
        )
        bare_participle = verb.tag_ == 'VBN' and not any(c.dep_ in ('aux', 'auxpass') for c in children)
        # `at least one line flagged`: a past form with no object at the end of a phrase
        phrase_end = verb.i == len(verb.doc) - 1 or verb.nbor(1).is_punct
        final_participle = verb.tag_ == 'VBD' and phrase_end and not any(c.dep_ == 'dobj' for c in children)
        listed = any(c.dep_ == 'cc' for c in subject.children)
        # `the prices file`: a plural noun, then a word with no object, is a compound
        compound = (
            subject.tag_ == 'NNS'
            and verb.i == subject.i + 1
            and not any(c.dep_ in ('dobj', 'attr', 'ccomp', 'xcomp') for c in children)
        )
        # `the word lists for`: after `the`, a noun, then an `-s` word and a preposition, is a compound
        the_compound = (
            subject.tag_ == 'NN'
            and verb.tag_ == 'VBZ'
            and verb.i == subject.i + 1
            and not phrase_end
            and verb.nbor(1).pos_ == 'ADP'
            and any(c.lower_ == 'the' for c in subject.children)
        )
        other_subject = any(c.dep_ == 'nsubj' and c.i != subject.i and self._canAct(c) for c in children)
        # `withdrawn codes: kept so ...`: punctuation between the two ends the clause
        separated = any(t.is_punct for t in verb.doc[min(subject.i, verb.i) + 1 : max(subject.i, verb.i)])
        modal = verb.lower_ in MODALS
        return (
            imperative_opener
            or bare_verb_word
            or disagrees
            or bare_participle
            or final_participle
            or listed
            or separated
            or compound
            or the_compound
            or other_subject
            or modal
        )

    def _coordinatedSubjects(self, doc: Doc) -> dict[int, str]:
        hits: dict[int, str] = {}
        for token in doc:
            if token.dep_ != 'conj' or not token.lower_.endswith('s') or self._stem(token) not in self.mind_verbs:
                continue
            # a verb takes an object: `names` in `names an unknown timezone` is a verb, and `fractions` in
            # `fractions of a cent` isn't
            if token.i + 1 >= len(doc) or doc[token.i + 1].pos_ not in ('DET', 'ADJ', 'NOUN', 'PROPN', 'NUM'):
                continue
            clause = token.head
            while clause.dep_ in ('conj', 'attr', 'acomp') and clause.head.i != clause.i:
                clause = clause.head
            subjects = [c for c in clause.children if c.dep_ == 'nsubj']
            if subjects and not self._canAct(subjects[0]):
                hits[token.i] = f'{subjects[0].text} {token.text}'
        return hits

    def _agreeingSubjects(self, doc: Doc) -> dict[int, str]:
        """Read a noun and a following `-s` word as subject and verb where grammar allows only that.

        After a singular determiner, `a plan marks` cannot be a plural noun phrase. After an identifier or `the` that
        opens a relative clause, `the month raw_month names`, and `every file the audit needs` cannot either.

        Returns:
            Verb index to `subject verb`.
        """
        hits: dict[int, str] = {}
        for token in doc[1:]:
            left = doc[token.i - 1]
            if not token.lower_.endswith('s') or left.lower_.endswith('s') or left.pos_ == 'DET':
                continue
            # `the Move it names`: after `it`, an `-s` word is a verb
            if left.lower_ == 'it' and self._stem(token) in self.mind_verbs:
                hits[token.i] = f'{left.text} {token.text}'
                continue
            if left.pos_ not in ('NOUN', 'PROPN', 'ADJ', 'NUM', 'X') or self._canAct(left):
                continue
            phrase = doc[max(0, token.i - AGREEMENT_WINDOW) : token.i]
            # a determiner before a preposition belongs to another noun phrase
            boundary = max((t.i for t in phrase if t.pos_ in ('ADP', 'PUNCT')), default=phrase.start - 1)
            determiners = [
                t.lower_ for t in phrase if t.i > boundary and (t.pos_ == 'DET' or t.lower_ in SINGULAR_DETERMINERS)
            ]
            singular = bool(determiners) and determiners[-1] in SINGULAR_DETERMINERS
            # `every file the audit needs`: a noun, then `the` and a noun, opens a relative clause
            the_index = next((t.i for t in reversed(phrase) if t.lower_ == 'the' and t.i > boundary), None)
            relative = the_index is not None and the_index > 0 and doc[the_index - 1].pos_ in ('NOUN', 'PROPN')
            singular = singular or (relative and left.tag_ in ('NN', 'NNP'))
            reduced_relative = IDENTIFIER.search(left.text) and left.i > 0 and doc[left.i - 1].pos_ in ('NOUN', 'DET')
            if (singular or reduced_relative) and self._stem(token) in self.mind_verbs:
                hits[token.i] = f'{left.text} {token.text}'
        return hits

    def _modalSubjects(self, doc: Doc) -> dict[int, str]:
        hits: dict[int, str] = {}
        for token in doc[1 : len(doc) - 1]:
            left, verb = doc[token.i - 1], doc[token.i + 1]
            if token.lower_ not in MODALS or left.pos_ not in ('NOUN', 'PROPN') or self._canAct(left):
                continue
            if self._needsMind(verb):
                hits[token.i] = f'{left.text} {token.text} {verb.text}'
        return hits

    def _codeSubject(self, subject: Token) -> bool:
        """Tell whether a subject is code: a quoted span, an identifier, a program, or a noun on CODE_NOUNS."""
        if subject.lower_ in ('that', 'which') and subject.head.dep_ == 'relcl':
            subject = subject.head.head
        noun = subject.lemma_.lower()
        return subject.text == 'value' or bool(IDENTIFIER.search(subject.text)) or noun in CODE_NOUNS | PROGRAMS

    def _canAct(self, subject: Token) -> bool:
        if subject.lower_ in ('that', 'which') and subject.head.dep_ == 'relcl':
            subject = subject.head.head
        if subject.ent_type_ == 'PERSON':
            return True
        if IDENTIFIER.search(subject.text):
            return False
        return subject.lower_ in self.animate_nouns or subject.lemma_.lower() in self.animate_nouns


# a result of SentenceReader, kept by CachedReader
Result = TypeVar('Result')


class CachedReader:
    """`CachedReader` runs the checks of `SentenceReader`, and saves the results of each passage text for the next run.

    spaCy is loaded at the first text that is not in the cache.
    """

    def __init__(self, cache_path: Path | None, key: str, entries: dict[str, dict[str, object]]) -> None:
        self.cache_path = cache_path
        self.key = key
        self.entries = entries
        self.reader: SentenceReader | None = None
        self.changed = False

    @classmethod
    def open(cls, cache_path: Path | None) -> CachedReader:
        """Read the cache, or start an empty one when the cache is absent, unreadable, or of another version."""
        versions = [
            hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            hashlib.sha256(WORDS_PATH.read_bytes()).hexdigest(),
            importlib.metadata.version('spacy'),
            importlib.metadata.version(MODEL),
        ]
        key = ' '.join(versions)
        entries: dict[str, dict[str, object]] = {}
        if cache_path is not None and cache_path.is_file():
            try:
                stored = json.loads(cache_path.read_text(encoding='utf-8'))
            except (OSError, json.JSONDecodeError):
                stored = {}
            if isinstance(stored, dict) and stored.get('key') == key and isinstance(stored.get('entries'), dict):
                entries = stored['entries']
        return cls(cache_path, key, entries)

    def agentVerbs(self, text: str) -> list[str]:
        return self._cached(text, 'verbs', lambda reader: reader.agentVerbs(text))

    def fragments(self, text: str) -> list[str]:
        return self._cached(text, 'heads', lambda reader: reader.fragments(text))

    def verbless(self, text: str) -> list[str]:
        return self._cached(text, 'verbless', lambda reader: reader.verbless(text))

    def connectives(self, text: str, *, page: bool) -> list[str]:
        name = 'page_connectives' if page else 'connectives'
        return self._cached(text, name, lambda reader: reader.connectives(text, page=page))

    def ambiguousPronouns(self, text: str) -> list[str]:
        return self._cached(text, 'pronouns', lambda reader: reader.ambiguousPronouns(text))

    def reviewPairs(self, text: str) -> list[str]:
        return self._cached(text, 'pairs', lambda reader: reader.reviewPairs(text))

    def negations(self, text: str) -> list[str]:
        return self._cached(text, 'negations', lambda reader: reader.negations(text))

    def freeModifiers(self, text: str) -> list[tuple[str, str]]:
        # JSON doesn't have a tuple type, so each entry is stored in the cache as a list
        stored = self._cached(text, 'free_modifiers', lambda reader: reader.freeModifiers(text))
        return [(phrase, sentence) for phrase, sentence in stored]

    def pronounSentences(self, text: str) -> list[tuple[str, str, str]]:
        # JSON doesn't have a tuple type, so each entry is stored in the cache as a list
        stored = self._cached(
            text,
            'pronoun_sentences',
            lambda reader: [list(row) for row in reader.pronounSentences(text)],
        )
        return [(pronouns, sentence, previous) for pronouns, sentence, previous in stored]

    def save(self) -> None:
        """Write the cache when an entry was added.

        The cache is written to a temporary file, then renamed to cache_path.
        """
        if self.cache_path is None or not self.changed:
            return

        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.cache_path.with_suffix('.tmp')
        temporary_path.write_text(json.dumps({'key': self.key, 'entries': self.entries}), encoding='utf-8')
        temporary_path.replace(self.cache_path)

    def _cached(self, text: str, name: str, compute: Callable[[SentenceReader], Result]) -> Result:
        entry = self.entries.setdefault(hashlib.sha1(text.encode('utf-8')).hexdigest(), {})
        if name not in entry:
            if self.reader is None:
                self.reader = SentenceReader.load(WORDS_PATH)
            entry[name] = compute(self.reader)
            self.changed = True
        return cast(Result, entry[name])


if __name__ == '__main__':
    sys.exit(main())
