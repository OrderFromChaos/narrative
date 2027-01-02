"""Find the comments of a CSS file for slashcomments.py.

lexCss() follows the tokenizer rules of CSS Syntax Level 3. CSS has `/* */` comments only, so `//` is code. These
literals can contain `/*` and are skipped:

    "a /* b \\" c"           a string in double or single quotes, with backslash escapes
    .w-1\\/*                 an escape outside a string: a backslash and the next character
    url(a/*b.png)           an unquoted URL, up to the next `)` that a backslash doesn't escape

CSS doesn't have doc comments, so a `/**` or `/*!` comment is prose. A comment line that is a directive of a CSS tool,
such as `stylelint-disable` or `rtl:ignore`, a source map URL, or an SPDX tag, is a pragma and not prose.

Usage, from a script in this directory:
    import csscomments
    import slashcomments
    passages = slashcomments.passages(source, csscomments.CSS)
"""

from __future__ import annotations

import re

from slashcomments import NO_MARKUP, Language, Span, lexWith, quotedEnd


### standard library only. The prose checks import this, and they run wherever python3 does

# the text of a comment that a CSS tool reads as a directive
# matches:
# `stylelint-disable-next-line declaration-no-important`
# `prettier-ignore`
# `csslint ignore:start`
# `autoprefixer: off`
# `purgecss start ignore`
# `rtl:begin:ignore`
# `@noflip`
# `clean-css ignore:end`
# `webpackIgnore: true`
# `# sourceMappingURL=theme.css.map`
# `SPDX-License-Identifier: MIT`
# rejects:
# `stylelint rules for the grid`
# `csslint flags the hack below`
# `purgecss keeps the classes of the modal`
PRAGMA = re.compile(
    r'^(?:stylelint-(?:disable|enable)\b|prettier-ignore\b|csslint\s+[\w-]+:|autoprefixer:|purgecss\s+'
    r'(?:(?:start|end)\s+)?ignore\b|rtl:|@noflip\b|clean-css\s+ignore:|webpackIgnore:|[#@]\s*source(?:Mapping)?URL='
    r'|SPDX-[A-Za-z-]+:)',
)


def lexCss(source: str) -> list[Span]:
    return lexWith(source, skipLiteral, line_splice=False, line_comments=False)


def skipLiteral(source: str, index: int) -> int | None:
    """Return the end of the literal that starts at `index`, or None when a literal doesn't start there."""
    char = source[index]
    if char in '"\'':
        return quotedEnd(source, index)
    if char == '\\':
        return index + 2
    if char in 'uU':
        return unquotedUrlEnd(source, index)
    return None


def unquotedUrlEnd(source: str, start: int) -> int | None:
    """Return the offset after the `)` of an unquoted `url(...)` that starts at `start`.

    An unclosed URL runs to the end of the source. None means that `start` isn't the start of an unquoted URL. Either
    the letters are part of a longer name such as `myurl(`, or the argument is a quoted string.
    """
    # matches:
    # `url(`
    # `URL(  ` then a character other than a quote
    # rejects:
    # `url("`
    # `url( '`
    URL_OPENER = re.compile(r'url\([ \t\r\n\f]*(?![ \t\r\n\f"\'])', re.IGNORECASE)
    if start > 0 and re.compile(r'[\w-]').match(source[start - 1]):
        return None
    if not (opener := URL_OPENER.match(source, start)):
        return None
    index = opener.end()
    while index < len(source):
        if source[index] == '\\':
            index += 2
        elif source[index] == ')':
            return index + 1
        else:
            index += 1
    return len(source)


### vocabulary #########################################################################################


CSS = Language(
    name='CSS',
    suffixes=('.css',),
    lex=lexCss,
    doc_openers=frozenset(),
    markup=NO_MARKUP,
    pragma=PRAGMA,
)
LANGUAGES: tuple[Language, ...] = (CSS,)
