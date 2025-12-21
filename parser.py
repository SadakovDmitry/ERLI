from __future__ import annotations

from dataclasses import dataclass
from typing import List, Set, Tuple

from common import Grammar, InvalidGrammarError


@dataclass(frozen=True)
class EarleyState:
    head: str
    body: Tuple[str, ...]
    dot: int
    origin: int

    def next_symbol(self) -> str | None:
        if self.dot < len(self.body):
            return self.body[self.dot]
        return None

    def advance(self) -> "EarleyState":
        return EarleyState(
            head=self.head,
            body=self.body,
            dot=self.dot + 1,
            origin=self.origin,
        )


class EarleyParser:
    def __init__(self) -> None:
        self._grammar: Grammar | None = None
        self._augmented_start: str | None = None

    def fit(self, grammar: Grammar) -> "EarleyParser":
        self._grammar = grammar
        self._augmented_start = self._build_augmented_start(grammar)
        return self

    def predict(self, word: str) -> bool:
        if self._grammar is None or self._augmented_start is None:
            raise InvalidGrammarError("Parser must be fitted before prediction.")
        if any(symbol not in self._grammar.terminal_set for symbol in word):
            raise InvalidGrammarError("Word contains symbols outside the grammar.")

        n = len(word)
        chart: List[Set[EarleyState]] = [set() for _ in range(n + 1)]
        start_state = EarleyState(
            head=self._augmented_start,
            body=(self._grammar.start_symbol,),
            dot=0,
            origin=0,
        )
        chart[0].add(start_state)

        for i in range(n + 1):
            self._predict_and_complete(chart, i)
            if i < n:
                self._scan(chart, word, i)

        accepting_state = EarleyState(
            head=self._augmented_start,
            body=(self._grammar.start_symbol,),
            dot=1,
            origin=0,
        )
        return accepting_state in chart[n]

    def _predict_and_complete(self, chart: List[Set[EarleyState]], index: int) -> None:
        grammar = self._grammar
        assert grammar is not None
        queue = list(chart[index])
        while queue:
            state = queue.pop()
            next_symbol = state.next_symbol()
            if next_symbol is None:
                for prev_state in list(chart[state.origin]):
                    if prev_state.next_symbol() == state.head:
                        advanced = prev_state.advance()
                        if advanced not in chart[index]:
                            chart[index].add(advanced)
                            queue.append(advanced)
            elif next_symbol in grammar.nonterminal_set:
                for prod in grammar.productions_for(next_symbol):
                    predicted = EarleyState(
                        head=prod.head,
                        body=prod.body,
                        dot=0,
                        origin=index,
                    )
                    if predicted not in chart[index]:
                        chart[index].add(predicted)
                        queue.append(predicted)

    def _scan(self, chart: List[Set[EarleyState]], word: str, index: int) -> None:
        grammar = self._grammar
        assert grammar is not None
        symbol = word[index]
        next_chart = chart[index + 1]
        for state in chart[index]:
            next_symbol = state.next_symbol()
            if next_symbol and next_symbol not in grammar.nonterminal_set:
                if next_symbol == symbol:
                    next_chart.add(state.advance())

    def _build_augmented_start(self, grammar: Grammar) -> str:
        candidate = f"{grammar.start_symbol}'"
        existing = grammar.nonterminal_set
        while candidate in existing:
            candidate += "'"
        return candidate

