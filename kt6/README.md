# Project Tracker API (КТ6)

Публичный адрес: **ВСТАВЬТЕ_АДРЕС_ПОСЛЕ_ДЕПЛОЯ** (документация: `<адрес>/docs`)

FastAPI + PostgreSQL + Alembic + JWT/RBAC + Celery + Docker + GitHub Actions.

## Запуск
    docker compose up --build
Swagger: http://localhost:8000/docs

## Тесты
    pip install -r requirements.txt
    pytest -v

## Модули
- `auth` — регистрация (bcrypt), вход OAuth2 + JWT, rate limit 5/мин на /auth/login. Первый пользователь = admin.
- `projects` — CRUD проектов; DELETE только admin (RBAC).
- `todos` — задачи проекта (связь 1-ко-многим); при создании запускается Celery-задача уведомления.

## Деплой на Railway
1. Залить репозиторий на GitHub.
2. Railway → New Project → Deploy from GitHub repo (Dockerfile подхватится сам).
3. Add PostgreSQL и Redis; в Variables веб-сервиса: DATABASE_URL, REDIS_URL (ссылки на плагины), SECRET_KEY, CORS_ORIGINS.
4. Для воркера — второй сервис из того же репо со Start Command: `celery -A app.celery_app.celery worker --loglevel=info`.
5. Settings → Networking → Generate Domain — это публичный адрес.

## 
https://sixkt-python.onrender.com/docs
https://sixkt-python.onrender.com/health
