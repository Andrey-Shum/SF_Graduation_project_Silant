# Силант — сервис учёта вилочных погрузчиков

Дипломный проект на Django 5.2. Приложения проекта:

- `machines` — машины;
- `maintenance` — техническое обслуживание;
- `claims` — рекламации;
- `accounts` — пользователи;
- `references` — справочники.

## Запуск проекта локально

1. Создать виртуальное окружение и установить зависимости:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Скопировать `.env.example` в `.env` и при необходимости изменить настройки.

3. Применить миграции и запустить сервер разработки:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

4. Открыть в браузере: http://127.0.0.1:8000/

База данных для локальной разработки — SQLite (`db.sqlite3`).
Язык интерфейса — русский (`ru-ru`), часовой пояс — `Europe/Moscow`.
