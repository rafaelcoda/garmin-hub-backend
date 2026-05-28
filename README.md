# Garmin Hub — Backend

FastAPI + garth. Autentica no Garmin Connect com email/senha e serve dados via REST.

## Endpoints

| Método | Path | Descrição |
|--------|------|-----------|
| GET | `/health` | Status da API |
| GET | `/api/profile` | Perfil do usuário |
| GET | `/api/summary` | Resumo do dia (todas métricas) |
| GET | `/api/dailies` | Resumo diário (passos, calorias, FC) |
| GET | `/api/activities` | Lista de atividades |
| GET | `/api/activities/{id}` | Detalhe de atividade |
| GET | `/api/sleep` | Dados de sono |
| GET | `/api/hrv` | HRV noturno |
| GET | `/api/heart-rate` | FC ao longo do dia |
| GET | `/api/body-battery` | Body Battery |
| GET | `/api/stress` | Stress diário |
| GET | `/api/body-composition` | Composição corporal |

## Parâmetros

Todos os endpoints aceitam `start` e `end` (formato `YYYY-MM-DD`) ou `days` (padrão varia por endpoint).

## Deploy no Railway

1. Crie conta em [railway.app](https://railway.app)
2. New Project → Deploy from GitHub repo → selecione `garmin-hub-backend`
3. Adicione as variáveis de ambiente:
   - `GARMIN_EMAIL`
   - `GARMIN_PASSWORD`
   - `FRONTEND_URL` (URL do Netlify)
4. Railway detecta o `Procfile` e faz deploy automaticamente

## Desenvolvimento local

```bash
pip install -r requirements.txt
cp .env.example .env
# edite .env com suas credenciais
uvicorn main:app --reload
# → http://localhost:8000
# → docs em http://localhost:8000/docs
```
