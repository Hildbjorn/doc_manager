# Соглашения о коде

**Дата анализа:** 2026-12-25

Проект — сгенерированный каркас `cdp.pyz` (Django 5.2, DRF, Bootstrap 5, HTMX, SCSS),
поверх которого строится доменное приложение «ДелоПоток». Соглашения ниже описывают
то, что реально используется в коде, и то, чего следует придерживаться в новом коде.

## Соглашения об именовании

**Файлы и модули:**
- `snake_case`, одно слово или короткая фраза: `admin_utils.py`, `context_processors.py`,
  `common_tags.py`, `token.py`, `managers.py`.
- Каждое приложение содержит стандартный набор модулей: `models.py`, `managers.py`,
  `forms.py`, `views.py`, `urls.py`, `admin.py`, `apps.py`, `tests.py`; сигналы —
  отдельным модулем `signals.py` (`src/users/signals.py`).
- Шаблоны: `app/templates/<app>/<page>.html` и переиспользуемые блоки в
  `app/templates/<app>/components/<block>.html` (`src/users/templates/users/components/`).
- SCSS-партиалы с префиксом `_`: `src/static/css/base/_typography.scss`,
  `src/static/css/components/_cards.scss`.

**Классы:**
- `PascalCase`. Представления-классы оканчиваются на `View`: `IndexView`
  (`src/home/views.py`), `AllUsersView`, `ProfileDeleteView` (`src/users/views.py`),
  `HealthView`, `MeView` (`src/api/views.py`).
- Формы оканчиваются на `Form`: `EmailAuthenticationForm`, `ProfileCreationForm`,
  `ProfileChangeForm`, `ProfileUpdateForm` (`src/users/forms.py`).
- Миксины оканчиваются на `Mixin` и лежат в `common`: `AdminImageMixin`,
  `AdminTimestampMixin`, `AdminBooleanMixin` (`src/common/admin_utils.py`).
- Утилиты — классы с `@staticmethod`, имя по существительному: `FileUtils`
  (`src/common/utils/files.py`), `TextUtils`, `DateUtils`, `Communications`.
- Модели — существительное в единственном числе: `Profile` (`src/users/models.py`).

**Функции и методы:**
- `snake_case`; вспомогательные функции уровня модуля — с ведущим подчёркиванием:
  `_activation_context`, `_send_activation_email` (`src/users/views.py`).
- Методы Django-протокола сохраняют оригинальные имена: `get_context_data`,
  `form_valid`, `get_success_url`, `test_func`, `save`, `delete`.
- Валидаторы форм — `clean_<field>` (`clean_nic_name` в `src/users/forms.py`).

**Переменные и константы:**
- Локальные — `snake_case`; константы — `UPPER_SNAKE`: `STANDART_APPS`,
  `THIRD_PARTY_APPS`, `CUSTOM_APPS` (`src/doc_manager/settings.py`),
  `ALERT_DISPLAY_DELAY` (`src/static/js/script.js`).
- Модельные поля — `snake_case`, `verbose_name` на русском: `nic_name`, `reg_number`,
  `date_joined` (`src/users/models.py`).

**URL-имена:**
- `snake_case` с префиксом домена: `profile_login`, `profile_signup`,
  `profile_delete_confirmation` (`src/users/urls.py`), `api_health`, `api_me`
  (`src/api/urls.py`), `index` (`src/home/urls.py`).
- Пространства имён (`app_name`) не задаются — имена плоские и должны быть уникальны
  в проекте. При добавлении доменных приложений рекомендуется ввести `app_name` и
  `namespace`, иначе конфликты имён неизбежны.

## Стиль кода

**Форматирование и линтер:**
- Инструмент — ruff. Конфигурация: `ruff.toml` в корне.
  - `target-version = "py311"`, `line-length = 88`.
  - `select = ["E", "F", "I", "B", "UP"]`, `ignore = ["E501", "B008"]`.
  - Исключены `.git`, `env`, `src/static`, `src/media`, `**/migrations/*`.
  - `[format] quote-style = "single"` — **одинарные кавычки** во всём Python-коде.
- Отступ — 4 пробела; многострочные вызовы и коллекции — с висячей запятой:
  ```python
  Communications.send_email_to_user(
      subject='Подтверждение E-mail',
      message=html_message,
      html_message=html_message,
      email=user.email,
  )
  ```
  (`src/users/views.py`)
- Команды: `ruff check .`, `ruff format .` (описаны в `README.md`).

**Порядок импортов:**
1. stdlib (`os`, `re`, `logging`, `pathlib`);
2. сторонние (`django`, `rest_framework`, `captcha`, `pytils`, `PIL`, `dotenv`);
3. локальные: абсолютные для межприложенческих импортов, относительные внутри приложения.

```python
from common.utils import Communications          # межприложение — абсолютный
from .forms import EmailAuthenticationForm       # внутри приложения — относительный
```
Порядок обеспечивается правилом `I` (isort) в ruff.

**Документирование:**
- Модульные docstring на русском в начале файла: `"""Утилиты для работы с файлами и изображениями."""`
  (`src/common/utils/files.py`).
- Классы и публичные методы утилит имеют краткий docstring на русском; методы
  представлений и моделей — по необходимости (`"""Регистрация нового пользователя."""`).
- Секции `settings.py` разделены баннерами-комментариями:
  `# ============================= БАЗОВЫЕ НАСТРОЙКИ =============================`.
- В шаблонах комментарии — `{% comment %} ... {% endcomment %}`
  (`src/templates/admin/base_site.html`); в JS/SCSS — `//` на русском.

**Структура модулей:**
- В `views.py` принято объявлять `__all__` кортежем публичных имён
  (`src/users/views.py`, `src/home/views.py`, `src/doc_manager/views.py`). В
  `src/api/views.py` этого нет — придерживайтесь варианта с `__all__`.
- Утилиты агрегируются в `src/common/utils/__init__.py` и импортируются как
  `from common.utils import FileUtils`.
- Конфигурация приложения — `apps.py` с русским `verbose_name`:
  `UsersConfig.verbose_name = 'Пользователи'` (`src/users/apps.py`),
  `HomeConfig.verbose_name = 'Главная страница'` (`src/home/apps.py`).
- Сигналы подключаются в `AppConfig.ready()`:
  ```python
  def ready(self):
      from . import signals  # noqa: F401
  ```
  (`src/users/apps.py`).

## Шаблоны представлений

**Классовые представления предпочтительны** для CRUD и списков; функциональные —
для простых страниц и обработчиков (`email_confirm_done`, `profile_activate` в
`src/users/views.py`; `get_messages`, `page_not_found_view` в `src/doc_manager/views.py`).

**Композиция миксинов:**
- Аутентификация — `LoginRequiredMixin`, права — `UserPassesTestMixin` с `test_func`:
  ```python
  class AllUsersView(UserPassesTestMixin, LoginRequiredMixin, ListView):
      model = Profile
      template_name = 'users/all_users.html'
      context_object_name = 'all_users'

      def test_func(self):
          return self.request.user.is_superuser
  ```
  (`src/users/views.py`)
- Порядок миксинов в проекте непоследователен (`SuccessMessageMixin` стоит и до, и
  после `LoginRequiredMixin`). Новый код пишите в порядке
  `PermissionMixin, LoginRequiredMixin, SuccessMessageMixin, GenericView`.
- Сообщения пользователю — через `messages.success/error/warning` и
  `SuccessMessageMixin.success_message`; текст сообщений на русском.
- Объект текущего пользователя получают через `get_object_or_404(Profile, pk=request.user.pk)`,
  а не через `self.request.user` напрямую, когда нужен queryset-объект.

**HTMX-эндпоинты:**
- Возвращают фрагмент шаблона (`render` партиала), а не полную страницу:
  `SignupModalView`, `LoginModalView` (`src/users/views.py`).
- Редирект из HTMX выполняется заголовком `HX-Redirect`:
  ```python
  response = HttpResponse()
  response['HX-Redirect'] = reverse('profile')
  return response
  ```
- Безопасность `next` проверяется через `url_has_allowed_host_and_scheme(...)`.

**DRF:**
- Только `APIView` с явным `get`; сериализаторы — `ModelSerializer` с
  `read_only_fields = fields` (`src/api/serializers.py`).
- Права задаются на уровне класса: `permission_classes = (IsAuthenticated,)`,
  публичный эндпоинт — `authentication_classes = ()`, `permission_classes = ()`
  (`src/api/views.py`).

## Формы

- Все формы — в `forms.py` приложения; виджеты и их `attrs` описываются инлайн.
- Bootstrap-классы задаются прямо в `attrs`: `'class': 'form-control floating'`,
  `form-check-input`, `form-control form-control-sm`.
- Явно задаётся `id` поля, если на него ссылается JS или верстка
  (`'id': 'image_field'` в `ProfileUpdateForm`).
- `Meta.model` + `Meta.fields` кортежем; `labels` на русском.
- Переопределение сообщений об ошибках: `error_messages={'unique': '...', 'invalid': '...'}`.
- Условное поведение формы — через `request` в `__init__`:
  ```python
  def __init__(self, *args, **kwargs):
      self.request = kwargs.pop('request', None)
      super().__init__(*args, **kwargs)
      if self.request and self.request.path.startswith('/admin/'):
          self.fields.pop('captcha', None)
  ```
  (`src/users/forms.py`); в админке request прокидывается через анонимный подкласс
  формы в `ProfileAdmin.get_form` (`src/users/admin.py`).
- Капча — `CaptchaField(widget=CaptchaTextInput(...))` на публичных формах регистрации.

## Шаблоны Django

**Наследование и блоки:**
- База — `src/templates/layout/base.html`; блоки: `title`, `meta_tags`, `content`,
  `extra_css`, `extra_js`.
- Страница начинается с:
  ```django
  {% extends 'layout/base.html' %}
  {% load static %}

  {% block title %}Личный кабинет{% endblock %}

  {% block meta_tags %}
    {% include 'layout/components/meta_tags.html' %}
  {% endblock %}
  ```
  (`src/users/templates/users/profile.html`)
- Композиция — только через `{% include %}` с параметрами
  `{% include 'users/components/avatar.html' with custom_class='...' %}`;
  `{% extends %}` используется исключительно для `layout/base.html`.

**Верстка форм:**
- Поля выводятся вручную, поле за полем, с фильтрами `django-widget-tweaks`
  (`add_class`, `attr`), лейбл — из `{{ form.field.label }}`:
  ```django
  {{ form.username|add_class:'form-control floating' }}
  <label for="{{ form.username.id_for_label }}">{{ form.username.label }}</label>
  <div class="form-text text-danger">{{ form.username.errors }}</div>
  ```
  (`src/templates/registration/login.html`)
- Ошибки формы — блок `alert alert-danger` для `form.non_field_errors` и
  `text-danger` для полей.
- В каждой форме `{% csrf_token %}`; формы с файлами — `enctype="multipart/form-data"`.

**Атрибуты и доступность:**
- HTMX: `hx-get`/`hx-post`, `hx-target="#modal-content"`, `hx-swap="innerHTML"`,
  `hx-indicator="#spinner_modal"`, `hx-trigger="click"`.
- Идентификаторы секций задаются и используются в тестах: `id="hero"`,
  `problems`, `features`, `how`, `roles`, `security`, `scale`, `faq`, `start`
  (`src/home/templates/home/components/`), `id="profile"`, `id="all_users"`.
- ARIA-атрибуты обязательны у интерактивных элементов: `aria-label`, `role="alert"`,
  `aria-live="assertive"`, `aria-controls` (`src/templates/layout/components/messages.html`,
  `src/templates/layout/header/header.html`).
- Иконки — Bootstrap Icons с классами отступов: `<i class="bi bi-save me-2"></i>Сохранить`.

**Типографика:**
- Тексты в шаблонах пишутся обычными пробелами, прямыми кавычками `"..."` и
  дефисом с пробелами вместо тире. Кавычки-ёлочки, тире, неразрывные пробелы,
  многоточие и диапазоны чисел расставляет `python tools/typograph.py`.
- В готовых шаблонах лежат реальные символы `U+00A0`, `U+202F`, `U+2009` —
  не заменяйте их обычными пробелами вручную: повторный прогон это вернёт,
  а CI-шаг «Типографика шаблонов» (`tools/typograph.py --check`) укажет
  файлы, которые ещё не обработаны.
- Модуль `src/common/typography.py` применяет `typus` только к текстовым
  узлам: теги, атрибуты, `script`/`style`/`pre`/`code` и конструкции Django
  (`{% %}`, `{{ }}`, `{% comment %}`, `{% verbatim %}`) остаются как есть.

**Тексты:**
- Весь пользовательский текст жёстко вписан по-русски в шаблоны и формы;
- `<html lang="ru">` (`src/templates/layout/base.html`).

## SCSS

- Архитектура из 5 слоёв, импортируемых в фиксированном порядке в
  `src/static/css/main.scss`:
  1. `abstracts/` — `_colors.scss`, `_variables.scss`;
  2. вендоры — `../bootstrap/scss/bootstrap`, иконки, шрифты;
  3. `base/` — `_root`, `_typography`, `_helpers`, `_htmx`;
  4. `components/` — `_header`, `_spinner`, `_buttons`, `_messages`, `_forms`, `_cards`;
  5. `layout/` — страницы (`_home.scss`).
- Новый компонент добавляется файлом `components/_<name>.scss` и строкой импорта в
  соответствующую секцию `main.scss`.
- Используется устаревший `@import` (не `@use`/`@forward`); следуйте существующему
  стилю, пока не будет выполнена миграция всего файла.
- Скомпилированный CSS лежит рядом и коммитится: `src/static/css/main.css`,
  `admin.css`, `chartjs.css`. Сборщика в репозитории нет (нет `package.json`,
  `gulpfile.js`, конфигов webpack) — CSS пересобирается вручную/внешним компилятором,
  после правок SCSS **обязательно** обновляйте `.css`.
- Bootstrap-исходники в `src/static/bootstrap/` — вендорная копия, не редактируется
  (исключена из ruff как `src/static`).

**JS:**
- `src/static/js/*.js` — ES6 без сборки: `const`/`let`, стрелочные функции,
  инициализация в `document.addEventListener('DOMContentLoaded', ...)`,
  переиспользуемые функции объявляются как `function name()`
  (`src/static/js/script.js`).
- Отступ — 2 пробела, точка с запятой обязательна, комментарии на русском.

## Обработка ошибок

**Валидация — на уровне форм.** Пользовательские ошибки формулируются в
`clean_<field>` и `error_messages`, а не в представлениях:
```python
if queryset.exists():
    raise forms.ValidationError(f"Ник '{nic_name}' уже существует.")
```
(`src/users/forms.py`)

**Сообщения пользователю — через `messages`.** Ошибка доступа и результат операции
сообщаются через `messages.error/warning/success`, а не через HTTP-код или исключение:
```python
messages.error(request, 'У вас нет прав для выполнения этого действия.')
return redirect('all_users')
```
(`src/users/views.py`)

**Исключения:**
- Узкие кортежи типов при разборе внешних данных:
  `except (TypeError, ValueError, OverflowError, Profile.DoesNotExist):`
  (`profile_activate` в `src/users/views.py`).
- Программные ошибки — `ValueError` с русским сообщением
  (`src/users/managers.py`, `src/common/utils/text.py`) и `ImproperlyConfigured`
  для отсутствующего `SECRET_KEY` (`src/doc_manager/settings.py`).
- Обёртка с сохранением причины: `raise RuntimeError(...) from exc`
  (`src/common/utils/files.py`).
- Файловые операции «мягко» глотают `OSError`: `except OSError: pass`
  (`Profile.delete` в `src/users/models.py`, `FileUtils.remove_empty_dirs`).
- Отправка почты не ломает сценарий: `send_email_to_user` вызывает
  `send_email(..., fail_silently=True)` и логирует ошибку
  (`src/common/utils/communications.py`).
- Широкий `except Exception` допускается только в утилитах и всегда с логированием
  либо фолбэком (`FileUtils.set_correct_file_path`, `Communications.send_email`).

**HTTP-ошибки:**
- 404 — кастомный `handler404 = 'doc_manager.views.page_not_found_view'`
  (`src/doc_manager/urls.py`), шаблон `src/templates/layout/404.html`.
- Отказ в доступе — страница `src/templates/layout/access_denied.html`
  (возвращается из `ProfileDeleteView.get`).
- DRF-ошибки отдаются стандартными обработчиками DRF; кастомизации нет.

**Логирование:**
- Настроенного `LOGGING` в `src/doc_manager/settings.py` нет — работает дефолтная
  конфигурация Django.
- В утилитах используется модульный логгер `logging.getLogger(__name__)` с русскими
  сообщениями и `extra={...}` (`src/common/utils/communications.py`).
- `print()` встречается как отладочный вывод (`DateUtils.get_current_datetime`,
  `Communications.send_email` при отсутствии настроек) — для нового кода используйте
  логгер, а не `print`.

## Интернационализация (i18n)

**Конфигурация** (`src/doc_manager/settings.py`):
- `USE_I18N = True`, `LANGUAGE_CODE = 'ru'`, `TIME_ZONE = 'Europe/Moscow'`, `USE_TZ = True`;
- `LANGUAGES = [('ru', 'Русский'), ('en', 'English')]`;
- `LOCALE_PATHS = [BASE_DIR / 'locale']`;
- `django.middleware.locale.LocaleMiddleware` включён в `MIDDLEWARE`.

**Фактическое состояние:**
- Каталог `src/locale/` содержит только `.gitkeep` — файлов `.po`/`.mo` нет, переводы
  не собираются и не применяются.
- `gettext_lazy` используется точечно: `src/users/models.py` (`_('E-mail')`) и
  `src/users/managers.py` (`_('The Email must be set')` и сообщения `ValueError`).
- Весь остальной текст (verbose_name, labels, сообщения, шаблоны) — литералы на русском
  без обёртки в `_()`.

**Правило для нового кода:**
- Русские литералы в шаблонах и формах допустимы (соответствует текущей практике).
- Для моделей и кода, который может быть переиспользован, оборачивайте строки в
  `gettext_lazy as _` — так уже сделано в `users`.
- При появлении реального перевода `locale/` наполняется через
  `python manage.py makemigrations`/`makemessages` и `.po` коммитятся.

## Настройки и конфигурация

- Настройки читаются из окружения через `python-dotenv`:
  `load_dotenv(dotenv_path=BASE_DIR / '.env')` (`src/doc_manager/settings.py`).
- `src/.env` присутствует (не читать и не коммитить), `src/.env.example` —
  шаблон переменных.
- Списки приложений собираются конкатенацией:
  `INSTALLED_APPS = STANDART_APPS + THIRD_PARTY_APPS + CUSTOM_APPS`
  (`STANDART_APPS` — опечатка в исходнике, сохраняется как есть).
- Двухрежимная БД: при заданном `DB_ENGINE` — конфиг PostgreSQL из `DB_*`, иначе SQLite
  (`src/doc_manager/settings.py`).
- Секреты и настройки почты — только через env; `EMAIL_BACKEND` по умолчанию console
  при `DEBUG`.

## Чего избегать

- Не смешивайте `print()` и `logger` в новом коде — только `logger`.
- Не добавляйте бизнес-логику в `views.py` без выноса в `services`/утилиты: сейчас
  вся логика активации и писем живёт в представлениях (`_send_activation_email`).
- Не размещайте русские verbose_name без `_()` в новых моделях, если модель
  претендует на переиспользование.
- Не редактируйте `src/static/bootstrap/**` и `src/static/css/bootstrap-icons.css`.
- Не вызывайте `save()` модели дважды без необходимости — в `Profile.save` уже есть
  повторное сохранение после ресайза аватара (`src/users/models.py`).

---

*Анализ соглашений: 2026-12-25*
