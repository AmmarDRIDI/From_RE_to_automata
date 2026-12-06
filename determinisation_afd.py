from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


def determiniser(afn: NFA) -> DFA:
    return DFA.from_nfa(afn, retain_names=True, minify=False)
