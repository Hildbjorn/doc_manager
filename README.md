# ДелоПоток

Журнал учёта входящих, исходящих и внутренних документов с регистрацией,
поиском, резолюциями и контролем поручений. Проект рассчитан на подразделение
организации и развивается до общей системы с филиалами.

## Что уже есть

- Django 5.2, кастомная модель пользователя `users.Profile`, вход по e-mail;
- регистрация с подтверждением почты и капчей, профиль, сброс пароля;
- REST API: `GET /api/health/` и `GET /api/me/`;
- адаптивный лендинг продукта: журнал, поручения, роли, безопасность, вопросы;
- фирменный логотип и фавиконы в `src/static/img/`;
- Bootstrap 5, Bootstrap Icons, HTMX и шрифт Roboto локально, без CDN;
- стили на SCSS, собираются в `src/static/css/main.css`;
- тесты и линтер ruff.

Доменные приложения журнала (`documents`, `assignments`, `correspondents`)
появятся на следующих этапах. Концепция и границы проекта описаны в
`.planning/PROJECT.md`, карта кодовой базы — в `.planning/codebase/`.

## Планируемый функционал

**Первый этап — журнал**

- регистрация входящих, исходящих и внутренних документов;
- настраиваемая нумерация: шаблон, префикс, индекс дела, сброс по году;
- справочники корреспондентов, видов документов и номенклатуры дел;
- сканы и PDF: прикрепление, просмотр и печать в браузере;
- поиск и фильтры по реквизитам, сохранённые выборки;
- печать регистрационной карточки и журнала за период;
- импорт существующего журнала из Excel;
- роли, грифы доступа, журнал действий;
- сводка: документы на исполнении и просроченные поручения.

**Второй этап — поручения**

- резолюции руководителя;
- поручения с исполнителями, сроками и подзадачами;
- отчёт исполнителя, приёмка или возврат на доработку;
- контроль сроков и отчёты по исполнительской дисциплине.

**Дальше**

- номенклатура дел и архив, версии файлов;
- PostgreSQL и полнотекстовый поиск, распознавание текста сканов;
- филиалы, кросс-филиальный доступ, API для интеграций.

## Быстрый старт

```bash
# Windows
env\Scripts\activate
# Linux / macOS
source env/bin/activate

cd src
python manage.py runserver
```

Сайт: <http://127.0.0.1:8000/>, админ-панель:
<http://127.0.0.1:8000/admin/>.

Если база ещё не создана:

```bash
cd src
python manage.py migrate
python manage.py createsuperuser
```

## Настройки

Параметры читаются из `src/.env` (образец — `src/.env.example`):

- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`;
- `DATABASE_NAME` для SQLite или блок `DB_*` для PostgreSQL;
- `SITE_NAME`, `SITE_DESCRIPTION` — название и описание в интерфейсе;
- `EMAIL_*` для отправки писем.

В режиме отладки письма печатаются в консоль. Для production укажите
SMTP-параметры и `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`.

## PostgreSQL

SQLite подходит для разработки и небольшого подразделения. При росте нагрузки:

1. установите драйвер: `python -m pip install "psycopg[binary]"`;
2. заполните `DB_*` в `src/.env`;
3. выполните `python manage.py migrate`.

Код приложения не должен использовать SQLite-специфичные возможности. Переход
на PostgreSQL также включает полнотекстовый поиск по документам.

## Структура

```text
src/
├── manage.py
├── doc_manager/          # настройки и маршруты
├── common/               # утилиты, файлы, даты, почта
├── users/                # пользователи, вход, профиль
├── home/                 # лендинг и его секции
├── api/                  # REST API
├── templates/            # общие шаблоны и layout
│   └── layout/           # шапка, подвал, компоненты
├── static/
│   ├── css/              # SCSS-исходники и собранный main.css
│   ├── js/               # script.js, chartjs-init.js
│   └── img/              # логотип и фавиконы
├── locale/               # переводы
└── media/                # загруженные файлы
```

Лендинг собирается из секций в `src/home/templates/home/components/`:
`hero`, `problems`, `features`, `workflow`, `roles`, `security`, `scale`,
`faq`, `cta`.

## Стили

Исходники SCSS лежат в `src/static/css/`:

- `abstracts/` — палитра и переменные;
- `base/` — типографика, корневые стили, помощники;
- `components/` — шапка, подвал, кнопки, формы, карточки, сообщения;
- `layout/_home.scss` — лендинг.

Сборка в один файл:

```bash
python -m pip install libsass
python -c "import sass; open('src/static/css/main.css', 'w', encoding='utf-8').write(sass.compile(filename='src/static/css/main.scss'))"
```

## Тесты и линтер

```bash
cd src
python manage.py test
```

Проверяются главная страница, вход, регистрация, профиль и API.

```bash
python -m pip install ruff
ruff check .
ruff format .
```

Правила — в `ruff.toml` в корне проекта.

## Документация проекта

- `.planning/PROJECT.md` — концепция, требования, границы и ключевые решения;
- `.planning/codebase/` — стек, архитектура, структура, соглашения, тесты,
  технический долг;
- `docs/NEW_PROJECT_CHECKLIST.md` — чек-лист, по которому агент ведёт запуск
  разработки: разбор шаблона, интервью, концепция в `PROJECT.md`, карта кода,
  решения до первой модели и первый вертикальный срез;
- `README.md` — запуск и текущее состояние.

## Полезные команды

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic
```
