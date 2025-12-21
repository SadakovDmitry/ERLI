import unittest

from common import Grammar, Production
from Erli import EarleyParser


def _balanced_parentheses_grammar() -> Grammar:
    return Grammar(
        nonterminals=("S",),
        terminals=("a", "b"),
        productions=(
            Production("S", ("S", "S")),
            Production("S", ("a", "S", "b")),
            Production("S", tuple()),
        ),
        start_symbol="S",
    )


class TestEarleyParser(unittest.TestCase):
    def test_epsilon_and_concatenation(self) -> None:
        grammar = _balanced_parentheses_grammar()
        parser = EarleyParser().fit(grammar)
        self.assertTrue(parser.predict(""))
        self.assertTrue(parser.predict("ab"))
        self.assertTrue(parser.predict("aabb"))
        self.assertTrue(parser.predict("abab"))
        self.assertFalse(parser.predict("aab"))
        self.assertFalse(parser.predict("abb"))

