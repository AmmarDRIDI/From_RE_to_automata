class AnalyseurExpressionReguliere:
    def __init__(self, expression: str):
        self.expression = expression.replace(" ", "")

    def erreur_validation(self):
        if not self.expression:
            return "L'expression ne peut pas être vide."

        operande_attendu = True
        profondeur_parentheses = 0

        for caractere in self.expression:
            if caractere.isalnum() or caractere == "ε":
                operande_attendu = False
            elif caractere == "(":
                profondeur_parentheses += 1
                operande_attendu = True
            elif caractere == ")":
                if profondeur_parentheses == 0:
                    return "Parenthèse fermante sans parenthèse ouvrante."
                if operande_attendu:
                    return "Parenthèses vides ou opérateur sans opérande avant ')'."
                profondeur_parentheses -= 1
                operande_attendu = False
            elif caractere in {"*", "+"}:
                if operande_attendu:
                    return f"L'opérateur '{caractere}' doit suivre une expression."
            elif caractere in {"|", "."}:
                if operande_attendu:
                    return f"L'opérateur '{caractere}' doit suivre une expression."
                operande_attendu = True
            else:
                return f"Caractère non autorisé : '{caractere}'."

        if profondeur_parentheses:
            return "Il manque une parenthèse fermante."
        if operande_attendu:
            return "L'expression ne peut pas se terminer par un opérateur."
        return None

    def inserer_concatenation(self) -> str:
        resultat = []
        operateurs = {"|", "*", "+", "."}

        for indice, courant in enumerate(self.expression):
            resultat.append(courant)
            if indice + 1 == len(self.expression):
                continue

            suivant = self.expression[indice + 1]
            courant_est_operande = (
                courant not in operateurs and courant != "("
            ) or courant in {"*", "+", ")"}
            suivant_est_operande = (
                suivant not in operateurs and suivant != ")"
            ) or suivant == "("

            if courant_est_operande and suivant_est_operande:
                resultat.append(".")

        return "".join(resultat)

    def convertir_en_postfixe(self) -> str:
        expression_formatee = self.inserer_concatenation()
        expression_postfixee = []
        pile = []
        priorite = {"*": 3, "+": 3, ".": 2, "|": 1}

        for caractere in expression_formatee:
            if caractere.isalnum() or caractere in {"ε", "e"}:
                expression_postfixee.append(caractere)
            elif caractere == "(":
                pile.append(caractere)
            elif caractere == ")":
                while pile and pile[-1] != "(":
                    expression_postfixee.append(pile.pop())
                if pile and pile[-1] == "(":
                    pile.pop()
            elif caractere in priorite:
                while (
                    pile
                    and pile[-1] != "("
                    and priorite.get(pile[-1], 0) >= priorite[caractere]
                ):
                    expression_postfixee.append(pile.pop())
                pile.append(caractere)
            else:
                expression_postfixee.append(caractere)

        while pile:
            expression_postfixee.append(pile.pop())

        return "".join(expression_postfixee)
