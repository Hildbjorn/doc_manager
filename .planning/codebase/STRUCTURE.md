# Структура кодовой базы

**Дата анализа:** 2026-12-25

## Раскладка каталогов

```text
doc_manager/                     # корень репозитория (не Django-проект)
├── .planning/                   # артефакты GSD: PROJECT.md, codebase/
├── env/                         # виртуальное окружение (в .gitignore)
├── src/                         # ← корень Django (BASE_DIR, здесь manage.py)
│   ├── manage.py                # точка входа CLI
│   ├── .env                     # локальные переменные окружения (не в git)
│   ├── .env.example             # шаблон переменных окружения
│   ├── db.sqlite3               # локальная БД (в .gitignore)
│   ├── doc_manager/             # конфигурация проекта
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── common/                  # общие утилиты (без моделей и URL)
│   │   ├── apps.py
│   │   ├── context_processors.py
│   │   ├── admin_utils.py
│   │   ├── typography.py        # типографика текстовых узлов HTML (typus)
│   │   ├── tests.py
│   │   ├── utils/
│   │   │   ├── __init__.py      # реэкспорт: Communications, DateUtils, FileUtils, TextUtils
│   │   │   ├── communications.py
│   │   │   ├── dates.py
│   │   │   ├── files.py
│   │   │   └── text.py
│   │   └── templatetags/
│   │       └── common_tags.py
│   ├── users/                   # пользователи и аутентификация
│   │   ├── apps.py              # ready() → signals
│   │   ├── models.py            # Profile (AUTH_USER_MODEL)
│   │   ├── managers.py          # ProfileManager
│   │   ├── forms.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   ├── signals.py
│   │   ├── token.py
│   │   ├── tests.py
│   │   ├── migrations/
│   │   └── templates/users/     # страницы + components/ + mail_layouts/
│   ├── home/                    # главная (лендинг)
│   │   ├── apps.py
│   │   ├── views.py             # IndexView(TemplateView)
│   │   ├── urls.py
│   │   ├── tests.py
│   │   ├── migrations/
│   │   └── templates/home/      # index.html + components/
│   ├── api/                     # REST API (DRF)
│   │   ├── apps.py
│   │   ├── views.py             # APIView: HealthView, MeView
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   ├── tests.py
│   │   └── migrations/
│   ├── templates/               # ОБЩИЕ шаблоны (DIRS)
│   │   ├── layout/
│   │   │   ├── base.html
│   │   │   ├── 404.html
│   │   │   ├── access_denied.html
│   │   │   ├── header/          # header, navbar_brand, nav_links, user_menu, navbar_mini
│   │   │   ├── footer/footer.html
│   │   │   └── components/      # messages, modal, spinner, spinner_modal, meta_tags, favicons, scroll_to_top
│   │   ├── registration/        # Django-auth конвенция: login, signup, password_reset_*
│   │   └── admin/base_site.html
│   ├── static/                  # статика и SCSS-исходники
│   │   ├── css/                 # main.scss → main.css, admin.scss → admin.css, chartjs.css
│   │   │   ├── abstracts/       # _colors.scss, _variables.scss
│   │   │   ├── base/            # _root, _typography, _helpers, _htmx
│   │   │   ├── components/      # _header, _spinner, _buttons, _messages, _forms, _cards
│   │   │   └── layout/          # _home.scss
│   │   ├── js/                  # script.js, chartjs-init.js, admin.js
│   │   ├── img/                 # logo, favicons, no_photo.svg
│   │   ├── fonts/               # fonts.scss + Roboto/*
│   │   ├── htmx/htmx.min.js
│   │   ├── chartjs/chart.umd.min.js
│   │   └── bootstrap/           # scss/ + icons/
│   ├── locale/                  # переводы (.gitkeep)
│   └── media/                   # загруженные файлы (в .gitignore, кроме .gitkeep)
├── .github/workflows/ci.yml     # линтер, типографика, миграции, тесты
├── tools/typograph.py           # прогон типографики по шаблонам
├── requirements.txt
├── requirements-dev.txt
├── ruff.toml
└── README.md
```

## Назначение каталогов

**`src/`**
- Назначение: корень Django-проекта. Здесь лежат `manage.py`, `.env`, БД, шаблоны, статика, медиа.
- Содержит: конфигурацию и все приложения.
- Ключевые файлы: `src/manage.py`, `src/doc_manager/settings.py`.

**`src/doc_manager/`**
- Назначение: единственный settings-модуль и корневая маршрутизация.
- Содержит: `settings.py` (все настройки из `.env`), `urls.py` (include приложений + `handler404`), `views.py` (общие фрагменты), `wsgi.py`/`asgi.py`.
- Ключевые файлы: `src/doc_manager/settings.py`, `src/doc_manager/urls.py`, `src/doc_manager/views.py`.

**`src/common/`**
- Назначение: переиспользуемый код без домена. Здесь **нет** `models.py` и `urls.py`.
- Содержит: `utils/` (статические классы-утилиты), `templatetags/common_tags.py`, `context_processors.py`, `admin_utils.py` (миксины для админки).
- Ключевые файлы: `src/common/utils/files.py`, `src/common/utils/communications.py`, `src/common/templatetags/common_tags.py`.

**`src/users/`**
- Назначение: аутентификация и профиль; эталон «полного» приложения проекта.
- Содержит: всё, что нужно новой доменной аппке — `models/managers/forms/views/urls/admin/signals/token/tests/migrations` + `templates/users/`.
- Ключевые файлы: `src/users/models.py`, `src/users/views.py`, `src/users/forms.py`, `src/users/urls.py`, `src/users/apps.py`.

**`src/home/`**
- Назначение: минимальное приложение-страница (лендинг).
- Содержит: `TemplateView`, шаблон `home/index.html` и секции `home/components/*.html`.
- Ключевые файлы: `src/home/views.py`, `src/home/templates/home/index.html`.

**`src/api/`**
- Назначение: REST-контур на DRF (без моделей и миграций-схемы).
- Содержит: `APIView`, `ModelSerializer`, `urls.py`.
- Ключевые файлы: `src/api/views.py`, `src/api/serializers.py`, `src/api/urls.py`.

**`src/templates/`**
- Назначение: общие шаблоны, видимые всем приложениям (`TEMPLATES['DIRS']`, `src/doc_manager/settings.py:100`).
- Содержит: каркас `layout/`, элементы хедера/футера/компонентов, `registration/` (страницы auth), `admin/base_site.html`.
- Ключевые файлы: `src/templates/layout/base.html`, `src/templates/layout/components/messages.html`, `src/templates/layout/components/modal.html`.

**`src/static/`**
- Назначение: статика проекта (`STATICFILES_DIRS = [BASE_DIR / 'static']`).
- Содержит: SCSS-исходники и собранные CSS, JS, локальные вендоры (Bootstrap, HTMX, Chart.js), шрифты, изображения.
- Ключевые файлы: `src/static/css/main.scss`, `src/static/css/main.css`, `src/static/js/script.js`.

**`src/locale/`, `src/media/`**
- Назначение: переводы и пользовательские загрузки; в git хранится только `.gitkeep`.
- Ключевые настройки: `LOCALE_PATHS`, `MEDIA_ROOT` (`src/doc_manager/settings.py:165-167,181-182`).

## Ключевые локации файлов

**Точки входа:**
- `src/manage.py`: CLI-точка входа, `DJANGO_SETTINGS_MODULE=doc_manager.settings`.
- `src/doc_manager/wsgi.py`, `src/doc_manager/asgi.py`: серверные callable.
- `src/doc_manager/urls.py`: корневой URLconf (`admin/`, `''`, `account/`, `api/`, `captcha/`, `get-messages/`).

**Конфигурация:**
- `src/doc_manager/settings.py`: приложения (`STANDART_APPS`/`THIRD_PARTY_APPS`/`CUSTOM_APPS`), middleware, шаблоны, БД, `AUTH_USER_MODEL`, DRF, почта, статика, `LOGGING`, `CACHES`.
- `src/.env` (существует): переменные окружения (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DB_*`, `SITE_*`, `EMAIL_*`, `CACHE_*`).
- `src/.env.example`: шаблон переменных (значения не читать/не копировать).
- `ruff.toml` (корень): линтер/формат (`line-length = 88`, `quote-style = 'single'`).
- `requirements.txt` и `requirements-dev.txt` (корень): рабочие и dev-зависимости.
- `.github/workflows/ci.yml`: линтер, проверка миграций и тесты.

**Доменная логика:**
- `src/users/models.py`: `Profile` + политика файлов (`dir_name`, `max_size`).
- `src/users/managers.py`: создание пользователей по e-mail.
- `src/users/forms.py`: формы с HTML-атрибутами виджетов.
- `src/users/views.py`: основные CBV (регистрация, вход в модалке, профиль, удаление).
- `src/users/signals.py`: удаление старых файлов.
- `src/common/utils/*.py`: утилиты (файлы, текст, даты, почта).
- `src/common/templatetags/common_tags.py`: фильтры для шаблонов.
- `src/common/admin_utils.py`: миксины `ModelAdmin`.

**Шаблоны:**
- `src/templates/layout/base.html`: единственный каркас страниц.
- `src/templates/layout/header/header.html`: навигация (включает `nav_links.html`, `user_menu.html`).
- `src/templates/layout/components/modal.html`: контейнеры `#modal` и `#largeModal` для HTMX.
- `src/templates/registration/*.html`: вход/регистрация/сброс пароля.
- `src/<app>/templates/<app>/components/*.html`: HTMX-фрагменты и секции.

**Тесты:**
- `src/users/tests.py`, `src/home/tests.py`, `src/api/tests.py`: по модулю `tests.py` на приложение, `django.test.TestCase`.
- Запуск: `cd src && python manage.py test`.

## Соглашения об именовании

**Файлы:**
- Python-модули — `snake_case`: `models.py`, `managers.py`, `admin_utils.py`.
- SCSS-партиалы — с префиксом `_` и группировкой по слоям: `src/static/css/components/_header.scss`.
- Шаблоны — `snake_case.html`: `all_users.html`, `password_reset_form.html`, `email_confirm_done.html`.
- E-mail-шаблоны — суффикс `_mail`/`_email`: `users/mail_layouts/email_confirm_mail.html`, `registration/password_reset_email.html`.

**Каталоги:**
- Приложение — одна папка в `src/` с именем во множественном/предметном виде: `users`, `home`, `api`. Для новой доменной аппки: `documents`.
- Шаблоны приложения — строго `templates/<имя_приложения>/`: `src/users/templates/users/`, иначе возможны коллизии имён.
- Компоненты и фрагменты — подпапка `components/`: `src/users/templates/users/components/`.
- Хедер/футер/общие блоки — в `src/templates/layout/`.

**Классы и функции:**
- CBV — `<Сущность><Действие>View`: `SignUpView`, `ProfileUpdateView`, `AllUsersView`, `DeleteAllInactiveUsersView`, `IndexView`.
- Модальные представления — суффикс `ModalView`: `LoginModalView`, `SignupModalView`.
- Функциональные представления — `snake_case` для утилитарных действий: `get_messages`, `page_not_found_view`, `profile_activate`, `email_confirm_done`.
- Утилиты — классы с статическими методами: `FileUtils`, `TextUtils`, `DateUtils`, `Communications`; экспортируются из `src/common/utils/__init__.py`.
- Менеджеры/миксины — суффикс `Manager`/`Mixin`: `ProfileManager`, `AdminImageMixin`, `AdminTimestampMixin`.
- В `views.py` принято объявлять `__all__` со списком публичных имён (`src/users/views.py:34-49`, `src/home/views.py:3`).

**Имена URL:**
- Плоские глобальные, без namespace; префикс по смыслу действия/сущности: `index`, `profile`, `profile_login`, `profile_signup_modal`, `password_reset_done`, `all_users`, `delete_inactive_profiles`, `api_health`, `api_me`.
- Для новой аппки: `<сущность>_list`, `<сущность>_detail`, `<сущность>_create`, `<сущность>_<action>_modal`.
- Важно: так как `app_name` не используется, имена должны быть уникальны по всему проекту.

**Модели и поля:**
- Модель — `PascalCase` в единственном числе: `Profile`.
- `Meta`: `verbose_name`, `verbose_name_plural` по-русски, `ordering` (`src/users/models.py:168-177`).
- `verbose_name` у полей — по-русски, строки через `gettext_lazy`.
- Служебные поля называются `created_at`/`updated_at` — на них рассчитывают `AdminTimestampMixin` (`src/common/admin_utils.py:42-71`).

## Куда добавлять новый код

**Новое доменное приложение (например `documents`, `assignments`):**
- Код: `src/documents/` — структура как у `src/users/`: `apps.py`, `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `tests.py`, `migrations/`.
- Регистрация: добавить `'documents'` в `CUSTOM_APPS` в `src/doc_manager/settings.py:71-76`.
- Маршруты: `path('documents/', include('documents.urls'))` в `src/doc_manager/urls.py`.
- Шаблоны: `src/documents/templates/documents/` + фрагменты в `src/documents/templates/documents/components/`.
- Миграции: создаются `python manage.py makemigrations documents` в `src/documents/migrations/`.

**Новая страница/раздел:**
- Код: CBV в `src/<app>/views.py`, маршрут в `src/<app>/urls.py`.
- Шаблон: `src/<app>/templates/<app>/<page>.html` с `{% extends 'layout/base.html' %}` и блоками `title`, `meta_tags`, `content`.
- Если страница крупная — разбить на `components/*.html` и подключить через `{% include %}`.

**Новый HTMX-фрагмент/модалка:**
- Шаблон: `src/<app>/templates/<app>/components/<name>_modal.html` (без `extends`, с `modal-header/body/footer`).
- Представление: `render(request, '<app>/components/<name>_modal.html', context)`; при успехе — `HttpResponse` с заголовком `HX-Redirect` (образец: `src/users/views.py:236-246`).
- Триггер: `hx-get`/`hx-post` + `hx-target="#modal-content"` + `data-bs-toggle="modal"` + `data-bs-target="#modal"`; индикатор — `hx-indicator="#spinner_modal"`.

**Общие шаблоны и layout:**
- Каркас, хедер, футер, модалки, сообщения — только `src/templates/layout/`.
- Новый пункт навигации: `src/templates/layout/header/nav_links.html`.
- Страницы аутентификации — `src/templates/registration/`.

**Общие утилиты:**
- Новый класс утилит: `src/common/utils/<topic>.py` + реэкспорт в `src/common/utils/__init__.py`.
- Новый шаблонный фильтр/тег: `src/common/templatetags/common_tags.py` (или новый модуль в этой же папке, затем `{% load <module> %}`).
- Новый миксин админки: `src/common/admin_utils.py`.
- Загрузка файлов: `upload_to=FileUtils.set_correct_file_path` + атрибуты класса модели `dir_name` и `max_size` (образец: `src/users/models.py:37-44`).

**Статика и стили:**
- Стили: новый партиал в `src/static/css/components/_<name>.scss` (или `layout/_<page>.scss`) + строка `@import` в `src/static/css/main.scss`; собрать в `src/static/css/main.css`.
- JS: `src/static/js/<name>.js` + подключение в `src/templates/layout/base.html` (глобально) либо в блоке `extra_js` страницы.
- Изображения: `src/static/img/`.
- Сетевые CDN не используются — вендоры кладутся локально (`src/static/htmx/`, `src/static/chartjs/`, `src/static/bootstrap/`).

**API-эндпоинт:**
- `APIView` в `src/api/views.py`, сериализатор в `src/api/serializers.py`, маршрут в `src/api/urls.py`.
- Имя маршрута — `api_<resource>`; при росте — вынести в `src/api/v1/` и подключить как `path('v1/', include(...))`.

**Тесты:**
- `src/<app>/tests.py`, классы `*Tests(TestCase)`, данные — в `setUpTestData` (образец: `src/users/tests.py:13-20`), URL — через `reverse()`.

## Специальные каталоги

**`src/migrations/` (в каждом приложении)**
- Назначение: миграции схемы (например `src/users/migrations/0001_initial.py`).
- Генерируется: да.
- Коммитится: да (исключены из `ruff` через `ruff.toml`).

**`src/static/bootstrap/`, `src/static/htmx/`, `src/static/chartjs/`**
- Назначение: локальные копии вендорных библиотек.
- Генерируется: нет (вендоринг).
- Коммитится: да.

**`src/static/css/main.css`, `src/static/css/admin.css`**
- Назначение: собранный CSS из SCSS.
- Генерируется: да (сборка SCSS).
- Коммитится: да — шаблоны ссылаются на `css/main.css` (`src/templates/layout/base.html:11`), поэтому после правки SCSS файл нужно пересобрать.

**`src/media/`**
- Назначение: пользовательские загрузки (аватары, будущие сканы/PDF).
- Генерируется: да (в рантайме).
- Коммитится: нет (`.gitignore`, кроме `.gitkeep`).

**`src/locale/`**
- Назначение: `.po`/`.mo` переводы.
- Генерируется: да (`makemessages`/`compilemessages`).
- Коммитится: да.

**`env/`**
- Назначение: виртуальное окружение в корне репозитория.
- Генерируется: да.
- Коммитится: нет.

**`.planning/`**
- Назначение: артефакты планирования GSD (`PROJECT.md`, `codebase/`).
- Генерируется: да (командами GSD).
- Коммитится: да.

---

*Анализ структуры: 2026-12-25*
