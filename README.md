# 🌊 WebRipple

<p align="center">
  <img src="frontend/src/public/logo.png" alt="WebRipple" width="180">
</p>

![Python](https://img.shields.io/badge/Python-3.15.2-3776AB?style=for-the-badge&logo=python&logoColor=white)
![MaxAPI](https://img.shields.io/badge/MaxAPI-168DE2?style=for-the-badge&logo=messenger&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=20232A)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-19-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-00A98F?style=for-the-badge&logo=alembic&logoColor=white)
![Taskiq](https://img.shields.io/badge/Taskiq-00ADD8?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Poetry](https://img.shields.io/badge/Poetry-60A5FA?style=for-the-badge&logo=poetry&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-FCC21B?style=for-the-badge&logo=ruff&logoColor=black)
![Mypy](https://img.shields.io/badge/mypy-checked-1f425f?style=for-the-badge)

## 📌 Описание

**WebRipple** - бот и мини-приложение для платформы MAX, которое следит за изменениями на сайтах и сообщает о них пользователю.

Создайте монитор для нужной страницы и задайте частоту проверки. Когда содержимое страницы изменится, WebRipple отправит уведомление прямо в MAX.

Проект подходит для отслеживания цен, расписаний, результатов олимпиад, новостей и других изменений на HTML-сайтах.

## 📊 Качество

🧪 **Автотесты:** 46 тестов

📈 **Покрытие кода:** 87%

🛠 **Качество кода:** линтинг Ruff и статическая типизация Mypy

## 🎯 Возможности

- 🌐 Мониторинг изменений на HTML-сайтах
- ➕ Создание и удаление мониторов
- ✏️ Редактирование имени, ссылки и интервала проверки
- ⏱️ Частота проверок от 5 минут до 1 недели
- 🔔 Уведомления об изменениях через MAX
- 📱 Управление мониторами в мини-приложении MAX
- 🧾 История наблюдений и состояние проверок
- ♻️ Надёжная отправка событий через очередь outbox

## 🧠 Архитектура

Проект состоит из нескольких сервисов:

- **MAX-бот** принимает запуск пользователя и отправляет уведомления
- **React-мини-приложение** позволяет создавать и редактировать мониторы
- **FastAPI-бэкенд** предоставляет REST API и проверяет данные пользователя
- **Taskiq-worker** выполняет проверку сайтов по расписанию
- **Taskiq-scheduler** запускает планировщик проверок
- **PostgreSQL** хранит пользователей, мониторы, правила и историю наблюдений
- **Redis** используется брокером задач и планировщиком Taskiq
- **Alembic** управляет миграциями базы данных

```text
MAX Mini App ──► FastAPI ──► PostgreSQL
                    │
                    └────► Redis
                              │
Taskiq scheduler ─────────► Taskiq worker ──► HTML provider
                              │
                              └──────────► Outbox ──► MAX Bot
```

## 📋 Требования

- Docker
- Docker Compose
- Токен бота платформы MAX
- Python 3.15.2 и Poetry для локальной разработки без Docker
- Node.js для локальной разработки фронтенда

## 🚀 Запуск проекта

Клонируйте репозиторий:

```bash
git clone https://github.com/ksredkin/webripple.git
cd webripple
```

Создайте файл окружения:

```bash
cp .env.example .env
```

Укажите токен MAX-бота и при необходимости измените параметры базы данных:

```env
MAX_TOKEN="abcde-12345-fghij"
API_PORT=8000

DATABASE_NAME="webripple-db"
DATABASE_USER="postgres"
DATABASE_PASSWORD="123"
DATABASE_PORT=5432

REDIS_PORT=6379
```

Запустите все сервисы:

```bash
docker compose up --build
```

После запуска будут доступны:

- **Mini App / Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000

При первом запуске контейнер миграций автоматически применит миграции Alembic.

## ⚙️ Переменные окружения

| Переменная | Назначение |
|---|---|
| `MAX_TOKEN` | Токен бота платформы MAX |
| `API_PORT` | Порт FastAPI-бэкенда |
| `DATABASE_NAME` | Имя базы PostgreSQL |
| `DATABASE_USER` | Пользователь PostgreSQL |
| `DATABASE_PASSWORD` | Пароль PostgreSQL |
| `DATABASE_PORT` | Порт PostgreSQL |
| `REDIS_PORT` | Порт Redis |
| `TASKIQ_WORKERS` | Количество воркеров Taskiq |
| `TASKIQ_MAX_ASYNC_TASKS` | Максимальное число асинхронных задач воркера |

## 🧪 Проверки

Запуск тестов:

```bash
poetry run pytest
```

Отчёт о покрытии:

```bash
poetry run coverage run -m pytest
poetry run coverage report
```

Линтинг и проверка типов:

```bash
poetry run ruff check .
poetry run mypy src tests
```

Проверка фронтенда:

```bash
cd frontend
npm run lint
npm run build
```

## 🗂 Структура проекта

```text
src/
├── bot/       # MAX-бот и отправка уведомлений
├── backend/   # FastAPI API, сервисы и репозитории
├── common/    # Настройки, БД, Redis и общие модели
└── worker/    # Taskiq-задачи и провайдеры сайтов
frontend/      # React мини-приложение
tests/         # Автотесты
alembic/       # Миграции базы данных
```

## ⭐ Примечание

Проект создан как практическая система для отслеживания изменений веб-страниц и уведомления пользователей через MAX.

Если проект оказался полезным - буду рад ⭐ на GitHub! 🚀
