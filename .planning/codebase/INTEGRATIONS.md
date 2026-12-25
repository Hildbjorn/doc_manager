# Внешние интеграции

**Дата анализа:** 2026-12-25

## Общая картина

Проект автономен: в коде нет ни одного HTTP-клиента и ни одного обращения к внешнему API. Исчерпывающий поиск по `src/` (`requests`, `urllib`, `http.client`, `socket`, `boto3`, `stripe`, `openai`, `celery`, `redis`, `fetch(`/`XMLHttpRequest` в JS-коде приложения) совпадений не дал. Все статические ресурсы (Bootstrap, Bootstrap Icons, HTMX, Chart.js, шрифт Roboto) лежат локально в `src/static/`, в шаблонах нет ссылок на CDN (`grep` по `https?://|cdn|googleapis|unpkg|jsdelivr` в `src/templates/` — ни одного совпадения).

Единственный канал наружу — SMTP-сервер, и только если он явно настроен в окружении.

## APIs и внешние сервисы

**Сторонние HTTP API:**
- Не используются. Эндпоинты `/api/*` — собственные, реализованы на DRF:
  - `GET /api/health/` — публичная проверка работоспособности, `src/api/views.py:12`
  - `GET /api/me/` — профиль текущего пользователя, `src/api/views.py:28`

**Платёжные, AI, картографические, SMS-сервисы:**
- Не подключены

## Хранение данных

**Базы данных:**
- SQLite по умолчанию: `ENGINE=django.db.backends.sqlite3`, файл `src/db.sqlite3` (переопределяется `DATABASE_NAME`), конфигурация — `src/doc_manager/settings.py:129`
- PostgreSQL (или любая другая СУБД) включается переменной `DB_ENGINE`: тогда читаются `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` (`src/doc_manager/settings.py:117`). Драйвер PostgreSQL (например `psycopg`) в `requirements.txt` не включён — при переходе на PostgreSQL его нужно добавить
- Клиент: Django ORM; единственная прикладная модель — `users.Profile` (`src/users/models.py`), миграция `src/users/migrations/0001_initial.py`
- Тестовая БД: отдельный SQLite-файл `src/test_db_temp.sqlite3` через `src/doc_manager/test_settings.py`

**Файловое хранилище:**
- Только локальная файловая система: `MEDIA_ROOT = src/media`, `MEDIA_URL = /media/` (`src/doc_manager/settings.py:181`)
- Загрузка аватаров: путь формируется `FileUtils.set_correct_file_path` (`src/common/utils/files.py:17`), ресайз до 300×300 через Pillow (`Profile.save`, `src/users/models.py:119`)
- Раздача media в dev: `static(settings.MEDIA_URL, ...)` в `src/doc_manager/urls.py:21` (только при `DEBUG=True`)
- Облачных хранилищ (S3, GCS, Azure Blob) нет

**Кэширование:**
- Не настроено: `CACHES` в настройках отсутствует, используется дефолтный `LocMemCache`; Redis/Memcached не подключены

## Аутентификация и идентификация

**Провайдер:**
- Собственная реализация на Django auth, без внешних провайдеров (нет OAuth, social-auth, SSO)
- Кастомная модель пользователя: `AUTH_USER_MODEL = 'users.Profile'` (`src/doc_manager/settings.py:139`), вход по e-mail (`USERNAME_FIELD = 'email'`, `src/users/models.py:99`), менеджер `ProfileManager` (`src/users/managers.py`)
- Формы: `EmailAuthenticationForm`, `ProfileCreationForm`, `ProfileUpdateForm` (`src/users/forms.py`)

**Подтверждение e-mail:**
- Регистрация создаёт пользователя с `is_active = False` и отправляет письмо со ссылкой активации (`SignUpView`, `SignupModalView` в `src/users/views.py:76`, `:93`)
- Токен: `TokenGenerator` на базе `PasswordResetTokenGenerator` (`src/users/token.py`), ссылка содержит `uidb64` + `token`, обработчик — `profile_activate` (`src/users/views.py:120`, маршрут `account/profile-activate/<uidb64>/<token>/`)

**Сброс пароля:**
- `CustomPasswordResetView` (`src/users/views.py:136`) использует `django.contrib.auth.tokens.default_token_generator`; подтверждение/завершение — стандартные вьюхи Django (`src/users/urls.py:48`)

**Сессии:**
- Стандартные сессии Django (`django.contrib.sessions`), cookie помечаются `Secure` при `DEBUG=False` (`src/doc_manager/settings.py:43`)
- В DRF включён только `SessionAuthentication` (`src/doc_manager/settings.py:206`); токенов, JWT и OAuth-эндпоинтов нет

**Особенность:**
- `get_current_site(request)` используется для домена в письме активации (`src/users/views.py:55`), но `django.contrib.sites` в `INSTALLED_APPS` отсутствует — Django молча откатывается на `RequestSite` (домен берётся из заголовка `Host`). Добавление `django.contrib.sites` потребует `SITE_ID` и миграций

## Электронная почта

**Транспорт:**
- Стандартный `django.core.mail.send_mail` (`src/common/utils/communications.py:67`)
- Бэкенд выбирается в `src/doc_manager/settings.py:229`: при `DEBUG=True` — `console.EmailBackend` (письма печатаются в консоль), иначе `smtp.EmailBackend`
- SMTP-параметры: `EMAIL_HOST`, `EMAIL_PORT` (по умолчанию 587), `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `DEFAULT_FROM_EMAIL` (по умолчанию `noreply@example.com`)
- Явное указание `EMAIL_BACKEND` в окружении имеет приоритет над выбором по `DEBUG`

**Обёртка:**
- `Communications` (`src/common/utils/communications.py`) с методами `email_settings_ready()`, `send_email()`, `send_email_to_user()`, `send_email_to_team()`
- Если настройки не заданы, письмо не отправляется, а содержимое печатается в stdout и пишется `warning` в лог
- `send_email_to_team()` собирает адреса всех `is_superuser` и `is_staff` пользователей (`src/common/utils/communications.py:112`)

**Отправляемые письма:**
- Подтверждение e-mail: шаблон `src/users/templates/users/mail_layouts/email_confirm_mail.html` (HTML-письмо, кнопка со ссылкой активации)
- Сброс пароля: шаблон `src/templates/registration/password_reset_email.html` (inline-стили, ссылка `password_reset_confirm`)

**Входящая почта:**
- Не обрабатывается: IMAP/POP3, вебхуков почтовых провайдеров нет

## Капча

**Сервис:**
- Локальная генерация, без внешних сервисов: `django-simple-captcha` 0.8.0
- Настройки в `src/doc_manager/settings.py:193`: длина 7, шрифт 26, `CAPTCHA_2X_IMAGE`, математический челлендж `captcha.helpers.math_challenge`, шум — `noise_arcs` + `noise_dots`
- Поле `captcha` подключается в `ProfileCreationForm` (`src/users/forms.py:72`) и автоматически убирается для форм в админке (`/admin/`) (`src/users/forms.py:96`)
- Маршруты для картинки/аудио: `path('captcha/', include('captcha.urls'))` (`src/doc_manager/urls.py:17`)
- Таблицы капчи создаются миграциями самого пакета; внешних ключей (reCAPTCHA/hCaptcha/Turnstile) в окружении нет

## Мониторинг и наблюдаемость

**Трекинг ошибок:**
- Не подключён (Sentry, Rollbar и аналоги отсутствуют)

**Логи:**
- Стандартный `logging` Django; логгер используется точечно — `src/common/utils/communications.py:11`
- Блок `LOGGING` в настройках не определён: работает конфигурация Django по умолчанию (вывод в консоль)
- Отладочная точка: `print()` вместо логгера в `Communications.send_email` (`src/common/utils/communications.py:58`) и в `DateUtils.get_current_datetime` (`src/common/utils/dates.py:39`)

## CI/CD и развёртывание

**Хостинг:**
- Не определён: конфигураций Docker, CI (GitHub Actions, GitLab CI), systemd, nginx нет
- Готовые точки входа: `src/doc_manager/wsgi.py`, `src/doc_manager/asgi.py`
- `README.md` описывает только локальный запуск: `env\Scripts\activate` → `cd src` → `python manage.py runserver`

**CI-пайплайн:**
- Отсутствует; линтер (`ruff`) и тесты (`manage.py test`) запускаются вручную

## Конфигурация окружения

**Ключевые переменные (читаются в `src/doc_manager/settings.py`):**
- `SECRET_KEY` — обязательна, иначе `ImproperlyConfigured`
- `DEBUG`, `ALLOWED_HOSTS`
- `DATABASE_NAME` либо `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
- `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `DEFAULT_FROM_EMAIL`
- `SITE_NAME`, `SITE_DESCRIPTION`
- `RUNNING_DEVELOPMENT_SERVER` — отключает принудительные production-настройки безопасности (`src/doc_manager/settings.py:40`)

**Где хранятся секреты:**
- Файл `src/.env` (существует в рабочей копии, в git не попадает — см. `.gitignore`: `.env`, `.env.local`)
- Шаблон переменных — `src/.env.example`; содержимое файлов окружения при анализе не читалось
- Значения по умолчанию для секретов в коде отсутствуют (кроме неинформативных: `noreply@example.com`, `Django Project`)

## Вебхуки и колбэки

**Входящие:**
- Вебхуков внешних сервисов нет
- Внутренние служебные эндпоинты: `GET /get-messages/` возвращает HTML-блок сообщений для HTMX (`src/doc_manager/views.py:13`, маршрут `src/doc_manager/urls.py:18`)
- CSRF-защита активна для всех POST-запросов (`CsrfViewMiddleware`, `src/doc_manager/settings.py:85`); HTMX-вход отдаёт `HX-Redirect` (`src/users/views.py:241`)

**Исходящие:**
- Только SMTP-доставка писем (см. раздел «Электронная почта»); HTTP-колбэков наружу нет

---

*Аудит интеграций: 2026-12-25*
