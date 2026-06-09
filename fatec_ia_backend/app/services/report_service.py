from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.attempt import Attempt
from app.models.user import User


class ReportService:
    def __init__(self, db: Session):
        self.db = db

    def get_user_report(self, user: User) -> dict:
        attempts = list(
            self.db.scalars(
                select(Attempt)
                .where(Attempt.user_id == user.id)
                .options(joinedload(Attempt.question))
                .order_by(Attempt.created_at.desc())
            ).all()
        )

        total_attempts = len(attempts)
        total_correct = sum(1 for a in attempts if a.is_correct)
        accuracy = round((total_correct / total_attempts * 100), 2) if total_attempts else 0.0

        grouped: dict[str, dict] = {}

        for attempt in attempts:
            subject_name = (
                attempt.question.subject.name
                if attempt.question and attempt.question.subject
                else 'Sem disciplina'
            )

            if subject_name not in grouped:
                grouped[subject_name] = {
                    'subject': subject_name,
                    'attempts': 0,
                    'correct': 0,
                    'total_time': 0,
                    'time_count': 0,
                }

            grouped[subject_name]['attempts'] += 1
            grouped[subject_name]['correct'] += 1 if attempt.is_correct else 0

            if attempt.response_time_seconds is not None:
                grouped[subject_name]['total_time'] += attempt.response_time_seconds
                grouped[subject_name]['time_count'] += 1

        by_subject = []

        for item in grouped.values():
            subject_accuracy = (
                round((item['correct'] / item['attempts']) * 100, 2)
                if item['attempts']
                else 0
            )

            by_subject.append({
                'subject': item['subject'],
                'attempts': item['attempts'],
                'correct': item['correct'],
                'accuracy': subject_accuracy,
                'accuracy_percentage': subject_accuracy,
            })

        subjects_studied = len(grouped)

        feedbacks_count = sum(1 for a in attempts if a.generated_feedback)

        avg_seconds = 0
        valid_times = [a.response_time_seconds for a in attempts if a.response_time_seconds is not None]

        if valid_times:
            avg_seconds = round(sum(valid_times) / len(valid_times))

        if avg_seconds >= 60:
            avg_time = f'{round(avg_seconds / 60, 1)} min'
        else:
            avg_time = f'{avg_seconds} s'

        strongest_subject = 'Sem dados'
        weakest_subject = 'Sem dados'

        if by_subject:
            strongest_subject = max(by_subject, key=lambda x: x['accuracy'])['subject']
            weakest_subject = min(by_subject, key=lambda x: x['accuracy'])['subject']

        last_activity = attempts[0].created_at.strftime('%d/%m/%Y %H:%M') if attempts else 'Sem histórico'

        best_streak = 0
        current_streak = 0

        for attempt in reversed(attempts):
            if attempt.is_correct:
                current_streak += 1
                best_streak = max(best_streak, current_streak)
            else:
                current_streak = 0

        if total_attempts == 0:
            summary = (
                'Assim que o aluno começar a responder questões, este card pode mostrar tendências '
                'de desempenho, dificuldades recorrentes e recomendações por disciplina.'
            )
        else:
            summary = (
                f'Você respondeu {total_attempts} questão(ões), com taxa geral de acerto de {accuracy}%. '
                f'Sua melhor disciplina até o momento é {strongest_subject}. '
                f'Continue praticando para melhorar o desempenho em {weakest_subject}.'
            )

        recent_feedback = [
            {
                'attempt_id': a.id,
                'question_id': a.question_id,
                'is_correct': a.is_correct,
                'feedback': a.generated_feedback,
            }
            for a in attempts[:10]
        ]

        return {
            'total_attempts': total_attempts,
            'total_correct': total_correct,

            # nomes antigos mantidos
            'accuracy_percentage': accuracy,
            'by_subject': by_subject,
            'recent_feedback': recent_feedback,

            # nomes que o frontend espera
            'accuracy': accuracy,
            'subjects_studied': subjects_studied,
            'study_recommendations': feedbacks_count,
            'summary': summary,
            'weakest_subject': weakest_subject,
            'strongest_subject': strongest_subject,
            'last_activity': last_activity,
            'simulations': total_attempts,
            'best_streak': best_streak,
            'avg_time': avg_time,
        }