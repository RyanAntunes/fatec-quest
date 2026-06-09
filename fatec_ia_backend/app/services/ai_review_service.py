import json
import re
from typing import Any

from openai import OpenAI

from app.core.config import settings


class QuestionReviewRejected(Exception):
    def __init__(self, message: str, review: dict[str, Any] | None = None):
        super().__init__(message)
        self.review = review or {}


class AIReviewService:
    REVIEW_SCHEMA = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "valid": {"type": "boolean"},
            "score": {"type": "integer", "minimum": 0, "maximum": 10},
            "checked_correct_answer": {
                "type": "string",
                "enum": ["A", "B", "C", "D", "E", "UNKNOWN"],
            },
            "checked_correct_value": {"type": "string"},
            "theme_alignment": {
                "type": "string",
                "enum": ["aligned", "partially_aligned", "not_aligned"],
            },
            "difficulty_alignment": {
                "type": "string",
                "enum": ["adequate", "too_easy", "too_hard", "unclear"],
            },
            "has_single_correct_option": {"type": "boolean"},
            "errors": {
                "type": "array",
                "items": {"type": "string"},
            },
            "reason": {"type": "string"},
        },
        "required": [
            "valid",
            "score",
            "checked_correct_answer",
            "checked_correct_value",
            "theme_alignment",
            "difficulty_alignment",
            "has_single_correct_option",
            "errors",
            "reason",
        ],
    }

    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        self.model = getattr(settings, "openai_review_model", settings.openai_model)

        # Mantido apenas por compatibilidade com o config/.env.
        # A aprovação NÃO depende mais de score/dificuldade.
        self.min_score = getattr(settings, "question_min_review_score", 8)

    def _extract_json(self, text: str) -> dict[str, Any]:
        if not text:
            raise ValueError("Resposta vazia da banca avaliadora.")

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

    def _validate_basic_structure(self, question_data: dict[str, Any]) -> None:
        alternatives = question_data.get("alternatives", {})
        correct_answer = str(question_data.get("correct_answer", "")).upper().strip()

        if not question_data.get("statement"):
            raise QuestionReviewRejected("Questão rejeitada: enunciado vazio.")

        if set(alternatives.keys()) != {"A", "B", "C", "D", "E"}:
            raise QuestionReviewRejected("Questão rejeitada: alternativas devem ser A, B, C, D e E.")

        if correct_answer not in ["A", "B", "C", "D", "E"]:
            raise QuestionReviewRejected("Questão rejeitada: gabarito inválido.")

        if not alternatives.get(correct_answer):
            raise QuestionReviewRejected("Questão rejeitada: alternativa correta vazia.")

        if any(not str(value).strip() for value in alternatives.values()):
            raise QuestionReviewRejected("Questão rejeitada: uma ou mais alternativas estão vazias.")

        normalized_values = [str(value).strip().lower() for value in alternatives.values()]
        if len(set(normalized_values)) != 5:
            raise QuestionReviewRejected("Questão rejeitada: existem alternativas repetidas.")

        if not question_data.get("explanation"):
            raise QuestionReviewRejected("Questão rejeitada: explicação vazia.")

    def _build_review_prompt(
        self,
        question_data: dict[str, Any],
        subject_name: str,
        theme_name: str | None,
        difficulty: str,
    ) -> str:
        theme_text = theme_name or "Livre"

        return f"""
Você é uma banca verificadora de consistência de questões do Vestibular Fatec.

Sua tarefa NÃO é julgar se a questão está bonita, sofisticada, fácil demais ou difícil demais.
Sua tarefa é apenas verificar se a questão está correta e consistente.

Disciplina solicitada: {subject_name}
Tema solicitado: {theme_text}
Dificuldade solicitada: {difficulty}

Avalie obrigatoriamente:

1. Resolva a questão gerada.
2. Identifique qual alternativa é realmente correta.
3. Verifique se a alternativa correta encontrada está entre A, B, C, D e E.
4. Verifique se existe apenas uma alternativa correta.
5. Compare a alternativa correta encontrada com o campo "correct_answer".
6. Verifique se a explicação confirma o mesmo gabarito.
7. Verifique se não há contradição entre enunciado, alternativas, gabarito e explicação.
8. Informe se o tema/disciplina estão alinhados, mas só reprove se estiver claramente fora da disciplina ou do tema.

IMPORTANTE:
- NÃO reprove a questão por ser fácil demais.
- NÃO reprove a questão por ser difícil demais.
- NÃO reprove apenas por incompatibilidade de dificuldade.
- NÃO use a dificuldade como critério de reprovação.
- O campo "difficulty_alignment" é apenas informativo.
- O campo "score" é apenas informativo.
- Se a questão estiver correta, tiver uma única alternativa correta e o gabarito bater com a explicação, marque "valid": true.

Reprove somente se ocorrer pelo menos um destes problemas reais:
- A resposta correta calculada/identificada não está nas alternativas.
- O campo "correct_answer" aponta para uma alternativa errada.
- A explicação contradiz o gabarito.
- Há mais de uma alternativa correta.
- Não há nenhuma alternativa correta.
- O enunciado é impossível de resolver com as informações fornecidas.
- A questão pertence claramente a outra disciplina ou está claramente fora do tema.

Retorne somente JSON válido no schema solicitado.

Questão para revisar:
{json.dumps(question_data, ensure_ascii=False)}
"""

    def review_question(
        self,
        question_data: dict[str, Any],
        subject_name: str,
        theme_name: str | None,
        difficulty: str,
    ) -> dict[str, Any]:
        self._validate_basic_structure(question_data)

        if not self.client:
            return {
                "valid": True,
                "score": 10,
                "checked_correct_answer": str(question_data.get("correct_answer", "")).upper(),
                "checked_correct_value": "",
                "theme_alignment": "aligned",
                "difficulty_alignment": "adequate",
                "has_single_correct_option": True,
                "errors": [],
                "reason": "Validação simulada em ambiente sem OPENAI_API_KEY.",
            }

        prompt = self._build_review_prompt(
            question_data=question_data,
            subject_name=subject_name,
            theme_name=theme_name,
            difficulty=difficulty,
        )

        try:
            response = self.client.responses.create(
                model=self.model,
                input=prompt,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "question_review",
                        "schema": self.REVIEW_SCHEMA,
                        "strict": True,
                    }
                },
            )
        except Exception:
            response = self.client.responses.create(
                model=self.model,
                input=prompt,
            )

        review = self._extract_json(getattr(response, "output_text", ""))

        return review

    def assert_approved(
        self,
        question_data: dict[str, Any],
        review: dict[str, Any],
    ) -> None:
        """
        Aprovação focada em consistência objetiva.

        A banca pode indicar score baixo ou difficulty_alignment='too_easy',
        mas isso NÃO reprova a questão. A reprovação acontece apenas quando:
        - o gabarito informado não bate com a alternativa correta identificada;
        - a banca não consegue identificar uma alternativa correta;
        - há mais de uma ou nenhuma alternativa correta;
        - a questão está claramente fora do tema/disciplina.
        """
        correct_answer = str(question_data.get("correct_answer", "")).upper().strip()
        checked_correct_answer = str(review.get("checked_correct_answer", "")).upper().strip()
        theme_alignment = str(review.get("theme_alignment", "")).strip()

        if correct_answer not in ["A", "B", "C", "D", "E"]:
            raise QuestionReviewRejected(
                f"Questão reprovada: gabarito inválido informado pelo gerador: {correct_answer}.",
                review,
            )

        if checked_correct_answer == "UNKNOWN":
            raise QuestionReviewRejected(
                "Questão reprovada: a banca não conseguiu identificar a alternativa correta.",
                review,
            )

        if checked_correct_answer not in ["A", "B", "C", "D", "E"]:
            raise QuestionReviewRejected(
                f"Questão reprovada: alternativa correta identificada pela banca é inválida: {checked_correct_answer}.",
                review,
            )

        if not review.get("has_single_correct_option"):
            raise QuestionReviewRejected(
                "Questão reprovada: a banca identificou que não há exatamente uma alternativa correta.",
                review,
            )

        if checked_correct_answer != correct_answer:
            raise QuestionReviewRejected(
                f"Questão reprovada: gabarito informado é {correct_answer}, "
                f"mas a banca identificou {checked_correct_answer}.",
                review,
            )

        if theme_alignment == "not_aligned":
            raise QuestionReviewRejected(
                "Questão reprovada: a banca identificou que a questão está fora do tema/disciplina.",
                review,
            )

        # Não reprovar por:
        # - review.valid == False quando o único problema for dificuldade;
        # - score baixo;
        # - difficulty_alignment too_easy/too_hard.
        return
