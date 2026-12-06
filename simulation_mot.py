from automata.fa.dfa import DFA


def simuler_mot(afd: DFA, mot: str, noms_etats: dict):
    etat_courant = afd.initial_state
    chemin = [noms_etats[etat_courant]]

    for symbole in mot:
        etat_suivant = afd.transitions.get(etat_courant, {}).get(symbole)
        if etat_suivant is None:
            return False, chemin
        etat_courant = etat_suivant
        chemin.append(noms_etats[etat_courant])

    return etat_courant in afd.final_states, chemin
