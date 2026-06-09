import math
import re
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from sympy import symbols
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)


class MathValidationError(Exception):
    pass


class MathValidatorService:
    def __init__(self) -> None:
        self.transformations = (
            standard_transformations
            + (implicit_multiplication_application, convert_xor)
        )

    def _format_number(self, value: float | int) -> str:
        decimal_value = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        if decimal_value == decimal_value.to_integral():
            return str(int(decimal_value))

        return str(decimal_value).replace(".", ",")

    def _extract_numbers(self, text: str) -> list[float]:
        matches = re.findall(r"-?\d+(?:[.,]\d+)?", str(text))
        numbers = []

        for item in matches:
            try:
                numbers.append(float(item.replace(",", ".")))
            except ValueError:
                pass

        return numbers

    def _number_matches(self, expected: float | int, alternative_text: str) -> bool:
        numbers = self._extract_numbers(alternative_text)
        return any(abs(float(expected) - number) < 0.00001 for number in numbers)

    def _ensure_unique_correct_alternative(
        self,
        alternatives: dict[str, str],
        correct_letter: str,
        expected_result: float | int,
    ) -> dict[str, str]:
        expected_text = self._format_number(expected_result)
        alternatives[correct_letter] = expected_text

        delta = 1

        for letter in ["A", "B", "C", "D", "E"]:
            if letter == correct_letter:
                continue

            if self._number_matches(expected_result, alternatives[letter]):
                alternatives[letter] = self._format_number(float(expected_result) + delta)
                delta += 1

        return alternatives

    def _ensure_safe_expression(self, expression: str) -> None:
        allowed = re.fullmatch(r"[0-9xX+\-*/^().,\s]+", expression)

        if not allowed:
            raise MathValidationError("Expressão matemática contém caracteres não permitidos.")

    def _parse_expression(self, expression: str):
        self._ensure_safe_expression(expression)

        expression = expression.replace(",", ".")
        x = symbols("x")

        return parse_expr(
            expression,
            transformations=self.transformations,
            local_dict={"x": x, "X": x},
            evaluate=True,
        )

    def validate_function_evaluation(self, question_data: dict[str, Any]) -> dict[str, Any]:
        validation = question_data.get("validation", {})

        expression = validation.get("expression")
        variable_value = validation.get("x_value")

        if expression is None or variable_value is None:
            raise MathValidationError("Dados de validação incompletos para função.")

        expr = self._parse_expression(str(expression))
        x = symbols("x")

        try:
            x_value = float(str(variable_value).replace(",", "."))
        except ValueError as exc:
            raise MathValidationError("Valor de x inválido.") from exc

        expected_result = float(expr.subs(x, x_value))
        alternatives = question_data.get("alternatives", {})

        if set(alternatives.keys()) != {"A", "B", "C", "D", "E"}:
            raise MathValidationError("Alternativas inválidas.")

        matching_letters = [
            letter
            for letter, text in alternatives.items()
            if self._number_matches(expected_result, text)
        ]

        correct_letter = matching_letters[0] if matching_letters else question_data.get("correct_answer", "A")

        if correct_letter not in ["A", "B", "C", "D", "E"]:
            correct_letter = "A"

        alternatives = self._ensure_unique_correct_alternative(
            alternatives,
            correct_letter,
            expected_result,
        )

        expected_text = self._format_number(expected_result)
        x_text = self._format_number(x_value)

        question_data["alternatives"] = alternatives
        question_data["correct_answer"] = correct_letter
        question_data["explanation"] = (
            f"Substituindo x = {x_text} em f(x) = {expression}, "
            f"temos f({x_text}) = {expected_text}. "
            f"Portanto, a alternativa correta é {correct_letter}."
        )
        question_data.pop("validation", None)

        return question_data

    def validate_combinatorics_count(self, question_data: dict[str, Any]) -> dict[str, Any]:
        validation = question_data.get("validation", {})

        operation = validation.get("operation")
        n = validation.get("n")
        k = validation.get("k")

        if operation not in ["combination", "arrangement", "permutation"]:
            raise MathValidationError("Operação de combinatória inválida.")

        try:
            n = int(n)
            k = int(k) if k is not None else None
        except (TypeError, ValueError) as exc:
            raise MathValidationError("Valores de n/k inválidos.") from exc

        if n <= 0:
            raise MathValidationError("n precisa ser positivo.")

        if operation in ["combination", "arrangement"]:
            if k is None:
                raise MathValidationError("k é obrigatório para combinação/arranjo.")

            if k < 0 or k > n:
                raise MathValidationError("k precisa estar entre 0 e n.")

        if operation == "combination":
            expected_result = math.comb(n, k)
            formula_text = f"C({n},{k}) = {n}! / ({k}!({n}-{k})!) = {expected_result}"
            concept_text = "Como a ordem não importa, usamos combinação."

        elif operation == "arrangement":
            expected_result = math.factorial(n) // math.factorial(n - k)
            formula_text = f"A({n},{k}) = {n}! / ({n}-{k})! = {expected_result}"
            concept_text = "Como a ordem importa e não há repetição, usamos arranjo."

        else:
            expected_result = math.factorial(n)
            formula_text = f"P({n}) = {n}! = {expected_result}"
            concept_text = "Como todos os elementos distintos serão ordenados, usamos permutação."

        alternatives = question_data.get("alternatives", {})

        if set(alternatives.keys()) != {"A", "B", "C", "D", "E"}:
            raise MathValidationError("Alternativas inválidas.")

        matching_letters = [
            letter
            for letter, text in alternatives.items()
            if self._number_matches(expected_result, text)
        ]

        correct_letter = matching_letters[0] if matching_letters else question_data.get("correct_answer", "A")

        if correct_letter not in ["A", "B", "C", "D", "E"]:
            correct_letter = "A"

        alternatives = self._ensure_unique_correct_alternative(
            alternatives,
            correct_letter,
            expected_result,
        )

        question_data["alternatives"] = alternatives
        question_data["correct_answer"] = correct_letter
        question_data["explanation"] = (
            f"{concept_text} Assim, {formula_text}. "
            f"Portanto, a alternativa correta é {correct_letter}."
        )
        question_data.pop("validation", None)

        return question_data

    def validate(self, question_data: dict[str, Any]) -> dict[str, Any]:
        validation = question_data.get("validation", {})
        question_type = validation.get("type")

        if question_type == "function_evaluation":
            return self.validate_function_evaluation(question_data)

        if question_type == "combinatorics_count":
            return self.validate_combinatorics_count(question_data)

        raise MathValidationError(f"Tipo de validação não suportado: {question_type}")
