from __future__ import annotations

import sys

from common import GrammarIO

from .parser import EarleyParser


def main() -> None:
    payload = GrammarIO.read(sys.stdin)
    parser = EarleyParser().fit(payload.grammar)
    results = [parser.predict(word) for word in payload.words]
    sys.stdout.write(GrammarIO.format_membership(results))
    if results:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()

