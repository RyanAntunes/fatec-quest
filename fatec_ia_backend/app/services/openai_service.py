from openai import OpenAI
from app.core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)


QUESTION_SCHEMA = {
    "type": "object",
    "properties": {
        "statement": {"type": "string"},
        "alternatives": {
            "type": "object",
            "properties": {
                "A": {"type": "string"},
                "B": {"type": "string"},
                "C": {"type": "string"},
                "D": {"type": "string"},
                "E": {"type": "string"},
            },
            "required": ["A", "B", "C", "D", "E"],
            "additionalProperties": False,
        },
        "correct_answer": {
            "type": "string",
            "enum": ["A", "B", "C", "D", "E"]
        },
        "explanation": {"type": "string"},
    },
    "required": ["statement", "alternatives", "correct_answer", "explanation"],
    "additionalProperties": False,
}


def generate_question(subject: str, theme: str, difficulty: str):
    response = client.responses.create(
        model=settings.OPENAI_MODEL,
        input=f"""
        Gere 1 questão inédita no estilo vestibular FATEC.
        Disciplina: {subject}
        Tema: {theme}
        Dificuldade: {difficulty}
        """,
        text={
            "format": {
                "type": "json_schema",
                "name": "question_output",
                "schema": QUESTION_SCHEMA,
            }
        },
    )

    return response.output_text