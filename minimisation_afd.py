from automata.fa.dfa import DFA


def minimiser_afd(afd: DFA) -> DFA:
    return afd.minify(retain_names=True)
