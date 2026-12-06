from collections import defaultdict

from automata.fa.nfa import NFA

if __package__:
    from .analyseur_expression_reguliere import AnalyseurExpressionReguliere
else:
    from analyseur_expression_reguliere import AnalyseurExpressionReguliere


def construire_afn(expression: str) -> NFA:
    analyseur = AnalyseurExpressionReguliere(expression)
    erreur = analyseur.erreur_validation()
    if erreur:
        raise ValueError(f"Expression invalide : {erreur}")

    transitions = defaultdict(lambda: defaultdict(set))
    etats = set()
    prochain_etat = 0

    def creer_etat() -> int:
        nonlocal prochain_etat
        etat = prochain_etat
        prochain_etat += 1
        etats.add(etat)
        return etat

    def ajouter_transition(source: int, symbole: str, cible: int) -> None:
        transitions[source][symbole].add(cible)

    pile = []
    for symbole in analyseur.convertir_en_postfixe():
        if symbole.isalnum() or symbole == "ε":
            debut = creer_etat()
            fin = creer_etat()
            ajouter_transition(debut, "" if symbole == "ε" else symbole, fin)
            pile.append((debut, fin))
        elif symbole == ".":
            if len(pile) < 2:
                raise ValueError("Expression invalide : concaténation incomplète.")
            debut_droite, fin_droite = pile.pop()
            debut_gauche, fin_gauche = pile.pop()
            ajouter_transition(fin_gauche, "", debut_droite)
            pile.append((debut_gauche, fin_droite))
        elif symbole == "|":
            if len(pile) < 2:
                raise ValueError("Expression invalide : union incomplète.")
            debut_droite, fin_droite = pile.pop()
            debut_gauche, fin_gauche = pile.pop()
            debut = creer_etat()
            fin = creer_etat()
            ajouter_transition(debut, "", debut_gauche)
            ajouter_transition(debut, "", debut_droite)
            ajouter_transition(fin_gauche, "", fin)
            ajouter_transition(fin_droite, "", fin)
            pile.append((debut, fin))
        elif symbole in {"*", "+"}:
            if not pile:
                raise ValueError(
                    f"Expression invalide : l'opérateur '{symbole}' est sans opérande."
                )
            debut_fragment, fin_fragment = pile.pop()
            debut = creer_etat()
            fin = creer_etat()
            ajouter_transition(debut, "", debut_fragment)
            ajouter_transition(fin_fragment, "", debut_fragment)
            ajouter_transition(fin_fragment, "", fin)
            if symbole == "*":
                ajouter_transition(debut, "", fin)
            pile.append((debut, fin))
        else:
            raise ValueError(f"Symbole inattendu dans l'expression : '{symbole}'.")

    if len(pile) != 1:
        raise ValueError("Expression invalide : les opérandes ne forment pas un seul AFN.")

    etat_initial, etat_final = pile.pop()
    alphabet = {
        caractere
        for caractere in analyseur.expression
        if caractere.isalnum() and caractere != "ε"
    }
    transitions_completes = {
        etat: {
            symbole: frozenset(etats_cibles)
            for symbole, etats_cibles in transitions[etat].items()
        }
        for etat in etats
    }

    return NFA(
        states=etats,
        input_symbols=alphabet,
        transitions=transitions_completes,
        initial_state=etat_initial,
        final_states={etat_final},
    )
