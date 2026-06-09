# FATEC IA Backend

Backend completo base para o projeto **Sistema Web com Inteligência Artificial para Geração Automática de Questões do Vestibular da FATEC**.

## Stack
- FastAPI
- SQLAlchemy 2
- PostgreSQL
- JWT Authentication
- OpenAI API

## Funcionalidades incluídas
- Cadastro de usuário
- Login com JWT
- Recuperação básica de senha (estrutura pronta para token por e-mail)
- Gestão de disciplinas e temas
- Geração de questões com IA
- Registro de tentativas
- Feedback automatizado
- Relatório de desempenho
- Rotas administrativas

## Estrutura
```text
app/
├── api/v1/endpoints/
├── core/
├── db/
├── models/
├── schemas/
├── services/
└── utils/
```

## Como rodar
1. Crie o banco PostgreSQL `fatec_ia`
2. Copie `.env.example` para `.env`
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Rode a API:
   ```bash
   uvicorn app.main:app --reload
   ```

## Docs automáticas
- Swagger: `/docs`
- ReDoc: `/redoc`

## Observações
- O envio real de e-mail de confirmação/reset foi deixado desacoplado em `services/email_service.py`.
- A integração com IA já está estruturada para gerar **JSON validado**, reduzindo respostas inconsistentes.
- Para produção, vale adicionar Alembic, Redis e fila assíncrona.
