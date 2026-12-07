"""Suffix automaton for exact substring membership in one document."""
class State:
    __slots__ = ("length", "link", "next")
    def __init__(self) -> None:
        self.length = 0
        self.link = -1
        self.next: dict[str, int] = {}

class SuffixAutomaton:
    def __init__(self, text: str = "") -> None:
        self.states = [State()]
        self.last = 0
        for char in text:
            self.extend(char)

    def extend(self, char: str) -> None:
        current = len(self.states)
        self.states.append(State())
        self.states[current].length = self.states[self.last].length + 1
        p = self.last
        while p != -1 and char not in self.states[p].next:
            self.states[p].next[char] = current
            p = self.states[p].link
        if p == -1:
            self.states[current].link = 0
        else:
            q = self.states[p].next[char]
            if self.states[p].length + 1 == self.states[q].length:
                self.states[current].link = q
            else:
                clone = len(self.states)
                self.states.append(State())
                self.states[clone].length = self.states[p].length + 1
                self.states[clone].link = self.states[q].link
                self.states[clone].next = self.states[q].next.copy()
                while p != -1 and self.states[p].next.get(char) == q:
                    self.states[p].next[char] = clone
                    p = self.states[p].link
                self.states[q].link = clone
                self.states[current].link = clone
        self.last = current

    def contains(self, pattern: str) -> bool:
        state = 0
        for char in pattern:
            if char not in self.states[state].next:
                return False
            state = self.states[state].next[char]
        return True

    def state_count(self) -> int:
        return len(self.states)

    def transition_trace(self) -> list[dict[str, object]]:
        return [{"state": i, "length": state.length, "suffix_link": state.link, "transitions": dict(state.next)} for i, state in enumerate(self.states)]

class MultiDocumentAutomata:
    """One automaton per product description, retaining document IDs."""
    def __init__(self, documents: list[str]) -> None:
        self.automata = [SuffixAutomaton(document) for document in documents]

    def find(self, pattern: str) -> list[int]:
        return [i for i, automaton in enumerate(self.automata) if automaton.contains(pattern)]
