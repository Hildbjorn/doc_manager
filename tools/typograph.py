"""Прогоняет типографику по HTML-шаблонам проекта.

Запуск из корня репозитория:

    python tools/typograph.py          # переписать файлы
    python tools/typograph.py --check  # только проверить (используется в CI)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

from common.typography import typograph_html  # noqa: E402

DEFAULT_GLOB = 'src/**/*.html'
EXCLUDED_DIRS = {'.git', 'media', 'node_modules', 'static'}


def find_templates() -> list[Path]:
    """Возвращает HTML-шаблоны проекта без статики и загруженных файлов."""
    return sorted(
        path
        for path in PROJECT_ROOT.glob(DEFAULT_GLOB)
        if path.is_file() and not EXCLUDED_DIRS & set(path.parts)
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='Типографика текстов в HTML-шаблонах.',
    )
    parser.add_argument(
        'paths',
        nargs='*',
        help='Файлы или каталоги; по умолчанию все шаблоны в src/.',
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='Не менять файлы, а вернуть код 1, если нужна типографика.',
    )
    args = parser.parse_args(argv)

    if args.paths:
        files = [
            path if path.is_absolute() else PROJECT_ROOT / path
            for path in map(Path, args.paths)
        ]
    else:
        files = find_templates()

    changed: list[Path] = []
    for path in files:
        source = path.read_bytes().decode('utf-8')
        result = typograph_html(source)
        if result == source:
            continue
        changed.append(path)
        if not args.check:
            path.write_bytes(result.encode('utf-8'))

    for path in changed:
        print(path.relative_to(PROJECT_ROOT))

    if args.check and changed:
        print(f'\nНужна типографика: {len(changed)} файл(ов).')
        print('Запустите: python tools/typograph.py')
        return 1

    if not args.check:
        print(f'Обновлено файлов: {len(changed)}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
