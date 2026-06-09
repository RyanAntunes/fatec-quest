from app.db.base import Base
from app.db.session import engine
import app.models.user
import app.models.subject
import app.models.question
import app.models.attempt


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == '__main__':
    init_db()
    print('Banco inicializado com sucesso.')