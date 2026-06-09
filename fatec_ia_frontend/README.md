# FATEC Quest IA - Frontend

Frontend em React + Vite + Tailwind CSS para o projeto de geração automática de questões da FATEC.

## Stack
- React
- Vite
- Tailwind CSS v4
- React Router
- Axios
- Recharts
- Lucide React

## Como rodar

```bash
cp .env.example .env
npm install
npm run dev
```

## Variáveis de ambiente

```env
VITE_API_URL=http://localhost:8000
```

## Endpoints esperados no backend

- `POST /auth/login`
- `POST /auth/register`
- `GET /users/me`
- `GET /catalog/subjects`
- `GET /catalog/themes`
- `POST /questions`
- `POST /questions/:id/attempts`
- `GET /reports/me`
- `GET /admin/users`

## Observações

Se o backend usar nomes de campos diferentes, basta ajustar os arquivos dentro de `src/services/`.
