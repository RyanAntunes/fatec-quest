import json
import re
import unicodedata
from typing import Any

from openai import OpenAI

from app.core.config import settings
from app.services.math_validator_service import MathValidatorService


class AIService:
    """
    Serviço responsável por gerar questões com IA e validar automaticamente
    quando o tema possui validador determinístico no backend.
    """

    SUPPORTED_DETERMINISTIC_TYPES = {
        "function_evaluation",
        "combinatorics_count",
    }

    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        self.math_validator = MathValidatorService()

    def _extract_json(self, text: str) -> dict[str, Any]:
        if not text:
            raise ValueError("Resposta vazia da IA.")

        cleaned = text.strip()

        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```json", "", cleaned, flags=re.IGNORECASE).strip()
            cleaned = re.sub(r"^```", "", cleaned).strip()
            cleaned = re.sub(r"```$", "", cleaned).strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            start = cleaned.find("{")
            end = cleaned.rfind("}")

            if start == -1 or end == -1 or end <= start:
                raise

            return json.loads(cleaned[start:end + 1])

    def _remove_accents(self, value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value)
        return "".join(char for char in normalized if not unicodedata.combining(char))

    def _normalize_text(self, value: str | None) -> str:
        if not value:
            return ""

        text = self._remove_accents(str(value).lower().strip())
        text = re.sub(r"\s+", " ", text)
        return text

    def _is_math_subject(self, subject_name: str) -> bool:
        subject = self._normalize_text(subject_name)
        return "matematica" in subject or "raciocinio logico" in subject

    def _is_combinatorics_theme(self, theme_name: str | None) -> bool:
        theme = self._normalize_text(theme_name)

        return any(
            keyword in theme
            for keyword in [
                "analise combinatoria",
                "combinatoria",
                "combinacao",
                "arranjo",
                "permutacao",
                "contagem",
            ]
        )

    def _is_function_theme(self, theme_name: str | None) -> bool:
        theme = self._normalize_text(theme_name)

        return any(
            keyword in theme
            for keyword in [
                "funcao",
                "funcoes",
                "funcao afim",
                "funcao quadratica",
                "maximo e minimo",
                "exponencial",
                "logaritmica",
            ]
        )

    def _normalize_question_payload(self, data: dict[str, Any]) -> dict[str, Any]:
        alternatives = data.get("alternatives", {})

        normalized = {
            "statement": str(data.get("statement", "")).strip(),
            "alternatives": {
                "A": str(alternatives.get("A", "")).strip(),
                "B": str(alternatives.get("B", "")).strip(),
                "C": str(alternatives.get("C", "")).strip(),
                "D": str(alternatives.get("D", "")).strip(),
                "E": str(alternatives.get("E", "")).strip(),
            },
            "correct_answer": str(data.get("correct_answer", "")).strip().upper(),
            "explanation": str(data.get("explanation", "")).strip(),
            "validation": data.get("validation", {}),
        }

        if normalized["correct_answer"] not in ["A", "B", "C", "D", "E"]:
            normalized["correct_answer"] = "A"

        if not normalized["statement"]:
            raise ValueError("Enunciado vazio gerado pela IA.")

        if any(not value for value in normalized["alternatives"].values()):
            raise ValueError("Uma ou mais alternativas vieram vazias.")

        if not normalized["explanation"]:
            raise ValueError("Explicação vazia gerada pela IA.")

        return normalized

    def _reject_if_theme_mismatch(self, question_data: dict[str, Any], theme_name: str | None) -> None:
        statement = self._normalize_text(question_data.get("statement", ""))
        validation_type = question_data.get("validation", {}).get("type")

        if self._is_combinatorics_theme(theme_name):
            forbidden_markers = [
                "f(x)",
                "c(x)",
                "funcao",
                "parabola",
                "vertice",
                "grafico",
                "valor de f",
                "valor de c",
            ]

            if validation_type != "combinatorics_count":
                raise ValueError("Tema de combinatória recebeu tipo de validação incorreto.")

            if any(marker in statement for marker in forbidden_markers):
                raise ValueError("Questão rejeitada: tema é combinatória, mas o enunciado parece ser de função.")

    def _build_generation_prompt(self, subject_name: str, theme_name: str | None, difficulty: str) -> str:
        theme_text = theme_name or "Livre"

        if self._is_math_subject(subject_name) and self._is_combinatorics_theme(theme_name):
            return f"""
            Gere uma questão inédita no estilo do vestibular FATEC.

            Disciplina: {subject_name}
            Tema: {theme_text}
            Dificuldade: {difficulty}

            IMPORTANTE:
            Gere somente questão de ANÁLISE COMBINATÓRIA.
            Não gere questão de função, equação, gráfico, parábola, porcentagem ou geometria.

            Escolha apenas UM destes modelos:

            1. combination:
               - Use quando a ordem NÃO importa.
               - Exemplo: escolher 3 alunos entre 10.

            2. arrangement:
               - Use quando a ordem importa e não há repetição.
               - Exemplo: formar uma senha, fila, pódio, ranking ou cargos com k posições usando n elementos distintos.

            3. permutation:
               - Use para ordenar todos os n elementos distintos.
               - Exemplo: organizar 6 livros diferentes em uma prateleira.

            Regras obrigatórias:
            - Deve ter exatamente 5 alternativas: A, B, C, D e E.
            - Apenas uma alternativa pode estar correta.
            - Inclua a resposta correta entre as alternativas.
            - O enunciado deve deixar claro se a ordem importa ou não.
            - Não use f(x), C(x), função, gráfico, parábola, vértice ou expressão algébrica.
            - Retorne somente JSON válido.
            - Não use markdown.

            Formato obrigatório:
            {{
              "statement": "Enunciado da questão",
              "alternatives": {{
                "A": "Alternativa A",
                "B": "Alternativa B",
                "C": "Alternativa C",
                "D": "Alternativa D",
                "E": "Alternativa E"
              }},
              "correct_answer": "A",
              "explanation": "Explicação",
              "validation": {{
                "type": "combinatorics_count",
                "operation": "combination",
                "n": 10,
                "k": 3
              }}
            }}

            Observações:
            - Para permutation, use "k": null.
            - Para combination e arrangement, informe n e k.
            """

        if self._is_math_subject(subject_name) and self._is_function_theme(theme_name):
            return f"""
            Gere uma questão inédita no estilo do vestibular FATEC.

            Disciplina: {subject_name}
            Tema: {theme_text}
            Dificuldade: {difficulty}

            IMPORTANTE:
            Gere somente questão de matemática do tipo function_evaluation.

            A questão deve pedir o valor de uma função para um x específico.
            Exemplo: dada f(x) = 2*x + 10, calcule f(5).

            Regras obrigatórias:
            - Use exatamente 5 alternativas: A, B, C, D e E.
            - Apenas uma alternativa pode estar correta.
            - Inclua a resposta correta entre as alternativas.
            - Use expressão matemática simples em função de x.
            - Em "validation.expression", use somente números, x, +, -, *, /, ^ e parênteses.
            - Em "validation.x_value", informe o valor numérico de x usado no enunciado.
            - Retorne somente JSON válido.
            - Não use markdown.

            Formato obrigatório:
            {{
              "statement": "Enunciado da questão",
              "alternatives": {{
                "A": "Alternativa A",
                "B": "Alternativa B",
                "C": "Alternativa C",
                "D": "Alternativa D",
                "E": "Alternativa E"
              }},
              "correct_answer": "A",
              "explanation": "Explicação",
              "validation": {{
                "type": "function_evaluation",
                "expression": "2*x + 10",
                "x_value": 5
              }}
            }}
            """

        return f"""
        Gere uma questão inédita no estilo do vestibular FATEC.

        Disciplina: {subject_name}
        Tema: {theme_text}
        Dificuldade: {difficulty}

        IMPORTANTE:
        Gere uma questão estritamente alinhada ao tema informado.
        Não gere questão de função matemática se o tema não for função.
        Não gere questão fora da disciplina informada.

        Regras obrigatórias:
        - Deve ter exatamente 5 alternativas: A, B, C, D e E.
        - Apenas uma alternativa pode estar correta.
        - O campo "correct_answer" deve conter a letra correta.
        - A explicação deve confirmar a mesma alternativa indicada em "correct_answer".
        - Retorne somente JSON válido.
        - Não use markdown.

        Formato obrigatório:
        {{
          "statement": "Enunciado da questão",
          "alternatives": {{
            "A": "Alternativa A",
            "B": "Alternativa B",
            "C": "Alternativa C",
            "D": "Alternativa D",
            "E": "Alternativa E"
          }},
          "correct_answer": "A",
          "explanation": "Explicação",
          "validation": {{
            "type": "generic_mcq"
          }}
        }}
        """

    def _validate_or_cleanup_question(self, question_data: dict[str, Any], theme_name: str | None) -> dict[str, Any]:
        self._reject_if_theme_mismatch(question_data, theme_name)

        validation_type = question_data.get("validation", {}).get("type")

        if validation_type in self.SUPPORTED_DETERMINISTIC_TYPES:
            return self.math_validator.validate(question_data)

        question_data.pop("validation", None)
        return question_data

    def generate_question_payload(
        self,
        subject_name: str,
        theme_name: str | None,
        difficulty: str
    ) -> dict[str, Any]:
        if not self.client:
            if self._is_combinatorics_theme(theme_name):
                return {
                    "statement": "De quantas maneiras uma comissão de 3 alunos pode ser escolhida entre 8 candidatos?",
                    "alternatives": {
                        "A": "24",
                        "B": "56",
                        "C": "336",
                        "D": "40",
                        "E": "64",
                    },
                    "correct_answer": "B",
                    "explanation": "Como a ordem não importa, usamos combinação: C(8,3) = 8! / (3!(8-3)!) = 56. Portanto, a alternativa correta é B.",
                }

            return {
                "statement": "Considere a função C(x) = 2x + 10. Qual é o valor de C(5)?",
                "alternatives": {
                    "A": "15",
                    "B": "20",
                    "C": "25",
                    "D": "30",
                    "E": "40",
                },
                "correct_answer": "B",
                "explanation": "Substituindo x = 5 em C(x) = 2x + 10, temos C(5) = 20. Portanto, a alternativa correta é B.",
            }

        last_error = None

        for _ in range(5):
            prompt = self._build_generation_prompt(subject_name, theme_name, difficulty)

            try:
                response = self.client.responses.create(
                    model=settings.openai_model,
                    input=prompt,
                )

                generated_data = self._extract_json(getattr(response, "output_text", ""))
                normalized_data = self._normalize_question_payload(generated_data)

                validated_data = self._validate_or_cleanup_question(normalized_data, theme_name)

                return validated_data

            except Exception as exc:
                last_error = exc
                continue

        raise ValueError(
            f"Não foi possível gerar uma questão consistente para o tema '{theme_name}' após 5 tentativas. "
            f"Último erro: {last_error}"
        )

    def generate_feedback(
        self,
        statement: str,
        explanation: str,
        correct_answer: str,
        selected_answer: str
    ) -> str:
        selected = selected_answer.upper()
        correct = correct_answer.upper()

        if selected == correct:
            return (
                f"Boa resposta. Você marcou {selected}, que é a alternativa correta. "
                f"Revise a explicação para consolidar o conceito: {explanation}"
            )

        return (
            f"Você marcou {selected}, mas a alternativa correta é {correct}. "
            f"Revise o raciocínio: {explanation}"
        )
