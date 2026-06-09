from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.question import Question
from app.models.subject import Subject, Theme
from app.models.attempt import Attempt
from app.models.user import User
from app.schemas.question import QuestionGenerateRequest, AttemptCreate
from app.services.ai_service import AIService
from app.services.ai_review_service import AIReviewService, QuestionReviewRejected
from app.core.config import settings


VALID_LETTERS = {"A", "B", "C", "D", "E"}


class QuestionService:
    def __init__(self, db: Session):
        self.db = db
        self.ai_service = AIService()
        self.ai_review_service = AIReviewService()

    def _print_generation_error(
        self,
        subject_name: str,
        theme_name: str | None,
        difficulty: str,
        last_error: Exception | None,
        rejected_reviews: list[dict],
    ) -> None:
        error_text = str(last_error) if last_error else 'Erro desconhecido.'

        print('\n================ ERRO AO GERAR QUESTÃO ================')
        print(f'Disciplina: {subject_name}')
        print(f'Tema: {theme_name}')
        print(f'Dificuldade: {difficulty}')
        print(f'Último erro: {error_text}')

        if rejected_reviews:
            print('Reviews rejeitadas pela banca avaliadora:')
            for index, review in enumerate(rejected_reviews, start=1):
                print(f'Tentativa {index}: {review}')

        print('========================================================\n')

    def _build_user_error_message(
        self,
        max_attempts: int,
        last_error: Exception | None,
        rejected_reviews: list[dict],
    ) -> str:
        base_message = (
            'Não foi possível gerar uma questão aprovada pela banca avaliadora '
            f'após {max_attempts} tentativa(s). Tente novamente.'
        )

        if not last_error:
            return base_message

        technical_reason = str(last_error)

        if rejected_reviews:
            last_review = rejected_reviews[-1]
            review_reason = last_review.get('reason')
            review_errors = last_review.get('errors') or []

            if review_reason:
                technical_reason = review_reason

            if review_errors:
                technical_reason = f'{technical_reason} Erros: {"; ".join(review_errors)}'

        return f'{base_message} Motivo técnico: {technical_reason}'

    def _normalize_letter(self, value: str | None) -> str:
        return str(value or '').strip().upper()

    def _replace_correct_letter_in_explanation(self, explanation: str, correct_letter: str) -> str:
        """
        Corrige frases comuns em que a explicação termina apontando para uma letra
        diferente da letra identificada pela banca avaliadora.
        """
        import re

        if not explanation:
            return explanation

        patterns = [
            r'(alternativa\s+correta\s+(?:é|seria|deve ser)\s+)[A-E]',
            r'(corresponde\s+à\s+alternativa\s+)[A-E]',
            r'(corresponde\s+a\s+alternativa\s+)[A-E]',
            r'(gabarito\s+(?:é|seria)\s+)[A-E]',
            r'(opção\s+correta\s+(?:é|seria)\s+)[A-E]',
        ]

        corrected = explanation

        for pattern in patterns:
            corrected = re.sub(
                pattern,
                lambda match: f'{match.group(1)}{correct_letter}',
                corrected,
                flags=re.IGNORECASE,
            )

        return corrected

    def _review_can_be_accepted(self, ai_data: dict, review: dict) -> bool:
        """
        A banca deve funcionar como verificador de consistência, não como professor
        julgando se a questão está fácil/difícil.

        Aceitamos a questão quando:
        - a banca conseguiu identificar uma alternativa correta;
        - existe somente uma alternativa correta;
        - a questão não está completamente fora do tema/disciplina;
        - a alternativa identificada pela banca existe no conjunto A-E.

        Não bloqueamos por:
        - score baixo;
        - difficulty_alignment = too_easy/too_hard;
        - valid = false quando o motivo for apenas dificuldade ou gabarito corrigível.
        """
        checked = self._normalize_letter(review.get('checked_correct_answer'))
        theme_alignment = review.get('theme_alignment')
        has_single_correct_option = bool(review.get('has_single_correct_option'))

        if checked not in VALID_LETTERS:
            return False

        if not has_single_correct_option:
            return False

        if theme_alignment == 'not_aligned':
            return False

        alternatives = ai_data.get('alternatives', {})
        if checked not in alternatives:
            return False

        return True

    def _apply_review_correction(self, ai_data: dict, review: dict) -> dict:
        """
        Se a banca resolveu a questão e encontrou a alternativa correta, usamos essa
        letra como fonte de verdade. Isso evita descartar questões boas apenas porque
        a IA geradora marcou a letra errada no campo correct_answer.
        """
        checked = self._normalize_letter(review.get('checked_correct_answer'))
        original = self._normalize_letter(ai_data.get('correct_answer'))

        if checked in VALID_LETTERS:
            ai_data['correct_answer'] = checked

            if original != checked:
                print('\n================ GABARITO CORRIGIDO ================')
                print(f'Gabarito gerado originalmente: {original}')
                print(f'Gabarito identificado pela banca: {checked}')
                print('====================================================\n')

                ai_data['explanation'] = self._replace_correct_letter_in_explanation(
                    str(ai_data.get('explanation', '')),
                    checked,
                )

        return ai_data

    def _save_question(
        self,
        subject: Subject,
        theme: Theme | None,
        payload: QuestionGenerateRequest,
        ai_data: dict,
    ) -> Question:
        question = Question(
            subject_id=subject.id,
            theme_id=theme.id if theme else None,
            difficulty=payload.difficulty,
            statement=ai_data['statement'],
            alternatives=ai_data['alternatives'],
            correct_answer=ai_data['correct_answer'],
            explanation=ai_data['explanation'],
            source='ai',
        )

        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)

        print('\n================ QUESTÃO APROVADA ================')
        print(f'ID da questão: {question.id}')
        print(f'Gabarito: {question.correct_answer}')
        print('==================================================\n')

        return question

    def generate_question(self, payload: QuestionGenerateRequest) -> Question:
        subject = self.db.get(Subject, payload.subject_id)
        if not subject:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Disciplina não encontrada.',
            )

        theme = self.db.get(Theme, payload.theme_id) if payload.theme_id else None
        theme_name = theme.name if theme else None

        max_attempts = getattr(settings, 'question_max_generation_attempts', 3)
        last_error = None
        rejected_reviews = []

        for attempt_number in range(1, max_attempts + 1):
            try:
                print('\n================ GERANDO QUESTÃO ================')
                print(f'Tentativa: {attempt_number}/{max_attempts}')
                print(f'Disciplina: {subject.name}')
                print(f'Tema: {theme_name}')
                print(f'Dificuldade: {payload.difficulty}')
                print('=================================================\n')

                ai_data = self.ai_service.generate_question_payload(
                    subject.name,
                    theme_name,
                    payload.difficulty,
                )

                review = self.ai_review_service.review_question(
                    question_data=ai_data,
                    subject_name=subject.name,
                    theme_name=theme_name,
                    difficulty=payload.difficulty,
                )

                print('\n================ REVIEW DA BANCA ================')
                print(review)
                print('=================================================\n')

                if self._review_can_be_accepted(ai_data, review):
                    ai_data = self._apply_review_correction(ai_data, review)
                    return self._save_question(subject, theme, payload, ai_data)

                self.ai_review_service.assert_approved(ai_data, review)

                return self._save_question(subject, theme, payload, ai_data)

            except QuestionReviewRejected as exc:
                last_error = exc
                rejected_reviews.append(exc.review)

                print('\nQuestão reprovada pela banca avaliadora:')
                print(str(exc))
                print(exc.review)

                continue

            except Exception as exc:
                last_error = exc

                print('\nErro técnico ao gerar/revisar questão:')
                print(type(exc).__name__)
                print(str(exc))

                continue

        self._print_generation_error(
            subject_name=subject.name,
            theme_name=theme_name,
            difficulty=payload.difficulty,
            last_error=last_error,
            rejected_reviews=rejected_reviews,
        )

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=self._build_user_error_message(
                max_attempts=max_attempts,
                last_error=last_error,
                rejected_reviews=rejected_reviews,
            ),
        ) from last_error

    def list_questions(self) -> list[Question]:
        return list(self.db.scalars(select(Question).order_by(Question.created_at.desc())).all())

    def submit_attempt(self, user: User, payload: AttemptCreate) -> Attempt:
        """
        Envio de resposta otimizado.

        Antes chamava IA para gerar feedback, o que deixava o botão "Responder questão"
        lento. Agora a resposta é validada localmente com base no gabarito já salvo,
        então o retorno deve ser praticamente instantâneo.
        """
        question = self.db.get(Question, payload.question_id)
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Questão não encontrada.',
            )

        selected = payload.selected_answer.upper()
        correct = question.correct_answer.upper()
        is_correct = selected == correct

        if is_correct:
            feedback = (
                f'Resposta correta. Você marcou {selected}, que corresponde ao gabarito. '
                f'Explicação: {question.explanation}'
            )
        else:
            feedback = (
                f'Resposta incorreta. Você marcou {selected}, mas a alternativa correta é {correct}. '
                f'Explicação: {question.explanation}'
            )

        attempt = Attempt(
            user_id=user.id,
            question_id=question.id,
            selected_answer=selected,
            is_correct=is_correct,
            response_time_seconds=payload.response_time_seconds,
            generated_feedback=feedback,
        )

        self.db.add(attempt)
        self.db.commit()
        self.db.refresh(attempt)

        return attempt
