"""Run the check of one language. verify.py starts this script once for each folder of lang/ with a check.py.

Each language has modules with the same names, such as codeprose.py, so each language runs in a separate process. The
first argument is the folder of the language in lang/, and the other arguments are the command line of verify.py.

Usage, as verify.py runs the script:
    $ python3 runlanguage.py java src/main/java --since origin/dev

Exit codes:
    0  every check of the language passed
    1  at least one check had a finding
    2  the language could not be checked
    3  the run doesn't have a file of the language
"""

from __future__ import annotations

import importlib
import sys
import traceback

import options


def main() -> int:
    language = sys.argv.pop(1)
    try:
        args = options.readArguments()
        options.enterProject(args)
        sys.path.insert(0, str(options.ROOT / 'lang' / language / 'tools'))
        # verifycore.py imports codeprose.py of the language, so both imports are after the change of sys.path
        verifycore = importlib.import_module('verifycore')
        code: int = verifycore.runLanguage(language, importlib.import_module('check'), args)
    except Exception:
        # exit 1 is a finding, and an exception of a check isn't a finding
        traceback.print_exc()
        return options.EXIT_NO_TOOLCHAIN
    return code


if __name__ == '__main__':
    sys.exit(main())
