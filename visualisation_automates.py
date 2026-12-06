import graphviz


def creer_noms_etats(etats, prefixe: str) -> dict:
    etats_ordonnes = sorted(etats, key=repr)
    return {
        etat: f"{prefixe}{indice}"
        for indice, etat in enumerate(etats_ordonnes)
    }


def _dessiner_automate(automate, noms_etats: dict, etat_initial):
    graphe = graphviz.Digraph(graph_attr={"rankdir": "LR"})
    graphe.node("debut", shape="none", label="")
    graphe.edge("debut", noms_etats[etat_initial])

    for etat, nom in noms_etats.items():
        forme = "doublecircle" if etat in automate.final_states else "circle"
        graphe.node(nom, shape=forme)

    transitions = sorted(
        automate.iter_transitions(),
        key=lambda transition: tuple(map(str, transition)),
    )
    for etat_source, etat_cible, symbole in transitions:
        nom_transition = (
            "ε" if str(symbole) in {"", "λ", "epsilon"} else str(symbole)
        )
        graphe.edge(
            noms_etats[etat_source],
            noms_etats[etat_cible],
            label=nom_transition,
        )

    return graphe


def dessiner_afn_graphviz(afn):
    noms_etats = creer_noms_etats(afn.states, "q")
    return _dessiner_automate(afn, noms_etats, afn.initial_state)


def dessiner_afd_graphviz(afd, noms_etats: dict):
    return _dessiner_automate(afd, noms_etats, afd.initial_state)
