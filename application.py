import streamlit as st
from automata.base.exceptions import InvalidRegexError

from modules.visualisation_automates import (
    creer_noms_etats,
    dessiner_afd_graphviz,
    dessiner_afn_graphviz,
)
from modules.determinisation_afd import determiniser
from modules.minimisation_afd import minimiser_afd
from modules.construction_afn import construire_afn
from modules.analyseur_expression_reguliere import AnalyseurExpressionReguliere
from modules.simulation_mot import simuler_mot


st.set_page_config(
    page_title="Plateforme pour Projet LFCD",
    page_icon="⚙️",
    layout="wide",
)

EXPRESSION_REGULIERE_DEFAUT = "(a|b)*abb"

EDITEUR_EXPRESSION = st.components.v2.component(
    "editeur_expression_lfcd",
    html="""
    <div class="editeur-expression">
      <label for="champ-expression">Entrez votre expression régulière :</label>
      <div class="ligne-expression">
        <input id="champ-expression" type="text" placeholder="Exemple : (a|b)*abb" />
        <button
          id="bouton-epsilon"
          type="button"
          aria-label="Insérer epsilon à la position du curseur"
          title="Insérer ε à la position du curseur"
        >ε</button>
      </div>
    </div>
    """,
    css="""
    .editeur-expression {
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
      font-family: var(--st-font);
      color: var(--st-text-color);
    }

    .ligne-expression {
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }

    #champ-expression {
      box-sizing: border-box;
      flex: 1;
      min-width: 0;
      height: 2.5rem;
      padding: 0 0.75rem;
      border: 1px solid var(--st-widget-border-color);
      border-radius: var(--st-base-radius);
      background: var(--st-background-color);
      color: var(--st-text-color);
      font: inherit;
    }

    #champ-expression:focus {
      border-color: var(--st-primary-color);
      outline: 1px solid var(--st-primary-color);
    }

    #bouton-epsilon {
      min-width: 2.5rem;
      height: 2.5rem;
      border: 1px solid var(--st-widget-border-color);
      border-radius: var(--st-button-radius);
      background: var(--st-secondary-background-color);
      color: var(--st-text-color);
      font: inherit;
      cursor: pointer;
    }
    """,
    js="""
    export default function (composant) {
      const {
        data: donnees,
        parentElement: conteneurParent,
        setStateValue: definirValeurEtat,
      } = composant
      const champExpression = conteneurParent.querySelector("#champ-expression")
      const boutonEpsilon = conteneurParent.querySelector("#bouton-epsilon")

      if (!champExpression || !boutonEpsilon) return

      const valeurSuivante = donnees?.valeur ?? ""
      if (champExpression.value !== valeurSuivante) {
        champExpression.value = valeurSuivante
      }

      champExpression.oninput = () => {
        definirValeurEtat("valeur", champExpression.value)
      }

      boutonEpsilon.onpointerdown = (evenement) => {
        evenement.preventDefault()
      }

      boutonEpsilon.onclick = () => {
        const debutSelection = champExpression.selectionStart ?? champExpression.value.length
        const finSelection = champExpression.selectionEnd ?? debutSelection
        const expression = champExpression.value.slice(0, debutSelection)
          + "ε"
          + champExpression.value.slice(finSelection)

        champExpression.value = expression
        champExpression.focus()
        champExpression.setSelectionRange(debutSelection + 1, debutSelection + 1)
        definirValeurEtat("valeur", expression)
      }
    }
    """,
)


st.title("⚙️ Projet LFCD")
st.markdown("### De l'Expression Régulière à l'Automate Déterministe Minimal")

etat_editeur = st.session_state.get("editeur_expression", {})
expression_reguliere = etat_editeur.get(
    "valeur",
    EXPRESSION_REGULIERE_DEFAUT,
)
resultat_editeur = EDITEUR_EXPRESSION(
    key="editeur_expression",
    data={"valeur": expression_reguliere},
    default={"valeur": EXPRESSION_REGULIERE_DEFAUT},
    on_valeur_change=lambda: None,
)
expression_reguliere = resultat_editeur.valeur

st.sidebar.header("🎛️ Configuration")
mot_a_tester = st.sidebar.text_input("Mot à tester :", value="ababb")

if not expression_reguliere:
    st.error("Expression régulière invalide : l'expression ne peut pas être vide.")
else:
    analyseur = AnalyseurExpressionReguliere(expression_reguliere)
    erreur_validation = analyseur.erreur_validation()

    if erreur_validation:
        st.error(f"Expression régulière invalide : {erreur_validation}")
    else:
        expression_concatenation = analyseur.inserer_concatenation()
        expression_postfixee = analyseur.convertir_en_postfixe()

        try:
            afn = construire_afn(analyseur.expression)
        except InvalidRegexError as erreur:
            st.error(f"Expression régulière invalide : {erreur}")
        else:
            afd = determiniser(afn)
            afd_minimal = minimiser_afd(afd)
            alphabet = sorted(afn.input_symbols)
            noms_etats_afn = creer_noms_etats(afn.states, "q")
            noms_etats_afd = creer_noms_etats(afd.states, "D")
            noms_etats_afd_minimal = creer_noms_etats(afd_minimal.states, "M")

            (
                onglet_analyse_syntaxique,
                onglet_afn,
                onglet_afd,
                onglet_afd_minimal,
                onglet_test_mots,
            ) = st.tabs(
                [
                    "1. Analyse Syntaxique",
                    "2. ε-AFN (Thompson)",
                    "3. AFD (Déterminisé)",
                    "4. AFD Minimal",
                    "5. Testeur de Mots",
                ]
            )

            with onglet_analyse_syntaxique:
                st.subheader("📝 Conversion Infixe vers Postfixe (RPN)")
                colonne_gauche, colonne_droite = st.columns(2)
                with colonne_gauche:
                    st.info(f"**Expression brute :** `{expression_reguliere}`")
                    st.success(f"**Avec concaténation `.` :** `{expression_concatenation}`")
                with colonne_droite:
                    st.warning(f"**Notation Postfixée (RPN) :** `{expression_postfixee}`")

            with onglet_afn:
                st.subheader("🔄 Construction de Thompson (ε-AFN)")
                st.write(f"**Alphabet détecté :** `{alphabet}`")
                st.graphviz_chart(
                    dessiner_afn_graphviz(afn),
                    alt="Graphe de l'automate non déterministe avec transitions epsilon",
                )

            with onglet_afd:
                st.subheader("🎯 Automate Fini Déterministe (AFD)")
                colonne_gauche, colonne_droite = st.columns([1, 2])
                with colonne_gauche:
                    st.write("**Table des sous-ensembles :**")
                    donnees_sous_ensembles = []
                    for etats, nom_afd in noms_etats_afd.items():
                        noms_afn = sorted(
                            noms_etats_afn[etat] for etat in etats
                        )
                        est_acceptant = (
                            " (Acceptant)" if etats in afd.final_states else ""
                        )
                        donnees_sous_ensembles.append(
                            {
                                "État AFD": nom_afd,
                                "États AFN": ", ".join(noms_afn) + est_acceptant,
                            }
                        )
                    st.dataframe(
                        donnees_sous_ensembles,
                        width="stretch",
                        alt="États de l'AFN composant chaque état de l'AFD",
                    )
                with colonne_droite:
                    st.graphviz_chart(
                        dessiner_afd_graphviz(afd, noms_etats_afd),
                        alt="Graphe de l'automate déterministe",
                    )

            with onglet_afd_minimal:
                st.subheader("⚡ Automate Fini Déterministe Minimal")
                colonne_afn, colonne_afd, colonne_afd_minimal = st.columns(3)
                colonne_afn.metric("États AFN", len(afn.states))
                colonne_afd.metric("États AFD", len(afd.states))
                colonne_afd_minimal.metric(
                    "États AFD Minimal",
                    len(afd_minimal.states),
                )
                st.graphviz_chart(
                    dessiner_afd_graphviz(afd_minimal, noms_etats_afd_minimal),
                    alt="Graphe de l'automate déterministe minimal",
                )

            with onglet_test_mots:
                st.subheader("🧪 Simulation et Validation de Mots")
                mot_accepte, chemin_execution = simuler_mot(
                    afd_minimal,
                    mot_a_tester,
                    noms_etats_afd_minimal,
                )
                if mot_accepte:
                    st.success(f"✅ Le mot **'{mot_a_tester}'** est **ACCEPTÉ** !")
                else:
                    st.error(f"❌ Le mot **'{mot_a_tester}'** est **REJETÉ**.")
                st.write(
                    f"**Chemin d'exécution :** `{' ➔ '.join(chemin_execution)}`"
                )
