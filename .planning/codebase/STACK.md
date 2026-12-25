# Технологический стек

**Дата анализа:** 2026-12-25

## Языки

**Основной:**
- Python 3.13.5 — весь серверный код; версия зафиксирована виртуальным окружением `env/pyvenv.cfg` (`version = 3.13.5`, базовый интерпретатор `C:\Python313`)
- Python-код размещён только в `src/`; сторонних языков в серверной части нет

**Вспомогательные (frontend, без сборщика):**
- SCSS — исходники стилей: `src/static/css/main.scss`, `src/static/css/admin.scss`, партиалы в `src/static/css/abstracts/`, `base/`, `components/`, `layout/`, а также вендорные `src/static/bootstrap/scss/`
- JavaScript (vanilla ES6, без фреймворка) — `src/static/js/script.js`, `src/static/js/chartjs-init.js`, `src/static/js/admin.js`
- HTML-шаблоны Django (`DjangoTemplates`) — `src/templates/`, `src/home/templates/`, `src/users/templates/`

## Runtime

**Окружение:**
- CPython 3.13.5 в venv-каталоге `env/` (Windows: `env\Scripts\activate`, см. `README.md`)
- Точка входа: `src/manage.py` (`DJANGO_SETTINGS_MODULE=doc_manager.settings` по умолчанию)
- WSGI-приложение: `src/doc_manager/wsgi.py` (`doc_manager.wsgi.application`)
- ASGI-приложение: `src/doc_manager/asgi.py`

**Менеджер пакетов:**
- `pip` (25.1.1 в окружении), зависимости описаны в `requirements.txt`
- Lockfile отсутствует; вместо него — жёсткие пины версий (`Django==5.2.20` и т.д.)

## Фреймворки

**Ядро:**
- Django 5.2.20 — ORM, маршрутизация, шаблоны, админка, аутентификация (`src/doc_manager/settings.py`)

**API:**
- djangorestframework 3.18.3 — APIView-эндпоинты `src/api/views.py`, сериализатор `src/api/serializers.py`; глобальные настройки в блоке `REST_FRAMEWORK` (`src/doc_manager/settings.py:205`)

**Формы и шаблоны:**
- django-bootstrap5 26.4 — рендеринг форм Bootstrap-разметкой; кастомная настройка `BOOTSTRAP5` указывает на локальный JS (`src/doc_manager/settings.py:187`)
- django-widget-tweaks 1.6.0 — тонкая настройка виджетов в шаблонах
- django-htmx 1.29.0 — `HtmxMiddleware` (`src/doc_manager/settings.py:89`), определение HTMX-запросов во вьюхах

**Безопасность форм:**
- django-simple-captcha 0.8.0 — капча в регистрации (`src/users/forms.py:72`), маршруты `captcha/` (`src/doc_manager/urls.py:17`), настройки `CAPTCHA_*` (`src/doc_manager/settings.py:193`)
- Транзитивная зависимость django-ranged-response 0.2.0 (аудио-капча)

**Тестирование:**
- `django.test.TestCase` — стандартный тест-раннер Django, файлы `src/users/tests.py`, `src/users/tests_hardening.py`, `src/api/tests.py`, `src/home/tests.py`
- Отдельного `test_settings.py` нет; тесты идут на основных настройках, переменные окружения подставляет CI

**Сборка/разработка:**
- Ruff — линтер и форматтер, конфигурация `ruff.toml` (`target-version = "py311"`, `line-length = 88`, `quote-style = 'single'`)
- Сборщика SCSS в репозитории нет: компиляция `main.scss` → `main.css` выполняется внешним инструментом, результат (`src/static/css/main.css`, ~292 КБ) закоммичен

## Ключевые зависимости

**Критические:**
- Django 5.2.20 — весь серверный слой
- Pillow 13.0.0 — обработка аватаров (`FileUtils.resize_and_crop_image` в `src/common/utils/files.py:95`), обязательна для `ImageField` и django-simple-captcha
- python-dotenv 1.2.4 — загрузка `src/.env` при старте (`src/doc_manager/settings.py:18`); без `SECRET_KEY` проект падает с `ImproperlyConfigured`
- djangorestframework 3.18.3 — `/api/health/`, `/api/me/`

**Инфраструктурные / утилитарные:**
- pytils 0.4.4 — транслитерация имён файлов и slug'ов (`src/common/utils/files.py`, `src/common/utils/text.py`)
- typus 0.2.2 — русская типографика шаблонов (`src/common/typography.py`, `tools/typograph.py`)
- asgiref 3.14.0, sqlparse 0.6.1, tzdata 2026.6 — транзитивные зависимости Django (устанавливаются автоматически)

## Конфигурация

**Окружение:**
- Все параметры читаются из переменных окружения через `os.environ`, файл `src/.env` подхватывается `load_dotenv` (`src/doc_manager/settings.py:18`); файл `src/.env` присутствует в рабочей копии, пример — `src/.env.example` (содержимое не анализировалось)
- Обязательные переменные: `SECRET_KEY` (иначе `ImproperlyConfigured`), `DEBUG`, `ALLOWED_HOSTS`
- База данных: `DATABASE_NAME` для SQLite, либо набор `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` для PostgreSQL/иной СУБД (`src/doc_manager/settings.py:117`)
- Почта: `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL` (`src/doc_manager/settings.py:229`)
- Сайт: `SITE_NAME`, `SITE_DESCRIPTION` → контекст-процессор `common.context_processors.site_context` (`src/common/context_processors.py`)
- Безопасность: при `DEBUG=False` и вне `runserver` включаются `SECURE_SSL_REDIRECT`, HSTS на год, secure-cookies (`src/doc_manager/settings.py:39`)

**Сборка/развёртывание:**
- CI — `.github/workflows/ci.yml` (ruff, типографика, проверка миграций, тесты)
- Файлов `Dockerfile`, `docker-compose*`, `Makefile`, `pyproject.toml` нет
- Развёртывание предполагается через WSGI (`src/doc_manager/wsgi.py`) или ASGI (`src/doc_manager/asgi.py`)
- Каталоги артефактов: `STATIC_ROOT = src/staticfiles`, `MEDIA_ROOT = src/media` (`src/doc_manager/settings.py:174`, `:182`)

## Статические ресурсы и frontend

- Bootstrap 5.3.6 — локальные исходники SCSS в `src/static/bootstrap/scss/`, готовый JS `src/static/bootstrap/js/bootstrap.bundle.min.js`; CDN не используется
- Bootstrap Icons — `src/static/bootstrap/icons/bootstrap-icons.css` + локальный шрифт `fonts/bootstrap-icons.woff2`
- HTMX 2.0.4 — `src/static/htmx/htmx.min.js`
- Chart.js (UMD, ~205 КБ) — `src/static/chartjs/chart.umd.min.js`, инициализация в `src/static/js/chartjs-init.js`
- Шрифт Roboto — локальные `.ttf` в `src/static/fonts/Roboto/`, подключение через `src/static/fonts/fonts.scss`
- Итоговый CSS собирается в `src/static/css/main.css` из `src/static/css/main.scss` (порядок импортов: abstracts → bootstrap → icons → fonts → base → components → layout)
- Шаблонная база: `src/templates/layout/base.html` подключает только локальные `{% static %}`-ресурсы
- Иконки/изображения: `src/static/img/` (`favicon.ico`, `logo.png`, `no_photo.svg`)

## Тестирование и качество кода

- Тесты запускаются `cd src && python manage.py test` (`README.md`)
- Покрытие: smoke-тесты и тесты защиты (`src/home/tests.py`, `src/users/tests.py`, `src/users/tests_hardening.py`, `src/api/tests.py`); pytest, coverage, mypy в зависимостях отсутствуют
- Линтер/форматтер: `ruff check .` и `ruff format .`; исключены `env`, `src/static`, `src/media`, `**/migrations/*` (`ruff.toml`)
- CI: `.github/workflows/ci.yml` — `ruff check`, `makemigrations --check`, `manage.py test`; pre-commit не настроен

## Соответствие окружению и документации

- `requirements.txt` и dev-зависимости зафиксированы (`requirements-dev.txt`: ruff, libsass); PostgreSQL-драйвер `psycopg[binary]` входит в `requirements.txt`
- Версии в текстах лендинга больше не дублируются: секция «Стек технологий» удалена при редизайне, источник истины — `requirements.txt` (Django 5.2.20)
- Локализация: `LANGUAGE_CODE = 'ru'`, `TIME_ZONE = 'Europe/Moscow'`, `LANGUAGES = [('ru', ...), ('en', ...)]`, `LOCALE_PATHS = [src/locale]`; каталог `src/locale` содержит только `.gitkeep`, переводы не скомпилированы

---

*Анализ стека: 2026-12-25, обновлён после закрытия шага 6.*
