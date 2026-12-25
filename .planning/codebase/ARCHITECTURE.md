<!-- refreshed: 2026-12-25 -->
# Архитектура

**Дата анализа:** 2026-12-25

## Обзор системы

Классический Django MVT (Model–View–Template) монолит с серверным рендерингом,
точечным HTMX-взаимодействием и выделенным REST-контуром через DRF. Проект —
сгенерированный каркас (`cdp.pyz`), в котором уже решены: кастомная модель
пользователя, авторизация по e-mail, общий layout, SCSS-сборка, загрузка файлов
и API-заготовка. Новая доменная предметная область (журнал документов, поручения)
должна встраиваться как ещё одно приложение в слой `CUSTOM_APPS`, не меняя
структуру ядра.

```text
┌──────────────────────────────────────────────────────────────────────┐
│  HTTP-запрос (browser / HTMX / API-клиент)                          │
└───────────────┬──────────────────────────────┬───────────────────────┘
                │ HTML                         │ JSON
                ▼                              ▼
┌──────────────────────────────┐  ┌───────────────────────────────────┐
│  doc_manager.urls            │  │  api.urls (DRF)                   │
│  `src/doc_manager/urls.py`   │  │  `src/api/urls.py`                │
├──────────────────────────────┤  ├───────────────────────────────────┤
│  users.urls  home.urls       │  │  api.views (APIView)              │
│  `src/*/urls.py`             │  │  `src/api/views.py`               │
└───────────────┬──────────────┘  └───────────────┬───────────────────┘
                │                                 │
                ▼                                 ▼
┌──────────────────────────────────────────────────────────────────────┐
│  Слой представлений / форм                                           │
│  `src/<app>/views.py`, `src/<app>/forms.py`, `src/api/serializers.py`│
│  CBV (TemplateView, ListView, CreateView, UpdateView, View)          │
└───────────────┬──────────────────────────────┬───────────────────────┘
                │                              │
                ▼                              ▼
┌──────────────────────────────┐  ┌───────────────────────────────────┐
│  Домен: модели и менеджеры   │  │  Общие утилиты `src/common/`      │
│  `src/<app>/models.py`       │  │  FileUtils, TextUtils, DateUtils, │
│  `src/<app>/managers.py`     │  │  Communications, common_tags      │
│  `src/<app>/signals.py`      │  │  `src/common/utils/*`             │
└───────────────┬──────────────┘  └───────────────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────────────────────────────────┐
│  Хранилище: SQLite / PostgreSQL (`DATABASES`), MEDIA_ROOT файлы     │
│  `src/db.sqlite3`, `src/media/`                                     │
└──────────────────────────────────────────────────────────────────────┘

Шаблоны:
  `src/templates/layout/base.html`  ← общий каркас (header, messages, footer)
  `src/<app>/templates/<app>/*.html` ← страницы и компоненты приложения
```

## Ответственности компонентов

| Компонент | Ответственность | Файл |
|-----------|-----------------|------|
| Конфигурация проекта | Настройки из `.env`, приложения, middleware, шаблоны, DRF, почта | `src/doc_manager/settings.py` |
| Корневая маршрутизация | Подключение приложений, media в DEBUG, обработчик 404 | `src/doc_manager/urls.py` |
| Общие серверные представления | `get_messages` (фрагмент сообщений для HTMX), `page_not_found_view` | `src/doc_manager/views.py` |
| Кастомный пользователь | Модель `Profile`, вход по e-mail, активация, профиль | `src/users/models.py`, `src/users/views.py` |
| Менеджер пользователя | `create_user` / `create_superuser` по e-mail | `src/users/managers.py` |
| Формы и валидация | Формы регистрации/входа/профиля, капча | `src/users/forms.py` |
| Сигналы | Удаление старых файлов аватара | `src/users/signals.py` |
| Токены | Токен активации аккаунта | `src/users/token.py` |
| Главная страница | Лендинг из секций-компонентов | `src/home/views.py`, `src/home/templates/home/index.html` |
| REST API | Health-check и профиль текущего пользователя | `src/api/views.py`, `src/api/serializers.py` |
| Общие утилиты | Файлы/изображения, текст, даты, почта | `src/common/utils/*.py` |
| Шаблонные теги | Универсальные фильтры и теги | `src/common/templatetags/common_tags.py` |
| Контекст-процессор | `site_name`, `site_description` во всех шаблонах | `src/common/context_processors.py` |
| Миксины админки | Превью изображений, форматирование дат, булевы иконки | `src/common/admin_utils.py` |

## Обзор паттерна

**Общий паттерн:** Django MVT + «тонкий сервисный слой» в `common/` +
HTMX-фрагменты вместо SPA.

**Ключевые характеристики:**
- Всё приложение живёт в подкаталоге `src/` (там же `manage.py`), а не в корне репозитория.
- Один проект-конфигурация `doc_manager` + набор приложений (`common`, `users`, `home`, `api`).
- Приложения регистрируются тремя списками и склеиваются: `STANDART_APPS + THIRD_PARTY_APPS + CUSTOM_APPS` (`src/doc_manager/settings.py:54-78`).
- Общие шаблоны — в `src/templates/` (`DIRS: [BASE_DIR / 'templates']`), шаблоны приложения — в `src/<app>/templates/<app>/` (`APP_DIRS: True`).
- Ни в одном `urls.py` нет `app_name`, поэтому имена маршрутов **плоские и глобальные** (`index`, `profile`, `api_health`).
- Бизнес-логика не вынесена в отдельный сервисный слой: она в CBV и моделях; переиспользуемое — в статических классах `common.utils`.
- HTMX используется локально (модальные окна авторизации, фрагмент сообщений), базовый UX остаётся серверным рендерингом.
- DRF — отдельное приложение `api` с `APIView` и `ModelSerializer`, без routers/viewsets.

## Слои

**Конфигурация (`src/doc_manager/`)**
- Назначение: настройки, корневые URL, WSGI/ASGI, обработчик 404.
- Расположение: `src/doc_manager/`
- Содержит: `settings.py`, `urls.py`, `views.py`, `wsgi.py`, `asgi.py`, `test_settings.py`
- Зависит от: `common` (контекст-процессор), `users` (через `AUTH_USER_MODEL`)
- Используется: всем проектом.

**Приложения (`src/<app>/`)**
- Назначение: доменная вертикаль — модели, формы, представления, маршруты, шаблоны, миграции.
- Расположение: `src/users/`, `src/home/`, `src/api/`
- Содержит: `apps.py`, `models.py`, `managers.py` (только `users`), `forms.py`, `views.py`, `urls.py`, `admin.py`, `signals.py`, `tests.py`, `migrations/`, `templates/<app>/`
- Зависит от: `common` (утилиты, теги) и других приложений напрямую (например `api/serializers.py` импортирует `users.models.Profile`)
- Используется: через `include()` в `src/doc_manager/urls.py`.

**Общие утилиты (`src/common/`)**
- Назначение: переиспользуемый «сервисный» слой без моделей и маршрутов.
- Расположение: `src/common/`
- Содержит: `utils/` (`FileUtils`, `TextUtils`, `DateUtils`, `Communications`), `templatetags/common_tags.py`, `context_processors.py`, `admin_utils.py`
- Зависит от: Django, `Pillow`, `pytils`
- Используется: всеми приложениями.
- Важно: в `common` нет `models.py` и `urls.py` — приложение существует только ради `apps.py` (`verbose_name`, настройка заголовков админки в `ready()`).

**Шаблоны**
- Назначение: серверный рендеринг.
- Расположение: `src/templates/` (общие: `layout/`, `registration/`, `admin/`) и `src/<app>/templates/<app>/` (прикладные).
- Содержит: каркас `layout/base.html`, переиспользуемые include-фрагменты, страницы, e-mail-шаблоны.
- Зависит от: контекст-процессора `site_context`, тегов `common_tags`, `widget_tweaks`, `django_bootstrap5`.
- Используется: представлениями через `template_name` / `render`.

**Статика (`src/static/`)**
- Назначение: собранные CSS/JS, локальные вендоры, изображения, шрифты.
- Расположение: `src/static/`
- Содержит: `css/` (исходники SCSS + собранный `main.css`), `js/`, `img/`, `fonts/`, `htmx/`, `chartjs/`, `bootstrap/`
- Зависит от: SCSS-сборки (`main.scss` → `main.css`).
- Используется: `{% static %}` в `src/templates/layout/base.html`.

## Поток данных

### Основной путь запроса (HTML-страница)

1. Запрос попадает в `MIDDLEWARE` (`src/doc_manager/settings.py:80-90`): security → session → `LocaleMiddleware` → common → csrf → auth → messages → clickjacking → `HtmxMiddleware`.
2. Резолвинг в `urlpatterns` (`src/doc_manager/urls.py:12-19`): `admin/`, `''` → `home.urls`, `account/` → `users.urls`, `api/` → `api.urls`, `captcha/`, `get-messages/`.
3. Вызывается CBV из `src/<app>/views.py` (например `IndexView` в `src/home/views.py`), при необходимости — форма из `src/<app>/forms.py`.
4. Представление готовит контекст (`get_context_data`), примешивается `site_context` (`src/common/context_processors.py`).
5. Рендерится шаблон: `src/<app>/templates/<app>/<page>.html` наследует `src/templates/layout/base.html`, который включает `layout/header/header.html`, `layout/components/messages.html`, `layout/footer/footer.html`.
6. Ответ отдаётся клиенту; статика — из `src/static/`, медиа в `DEBUG` — через `static(settings.MEDIA_URL, ...)` (`src/doc_manager/urls.py:21-22`).

### Поток ошибки 404

1. Резолвер не находит маршрут.
2. `handler404 = 'doc_manager.views.page_not_found_view'` (`src/doc_manager/urls.py:24`).
3. Рендерится `src/templates/layout/404.html` со `status=404`.

### HTMX-поток «модальное окно»

1. Кнопка в `src/templates/layout/header/user_menu.html` (или `footer.html`, `home/components/hero.html`) несёт `hx-get="{% url 'profile_login_modal' %}"`, `hx-target="#modal-content"`, `data-bs-toggle="modal"`, `data-bs-target="#modal"`.
2. `LoginModalView.get` (`src/users/views.py:216-254`) рендерит **фрагмент** `src/users/templates/users/components/login_modal.html` (без `extends`).
3. HTMX вставляет фрагмент в `#modal-content` — контейнер из `src/templates/layout/components/modal.html`.
4. Отправка формы: `hx-post` на тот же URL, `hx-swap="innerHTML"`, `hx-indicator="#spinner_modal"` (фрагмент `src/templates/layout/components/spinner_modal.html`).
5. При ошибке представление возвращает тот же фрагмент с формой ошибок; при успехе — заголовок `HX-Redirect` (`src/users/views.py:240-246`) и HTMX выполняет полноценную навигацию.
6. После любого swap `src/static/js/script.js:60-62` вызывает `showAlertMessages()`, показывая/скрывая блок `#messages`.

### Поток REST API

1. `/api/health/`, `/api/me/` → `src/api/urls.py`.
2. `APIView` из `src/api/views.py`; глобальные настройки — `REST_FRAMEWORK` в `src/doc_manager/settings.py:205-216` (`SessionAuthentication`, `IsAuthenticatedOrReadOnly`, JSON + Browsable API).
3. `MeView` сериализует `request.user` через `ProfileSerializer` (`src/api/serializers.py`).
4. Ответ — `Response` (JSON).

### Асинхронные/фоновые задачи

Отсутствуют. Письма отправляются синхронно через `Communications`
(`src/common/utils/communications.py`) с `fail_silently=True` для писем
пользователю.

**Управление состоянием:** серверное, без глобального состояния. Контекст
шаблонов — `site_context` + `django.template.context_processors.request/auth/messages`.
Клиентское состояние — только DOM и Bootstrap-модалки.

## Ключевые абстракции

**`Profile` (кастомный `AUTH_USER_MODEL`)**
- Назначение: единственная модель пользователя; вход по e-mail (`USERNAME_FIELD = 'email'`), `reg_number` (UUID), аватар, ФИО, компания/должность, флаги `is_staff/is_active`.
- Файлы: `src/users/models.py`, `src/users/managers.py`
- Паттерн: `AbstractBaseUser + PermissionsMixin`, `ProfileManager(BaseUserManager)`.
- Критично: `AUTH_USER_MODEL = 'users.Profile'` (`src/doc_manager/settings.py:139`) — все внешние ключи на пользователя должны указывать на эту модель (`settings.AUTH_USER_MODEL` / `get_user_model()`), не на `auth.User`.

**`FileUtils` — политика хранения файлов**
- Назначение: единый способ раскладки загрузок.
- Файлы: `src/common/utils/files.py`
- Паттерн: `upload_to=FileUtils.set_correct_file_path`; путь строится как
  `<имя_класса_в_lowercase>/<slug|nic_name|id>/<dir_name>/<translit-имя>`.
  Класс модели объявляет `dir_name = 'avatar'` (`src/users/models.py:37`) — этот
  атрибут читает утилита (`src/common/utils/files.py:29`).
- Масштабирование изображений: `max_size = (300, 300)` у модели + вызов
  `FileUtils.resize_and_crop_image(...)` в `save()` (`src/users/models.py:44,119-121`).

**`Communications` — отправка почты**
- Назначение: единая точка `send_mail` с проверкой настроек и логированием.
- Файлы: `src/common/utils/communications.py`
- Паттерн: статические методы `send_email`, `send_email_to_user`, `send_email_to_team`;
  HTML-тело собирается в представлении через `loader.render_to_string(...)`.

**`common_tags` — шаблонные расширения**
- Назначение: форматирование и утилиты в шаблонах.
- Файлы: `src/common/templatetags/common_tags.py`
- Паттерн: реестр `template.Library()`, фильтры делегируют в `TextUtils`.

**Миксины админки**
- Назначение: одинаковое отображение картинок/дат/булевых в `ModelAdmin`.
- Файлы: `src/common/admin_utils.py`
- Паттерн: `AdminImageMixin`, `AdminTimestampMixin`, `AdminBooleanMixin` —
  наследуются перед `admin.ModelAdmin`/`UserAdmin` (`src/users/admin.py:11`).
  Миксины `created_at_display`/`updated_at_display` ожидают у модели поля
  `created_at` и `updated_at`.

**Фрагмент-модалка как единица UI**
- Назначение: переиспользуемое модальное окно, приходящее по HTMX.
- Примеры: `src/users/templates/users/components/login_modal.html`, `signup_modal.html`, `profile_delete_confirmation.html`, `superuser_delete_denied_modal.html`
- Паттерн: шаблон без `extends`, корневой элемент — форма/блок с `modal-header/body/footer`; представление возвращает `render(request, '<app>/components/<name>.html', {...})`.

## Точки входа

**`src/manage.py`**
- Триггер: команды разработчика (`runserver`, `migrate`, `test`, `collectstatic`).
- Ответственность: `DJANGO_SETTINGS_MODULE = 'doc_manager.settings'`.

**`src/doc_manager/wsgi.py` / `src/doc_manager/asgi.py`**
- Триггер: WSGI/ASGI-сервер в production.
- Ответственность: выставление `application`.

**`src/doc_manager/urls.py`**
- Триггер: каждый HTTP-запрос.
- Ответственность: подключение приложений, media, `handler404`.

**`src/<app>/urls.py`**
- Триггер: `include()` из корневого URLconf.
- Ответственность: маршруты приложения с плоскими глобальными именами.

**`src/<app>/apps.py`**
- Триггер: инициализация Django.
- Ответственность: `verbose_name`; `UsersConfig.ready()` подключает `signals`, `CommonConfig.ready()` настраивает заголовки админки.

**`src/common/context_processors.py:site_context`**
- Триггер: рендер любого шаблона.
- Ответственность: `site_name`, `site_description`.

## Жизненный цикл запроса (сводка по слоям)

| Этап | Код | Примечание |
|------|-----|-----------|
| Middleware | `src/doc_manager/settings.py:80-90` | `HtmxMiddleware` обязателен для `request.htmx` |
| URL | `src/doc_manager/urls.py` → `src/<app>/urls.py` | без namespace |
| View | `src/<app>/views.py` | CBV, `__all__` со списком публичных имён |
| Form / Serializer | `src/<app>/forms.py`, `src/api/serializers.py` | валидация + HTML-атрибуты виджетов |
| Model | `src/<app>/models.py` | `save()`/`delete()` переопределяются для файлов |
| Signals | `src/<app>/signals.py` | подключение в `apps.py:ready()` |
| Template | `src/templates/layout/base.html` + `src/<app>/templates/<app>/` | блоки `title/meta_tags/extra_css/content/extra_js` |
| Response | `render()` / `Response()` / `HX-Redirect` | HTMX-ответы — только фрагменты |

## Композиция шаблонов

`src/templates/layout/base.html` — единственный каркас страниц. Блоки и include:

| Элемент | Файл | Как подключается |
|---------|------|------------------|
| `<head>`: `main.css`, `chartjs.css`, htmx, bootstrap js, `script.js`, `chartjs-init.js` | `src/templates/layout/base.html:11-18` | напрямую |
| Заголовок | блок `title` | переопределяется страницей |
| Favicons | `src/templates/layout/components/favicons.html` | `include` |
| Мета-теги | `src/templates/layout/components/meta_tags.html` | блок `meta_tags` |
| Спиннер страницы | `src/templates/layout/components/spinner.html` | `include` |
| Контейнеры модалок `#modal`, `#largeModal` | `src/templates/layout/components/modal.html` | `include` |
| Хедер + мини-навбар | `src/templates/layout/header/header.html` (+ `navbar_brand.html`, `nav_links.html`, `user_menu.html`, `navbar_mini.html`) | `include` |
| Системные сообщения | `src/templates/layout/components/messages.html` | `include` внутри `<main>` |
| Контент страницы | блок `content` | переопределяется страницей |
| Кнопка «наверх» | `src/templates/layout/components/scroll_to_top.html` | `include` |
| Футер | `src/templates/layout/footer/footer.html` | `include` |
| Доп. JS | блок `extra_js` | переопределяется страницей |

Правила композиции, наблюдаемые в коде:
- Страница приложения **всегда** начинается с `{% extends 'layout/base.html' %}`, затем при необходимости `{% include 'layout/components/meta_tags.html' %}` (пример: `src/home/templates/home/index.html`, `src/users/templates/users/profile.html`, `src/users/templates/users/all_users.html`).
- Крупная страница дробится на секции-компоненты внутри приложения: `src/home/templates/home/components/{hero,problems,features,workflow,roles,security,scale,faq,cta}.html`; каждая секция имеет свой `id` для якорной навигации.
- Фрагменты для HTMX **не** наследуют `base.html` (см. `src/users/templates/users/components/*.html`).
- Шаблоны-письма лежат в `src/users/templates/users/mail_layouts/` и `src/templates/registration/password_reset_email.html`.
- Django-конвенция `registration/` используется для страниц аутентификации (`src/templates/registration/login.html`, `signup.html`, `password_reset_*.html`).

## Архитектурные ограничения

- **Namespace маршрутов:** ни в одном `urls.py` нет `app_name`, поэтому имена URL глобальны. Новое приложение обязано использовать префикс в имени (`document_list`, `assignment_detail`) либо сознательно ввести `app_name` (тогда нужно менять и существующий код ссылок).
- **Пользовательская модель:** `AUTH_USER_MODEL = 'users.Profile'`; `Profile.USERNAME_FIELD = 'email'`; `REQUIRED_FIELDS = []`. Любая связь «автор/исполнитель» — FK на `settings.AUTH_USER_MODEL`.
- **Каталог `src/`:** `BASE_DIR` = `src/` (`src/doc_manager/settings.py:16`), следовательно `templates/`, `static/`, `media/`, `locale/`, `db.sqlite3` находятся внутри `src/`.
- **Порядок приложений:** пользовательские приложения добавляются в `CUSTOM_APPS` (`src/doc_manager/settings.py:71-76`), не напрямую в `INSTALLED_APPS`.
- **Middleware:** `HtmxMiddleware` (`src/doc_manager/settings.py:89`) обязателен — иначе `request.htmx` в представлениях недоступен.
- **Потоковая модель:** синхронная, без Celery/async; письма и обработка изображений выполняются в запросе.
- **Глобальное состояние:** отсутствует; модульными константами являются только `DateUtils.YEARS/PERIOD` (`src/common/utils/dates.py:12-19`) и настройки `SITE_NAME/SITE_DESCRIPTION`.
- **Циклические импорты:** на момент анализа не обнаружены; `api` импортирует `users.models`, обратной зависимости нет. Импорт моделей пользователя внутри методов (`src/common/utils/communications.py:122-125`) используется как защита от циклического импорта.
- **База данных:** SQLite по умолчанию, PostgreSQL — через переменные `DB_*` (`src/doc_manager/settings.py:117-134`); переключение только через окружение, без отдельного settings-модуля.

## Анти-паттерны

### Дублирование логики удаления файлов

**Что происходит:** файл аватара удаляется и в переопределённом `Profile.delete()`
(`src/users/models.py:145-149`, `os.remove(image_path)`), и в сигнале
`post_delete` (`src/users/signals.py:27-32`, `image.delete(save=False)`).
**Почему это плохо:** при удалении профиля выполняется двойная попытка удаления,
логика расходится; `delete()` модели обходит `QuerySet.delete()` (массовое удаление
в `DeleteAllInactiveUsersView`, `src/users/views.py:321-323` не чистит папки).
**Делать вместо:** оставить один механизм — сигналы `pre_save`/`post_delete`
(уже есть в `src/users/signals.py`) и вызывать `queryset.delete()`.

### Двойной `save()` при загрузке изображения

**Что происходит:** `Profile.save()` вызывает `super().save()` дважды — до и после
ресайза (`src/users/models.py:117-121`).
**Почему это плохо:** лишний `UPDATE`, риск рекурсии при сигналах, неочевидное
поведение при `update_fields` (второй вызов идёт без `update_fields`).
**Делать вместо:** обрабатывать изображение в `pre_save`-сигнале или в форме, а
модель оставить с одним `save()`.

### Бизнес-логика внутри CBV

**Что происходит:** `LoginModalView` вручную очищает хранилище сообщений
(`messages.get_messages(request).used = True`, `src/users/views.py:223-249`),
собирает HTML-письма, формирует `HX-Redirect`.
**Почему это плохо:** представление знает про UI-механику; такую логику нельзя
переиспользовать в API или management-командах.
**Делать вместо:** выносить повторяемое в `common/` (как `Communications`) или в
методы модели/менеджера; в представлении оставлять только связывание.

### «Магические» пути в шаблонах между приложениями

**Что происходит:** шаблоны `layout/header/user_menu.html`,
`layout/footer/footer.html` и `home/components/hero.html` напрямую ссылаются на
URL `profile`, `profile_login_modal`, `all_users` из приложения `users`.
**Почему это плохо:** общий layout начинает зависеть от конкретного приложения;
переименование маршрута ломает все страницы.
**Делать вместо:** держать в layout только стабильные маршруты ядра и добавлять
новые пункты навигации через include-фрагменты приложения (например
`{% include 'documents/nav.html' %}` с проверкой `template_exists` из
`src/common/templatetags/common_tags.py:18-25`).

### Импорт-тайм вычисления и `print()`

**Что происходит:** `DateUtils.YEARS`/`PERIOD` считаются при импорте модуля
(`src/common/utils/dates.py:12-19`); `Communications.send_email` печатает письмо
через `print()` при отсутствии настроек (`src/common/utils/communications.py:58-63`).
**Почему это плохо:** список годов «замерзает» на дате старта процесса; `print()`
не попадает в лог-агрегатор и засоряет stdout в production.
**Делать вместо:** вычислять значения в методах/свойствах; использовать `logging`
(в модуле уже есть `logger`).

## Обработка ошибок

**Стратегия:** стандартные механизмы Django + минимальная кастомизация; для
файлов и почты — «мягкая» деградация с логированием.

**Паттерны:**
- 404 — `handler404` → `src/templates/layout/404.html` (`src/doc_manager/views.py:18-20`).
- Отказ в доступе — рендер `src/templates/layout/access_denied.html` (`src/users/views.py:298-299`).
- Ограничение доступа — `LoginRequiredMixin`, `UserPassesTestMixin` (`src/users/views.py:305-313`), плюс явные проверки `request.user.is_superuser`.
- Ошибки форм — рендер того же шаблона с `form` и блоком `form.non_field_errors` / `form.<field>.errors` (пример: `src/users/templates/users/components/login_modal.html:23-41`).
- Сообщения — `django.contrib.messages` + `SuccessMessageMixin`; вывод в `src/templates/layout/components/messages.html`, автозакрытие в `src/static/js/script.js`.
- Ошибки в утилитах — `try/except` с логированием и безопасным возвратом (`False`, `'0 B'`, `None`), см. `src/common/utils/communications.py`, `src/common/utils/files.py`.
- В настройках — `ImproperlyConfigured` при отсутствии `SECRET_KEY` (`src/doc_manager/settings.py:22-26`).

## Сквозные аспекты

**Логирование:** модульные `logging.getLogger(__name__)` в утилитах
(`src/common/utils/communications.py:11`); централизованная `LOGGING`-конфигурация
в настройках не задана — используется стандартный django-логгер.

**Валидация:** формы Django (`src/users/forms.py`) + валидаторы паролей
(`src/doc_manager/settings.py:145-150`) + капча `django-simple-captcha`; DRF-сериализаторы
только на чтение (`read_only_fields` в `src/api/serializers.py:26`).

**Аутентификация:** сессионная, кастомная `EmailAuthenticationForm`; `LOGIN_URL =
'profile_login'`, `LOGIN_REDIRECT_URL = 'index'` (`src/doc_manager/settings.py:141-143`);
активация аккаунта — токен из `src/users/token.py` + письмо с HTML-шаблоном.

**Локализация:** `LANGUAGE_CODE = 'ru'`, `LocaleMiddleware`, `LOCALE_PATHS = [BASE_DIR / 'locale']`;
строки в моделях оборачиваются в `gettext_lazy` (`src/users/models.py:11`).

**Безопасность:** при `DEBUG=False` включаются HTTPS/HSTS-настройки
(`src/doc_manager/settings.py:39-49`); CSRF-токен пробрасывается в `<head>`
(`src/templates/layout/base.html:9`).

---

*Анализ архитектуры: 2026-12-25*
