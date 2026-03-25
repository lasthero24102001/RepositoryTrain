# 🚂 Project: RepositoryTrain (Advanced Data Access Layer)

Специализированный проект по проектированию высокопроизводительного слоя доступа к данным. Фокус на паттерне **Repository**, минимизации задержек БД и безопасном управлении транзакциями.

## 🏗 Ключевые архитектурные решения

### 🔹 Pattern: Repository & Unit of Work
- Изоляция бизнес-логики от деталей реализации ORM.
- Единая точка входа для работы с сущностями, что упрощает мокирование при тестировании.
- **Автоматические транзакции:** Реализовано управление контекстом сессии (Session Management), исключающее утечки соединений.

### 🚀 SQL Performance Tuning
- **Advanced Fetching:** Глубокая настройка стратегий загрузки `selectinload` (для коллекций) и `joinedload` (для связей 1-к-1) для решения проблемы **N+1**.
- **Indexing Strategy:** Оптимизация поиска через составные индексы, спроектированные под конкретные бизнес-сценарии.
- **Alembic Versioning:** Строгий контроль версий схемы БД с поддержкой миграций в обе стороны (upgrade/downgrade).

### 🛠 Инфраструктура и DevOps
- **Redis Integration:** Слой кеширования для снижения нагрузки на PostgreSQL при чтении горячих данных.
- **Docker Orchestration:** Полный цикл развертывания через контейнеры для идентичности сред разработки и продакшена.

## ⚙️ Технологический стек
- **Runtime:** Python 3.10+ (Asyncio)
- **Database:** PostgreSQL + SQLAlchemy 2.0
- **Cache:** Redis
- **Migrations:** Alembic
- **Deployment:** Docker & Docker Compose

---

## 🚦 Инструкция по развертыванию

### 📦 Быстрый старт (Full Docker Stack)
Система поднимет API, базу данных и Redis в единой сети.
```bash
git clone https://github.com/lasthero24102001/HardSkills
cd Repository
pip install -r requirements.txt
docker-compose up --build
uvicorn main:app --reload
