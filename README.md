# Doc Manager

Проект на Django, созданный генератором `cdp.pyz`.

## Быстрый старт

```bash
# Windows
env\Scripts\activate
# Linux / macOS
source env/bin/activate

cd src
python manage.py runserver
```

Сайт: <http://127.0.0.1:8000/>, админ-панель: <http://127.0.0.1:8000/admin/>.

## Что внутри

- Django с настройками в `src/doc_manager/settings.py`;
- кастомная модель пользователя `users.Profile` с входом по e-mail;
- регистрация с подтверждением почты и капчей;
- профиль, аватар, сброс пароля, список пользователей для суперпользователя;
- лендинг на главной странице;
- Bootstrap 5, Bootstrap Icons, HTMX и шрифты лежат локально в `static/`;
- стили собираются из SCSS в `src/static/css/main.css`.

## Графики

Chart.js лежит локально в `src/static/chartjs/chart.umd.min.js` и подключён
в `templates/layout/base.html`. На главной странице есть раздел
«Скорость запуска» с диаграммой: шапка меню «Стек технологий» ведёт на
якорь `#chartjs`.

Данные и настройки графика — в `src/static/js/chartjs-init.js`,
стили раздела — в `src/static/css/chartjs.css`. Сетевые запросы
к CDN не выполняются.

## API

- `GET /api/health/` — проверка доступности, без авторизации;
- `GET /api/me/` — профиль текущего пользователя, требуется вход.

Оба эндпоинта возвращают JSON. Стили ответа задаются в `REST_FRAMEWORK`
в настройках.

## Тесты

```bash
cd src
python manage.py test
```

Проверяются главная страница, вход, регистрация, профиль
и эндпоинты API.

## Линтер

```bash
python -m pip install ruff
ruff check .
ruff format .
```

Правила лежат в `ruff.toml` в корне проекта.

## Настройки

Параметры окружения читаются из `src/.env` (создан генератором):

- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`;
- `DATABASE_NAME` для SQLite или блок `DB_*` для PostgreSQL;
- `SITE_NAME`, `SITE_DESCRIPTION`;
- `EMAIL_*` для отправки писем.

В режиме отладки письма печатаются в консоль. Для production укажите
SMTP-параметры и `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`.

## Структура

```text
src/
├── manage.py
├── doc_manager/    # настройки и маршруты
├── common/              # утилиты
├── users/               # пользователи и авторизация
├── home/                # главная страница
├── api/                 # REST API
├── templates/           # общие шаблоны
├── static/              # CSS, JS, шрифты, изображения
├── locale/              # переводы
└── media/               # загруженные файлы
```

## Полезные команды

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic
```
