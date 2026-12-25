# Паттерны тестирования

**Дата анализа:** 2026-12-25

## Тестовый фреймворк

**Раннер:**
- Стандартный Django test runner (`django.test.runner.DiscoverRunner`), поверх
  `unittest`. Файлы называются `tests.py` внутри приложений.
- Версия Django: 5.2.20 (`requirements.txt`), Python 3.11+ (`ruff.toml`).
- Конфигурации pytest нет: не найдено `pytest.ini`, `tox.ini`, `setup.cfg`,
  `pyproject.toml`, `conftest.py`, файлов `test_*.py` / `*_test.py`.

**Библиотека утверждений:**
- `unittest.TestCase`-ассерты Django: `assertEqual`, `assertIn`, `assertContains`;
  используется штатный клиент `django.test.Client` (`self.client`).
- Никаких сторонних assertion-библиотек (`pytest`, `factory_boy`, `freezegun`) нет.

**Команды запуска:**
```bash
# из каталога src/
python manage.py test                 # все тесты проекта
python manage.py test users api home  # только приложения с тестами
python manage.py test users.tests.AuthenticationTests.test_login_page_renders
python manage.py test --keepdb -v 2   # переиспользовать тестовую БД, подробный вывод
```
Команда задокументирована в `README.md` («Тесты» → `cd src && python manage.py test`).

**Тестовые настройки:**
- `src/manage.py` жёстко задаёт `DJANGO_SETTINGS_MODULE = 'doc_manager.settings'`,
  поэтому тесты идут на боевых настройках из `src/doc_manager/settings.py`.
- Отдельный модуль `src/doc_manager/test_settings.py` существует:
  ```python
  from .settings import *  # noqa: F401,F403

  DATABASES = {
      'default': {
          'ENGINE': 'django.db.backends.sqlite3',
          'NAME': BASE_DIR / 'test_db_temp.sqlite3',
      }
  }
  ```
  но **нигде не подключается** (единственное упоминание — `per-file-ignores` в
  `ruff.toml`). Чтобы его использовать, нужен явный флаг:
  `python manage.py test --settings=doc_manager.test_settings`.
- Следствие: тесты требуют наличия `src/.env` с `SECRET_KEY`, иначе `settings.py`
  бросает `ImproperlyConfigured` и тесты не стартуют.
- Если в окружении задан `DB_ENGINE`, тесты пойдут на PostgreSQL-конфигурацию — для
  локального прогона нужен SQLite (`test_settings` или пустой `DB_ENGINE`).
- Тестовая БД для SQLite создаётся в памяти; `test_db_temp.sqlite3` из
  `test_settings.py` — имя-заглушка, файл не создаётся. Учтите, что
  `test_db_temp.sqlite3` **не** в `.gitignore` (там только `db.sqlite3`).

## Организация тестовых файлов

**Расположение:**
- По одному `tests.py` в корне приложения: `src/users/tests.py`, `src/api/tests.py`,
  `src/home/tests.py`.
- Отдельного пакета `tests/` с разбивкой по модулям нет; директорий
  `tests/factories.py`, `tests/fixtures/` нет.

**Именование:**
- Модуль — `tests.py`; класс — `<Area>Tests` (`AuthenticationTests`, `ApiTests`,
  `HomePageTests`); методы — `test_<что_проверяется>` на английском:
  `test_login_page_renders`, `test_me_requires_authentication`.
- Docstring класса/модуля — на русском:
  ```python
  """Тесты API."""

  class ApiTests(TestCase):
      """Проверки эндпоинтов /api/."""
  ```
  (`src/api/tests.py`)

**Текущий объём:** 3 тест-класса, 8 тестовых методов:
| Файл | Класс | Тестов |
|------|-------|--------|
| `src/home/tests.py` | `HomePageTests` | 2 |
| `src/users/tests.py` | `AuthenticationTests` | 3 |
| `src/api/tests.py` | `ApiTests` | 3 |

## Структура теста

**Организация сьюты (фактический паттерн):**
```python
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthenticationTests(TestCase):
    """Базовые сценарии входа и профиля."""

    @classmethod
    def setUpTestData(cls):
        cls.password = 'test-pass-12345'
        cls.user = User.objects.create_user(
            email='user@example.com',
            password=cls.password,
            is_active=True,
        )

    def test_login_page_renders(self):
        response = self.client.get(reverse('profile_login'))
        self.assertEqual(response.status_code, 200)
```
(`src/users/tests.py`)

**Паттерны:**
- Подготовка данных — `setUpTestData` на уровне класса (кэшируется между тестами);
  в `src/api/tests.py` пользователь создаётся прямо в тесте, т.к. нужен только одному
  кейсу.
- Пользователь создаётся через менеджер модели:
  `User.objects.create_user(email=..., password=..., is_active=True)`. Обратите
  внимание: `is_active` по умолчанию `False` (`src/users/models.py`), поэтому в тестах
  его выставляют явно.
- Аутентификация в тестах — `self.client.force_login(self.user)`, без прогонки формы
  логина.
- Утверждения — сначала статус-код, затем содержимое:
  `assertEqual(response.status_code, 200)`, `assertContains(response, 'id="hero"')`,
  `response.json()['status']`.
- URL получают через `reverse(...)` (`users`, `home`) или пишут литералом
  (`'/api/health/'`, `'/api/me/'` в `src/api/tests.py`) — **предпочтителен `reverse`**,
  как в остальных файлах.
- Проверка отказов — `assertIn(response.status_code, (401, 403))` для неаутентифицированного
  доступа (`src/api/tests.py`).

## Мокирование

**Фреймворк:** не используется. `unittest.mock`, `override_settings`, `patch` в
тестах не встречаются.

**Что мокать (рекомендации для нового кода):**
- Внешние вызовы почты — `django.core.mail.outbox` вместо мока:
  ```python
  from django.core import mail
  ...
  self.assertEqual(len(mail.outbox), 1)
  ```
  Для этого в тестовом прогоне нужен `EMAIL_BACKEND` = locmem
  (`django.core.mail.backends.locmem.EmailBackend`); сейчас явно не задан, но при
  `DEBUG` используется console-бэкенд (`src/doc_manager/settings.py`).
- Работа с файлами и Pillow — `tempfile.TemporaryDirectory()` + `override_settings(MEDIA_ROOT=...)`.
- Время — `unittest.mock.patch` для `timezone.now` или передача даты параметром.

**Что не мокать:**
- ORM и БД — тесты идут на реальной тестовой БД; используйте `setUpTestData`.
- Формы и представления — проверяйте целиком через `self.client`.

## Покрытие

**Требования:** порог покрытия не задан, метрики не собираются.
`coverage`/`pytest-cov` в `requirements.txt` отсутствуют; при этом `.gitignore`
уже игнорирует `.coverage`, `htmlcov/`, `.pytest_cache/` — задел под покрытие есть.

**Что реально покрыто:**
- `src/home/tests.py`: рендер главной (`reverse('index')` → 200), наличие секции
  `id="hero"`, продуктовых секций лендинга (`problems`, `features`, `how`,
  `roles`, `security`, `scale`, `faq`, `start`), фирменного логотипа и названия.
- `src/users/tests.py`: рендер страниц входа (`profile_login`) и регистрации
  (`profile_signup`), доступ авторизованного пользователя к `profile`.
- `src/api/tests.py`: публичность `/api/health/` (`status == 'ok'`), обязательность
  аутентификации для `/api/me/`, возврат e-mail текущего пользователя.

**Просмотр покрытия (после установки coverage):**
```bash
python -m pip install coverage
coverage run --source=. manage.py test
coverage report -m
coverage html   # отчёт в htmlcov/
```

## Типы тестов

**Юнит/интеграционные (в терминах Django):** только `django.test.TestCase` —
интеграционные проверки через HTTP-клиент. Изоляция — транзакцией на каждый тест.

**E2E:** не используются (нет Playwright/Selenium/`LiveServerTestCase`).

**Смоук API:** `HealthView` покрыт как смоук-эндпоинт; договорного тестирования схемы
(OpenAPI/DRF-spectacular) нет.

## Пробелы в покрытии

**Критично (высокий риск):**
- Регистрация `POST /account/signup/` и HTMX `POST /account/signup-modal/`:
  не проверены капча, `is_active=False` после создания, отправка письма активации,
  текст сообщений (`SignUpView`, `SignupModalView` в `src/users/views.py`).
- Активация по ссылке `profile_activate` (`src/users/views.py`) — успешная и
  «просроченный/битый токен» ветки, включая `TokenGenerator`
  (`src/users/token.py`).
- Сброс пароля `CustomPasswordResetView` — отправка письма и защита от перечисления
  e-mail (`src/users/views.py`).
- Права: `AllUsersView` (`test_func` → только суперпользователь),
  `DeleteAllInactiveUsersView`, запрет удаления суперпользователя
  (`ProfileDeleteView`, `SuperuserDeleteDenied`).
- Обновление профиля `ProfileUpdateView` — валидация `clean_nic_name` (уникальность
  псевдонима) и `email` unique (`src/users/forms.py`).

**Средне:**
- Модель `Profile`: автогенерация `nic_name` из e-mail и разрешение коллизий
  (`Profile.save`), `__str__`, `Meta.ordering` (`src/users/models.py`).
- Сигналы удаления аватара (`src/users/signals.py`).
- Утилиты `common`: `FileUtils.resize_and_crop_image`, `TextUtils.*`,
  `DateUtils.*`, `Communications.send_email` (`src/common/utils/`) — ни одного теста,
  приложение `common` не покрыто вовсе.
- Сериализатор `ProfileSerializer` — состав и `read_only` полей
  (`src/api/serializers.py`); проверяется только `email`.
- Кастомная 404 (`handler404` в `src/doc_manager/urls.py`, `layout/404.html`) и
  страница `layout/access_denied.html`.

**Низко:**
- Шаблонные теги `src/common/templatetags/common_tags.py` (`ru_pluralize`,
  `format_number`, `query_transform`, `template_exists`).
- Контекст-процессор `site_context` (`src/common/context_processors.py`).
- Админ-миксины `src/common/admin_utils.py`.

**Технические долги тестирования:**
- `src/doc_manager/test_settings.py` не подключён — изоляция тестовой БД фактически
  не работает; каждый разработчик зависит от локального `.env`.
- Нет фабрик/фикстур: пароль `'test-pass-12345'` и e-mail дублируются литералами в
  `src/users/tests.py` и `src/api/tests.py`.
- Нет CI: каталог `.github/` отсутствует, тесты и `ruff` запускаются вручную.
- Нет проверки `ruff` в рамках тестового прогона (отдельная команда `ruff check .`).
- Тесты в `src/api/tests.py` используют «магические» URL-литералы вместо `reverse`.

**Правило для нового кода:** каждый новый view/form/model доменного приложения
получает как минимум один тест на успешный сценарий и один — на отказ в доступе;
тесты живут в `tests.py` соответствующего приложения (при росте — миграция на пакет
`tests/` с `tests/test_views.py`, `tests/test_forms.py`).

---

*Анализ тестирования: 2026-12-25*
