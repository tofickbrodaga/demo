# 0. Перейти в папку работы
cd /path/to/project

# 1. Создать проект (если еще нет)
uv init .
uv add django pillow psycopg2-binary

# 2. Поднять виртуальное окружение и зависимости
uv venv
source .venv/bin/activate
uv sync

# 3. Создать Django-проект и приложение
uv run django-admin startproject config .
uv run python manage.py startapp core

# 4. Сделать первичные миграции
uv run python manage.py makemigrations
uv run python manage.py migrate

# 5. После написания моделей/логики снова миграции
uv run python manage.py makemigrations
uv run python manage.py migrate

# 6. Импорт данных из CSV
uv run python manage.py import_data

# 7. Проверка конфигурации
uv run python manage.py check

# 8. (опционально) создать админа
uv run python manage.py createsuperuser

# 9. Запуск сервера
uv run python manage.py runserver