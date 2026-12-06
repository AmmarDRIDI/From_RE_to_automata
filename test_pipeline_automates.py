import unittest

from .visualisation_automates import creer_noms_etats
from .determinisation_afd import determiniser
from .minimisation_afd import minimiser_afd
from .construction_afn import construire_afn
from .analyseur_expression_reguliere import AnalyseurExpressionReguliere
from .simulation_mot import simuler_mot


def construire_afd_minimal(expression: str):
    analyseur = AnalyseurExpressionReguliere(expression)
    if analyseur.erreur_validation():
        raise ValueError(f"Expression invalide : {expression}")

    afn = construire_afn(analyseur.expression)
    afd = determiniser(afn)
    return minimiser_afd(afd)


class TestsPipelineAutomates(unittest.TestCase):
    def test_construction_afn_suit_les_regles_formelles_de_thompson(self):
        def compter_transitions(afn, symbole):
            return sum(
                len(cibles)
                for transitions_etat in afn.transitions.values()
                for etiquette, cibles in transitions_etat.items()
                if etiquette == symbole
            )

        afn_symbole = construire_afn("a")
        self.assertEqual(len(afn_symbole.states), 2)
        self.assertEqual(compter_transitions(afn_symbole, "a"), 1)

        afn_concatenation = construire_afn("a.b")
        self.assertEqual(len(afn_concatenation.states), 4)
        self.assertEqual(compter_transitions(afn_concatenation, ""), 1)

        afn_union = construire_afn("a|b")
        self.assertEqual(len(afn_union.states), 6)
        self.assertEqual(compter_transitions(afn_union, ""), 4)

        afn_etoile = construire_afn("a*")
        self.assertEqual(len(afn_etoile.states), 4)
        self.assertEqual(compter_transitions(afn_etoile, ""), 4)

    def test_expression_par_defaut_accepte_les_mots_finissant_par_abb(self):
        afd = construire_afd_minimal("(a|b)*abb")
        noms_etats = creer_noms_etats(afd.states, "M")

        self.assertTrue(simuler_mot(afd, "ababb", noms_etats)[0])
        self.assertTrue(simuler_mot(afd, "abb", noms_etats)[0])
        self.assertFalse(simuler_mot(afd, "ababa", noms_etats)[0])

    def test_fermeture_positive_exige_au_moins_un_symbole(self):
        afd = construire_afd_minimal("a+")
        noms_etats = creer_noms_etats(afd.states, "M")

        self.assertTrue(simuler_mot(afd, "a", noms_etats)[0])
        self.assertTrue(simuler_mot(afd, "aaa", noms_etats)[0])
        self.assertFalse(simuler_mot(afd, "", noms_etats)[0])

    def test_epsilon_et_concatenation_explicite_sont_pris_en_charge(self):
        afn_epsilon = construire_afn("ε|a")
        afd_epsilon = construire_afd_minimal("ε|a")
        noms_etats_epsilon = creer_noms_etats(afd_epsilon.states, "M")
        afd_concatenation = construire_afd_minimal("a.b")
        noms_etats_concatenation = creer_noms_etats(
            afd_concatenation.states, "M"
        )

        self.assertNotIn("ε", afn_epsilon.input_symbols)
        self.assertTrue(simuler_mot(afd_epsilon, "", noms_etats_epsilon)[0])
        self.assertTrue(simuler_mot(afd_epsilon, "a", noms_etats_epsilon)[0])
        self.assertTrue(
            simuler_mot(
                afd_concatenation,
                "ab",
                noms_etats_concatenation,
            )[0]
        )
        self.assertFalse(
            simuler_mot(
                afd_concatenation,
                "a",
                noms_etats_concatenation,
            )[0]
        )


if __name__ == "__main__":
    unittest.main()
