"""Типографика HTML-шаблонов: кавычки, тире, неразрывные пробелы.

Правила расставляет библиотека ``typus`` (``RuQuotes`` + ``EnRuExpressions``).
Этот модуль отделяет от разметки только текстовые узлы, чтобы не испортить
теги, их атрибуты и конструкции шаблонизатора Django.
"""

from __future__ import annotations

import re
from typing import Final

from typus import ru_typus

_SKIP_TAGS: Final = ('script', 'style', 'pre', 'code', 'textarea')
_BLOCK_TAGS: Final = (
    ('{% verbatim', 'verbatim'),
    ('{% comment', 'comment'),
)
_TAG_NAME_RE: Final = re.compile(r'<\s*(/?)\s*([a-zA-Z][a-zA-Z0-9-]*)')
_WHITESPACE_RE: Final = re.compile(r'[ \t\r\n\f\v]+')
_ASCII_WHITESPACE: Final = ' \t\r\n\f\v'
_SPECIAL_STARTS: Final = ('{%', '{{', '{#', '<!--')


def typograph_text(text: str) -> str:
    """Типографирует строку без разметки, сохраняя края.

    Внутренние переводы строк и отступы схлопываются в один пробел: иначе
    неразрывные пробелы не поставить на стыке строк, а HTML всё равно
    показывает такой пробел как обычный.
    """
    core = text.strip(_ASCII_WHITESPACE)
    if not core:
        return text

    lead = text[: len(text) - len(text.lstrip(_ASCII_WHITESPACE))]
    trail = text[len(text.rstrip(_ASCII_WHITESPACE)) :]
    normalized = _WHITESPACE_RE.sub(' ', core)
    return f'{lead}{ru_typus(normalized)}{trail}'


def typograph_html(html: str) -> str:
    """Типографирует текстовые узлы HTML, не трогая разметку."""
    parts: list[str] = []
    index = 0
    size = len(html)

    while index < size:
        if html.startswith('{%', index):
            index = _copy_django_tag(html, index, parts)
        elif html.startswith('{{', index):
            index = _copy_until(html, index, '}}', parts)
        elif html.startswith('{#', index):
            index = _copy_until(html, index, '#}', parts)
        elif html.startswith('<!--', index):
            index = _copy_until(html, index, '-->', parts)
        elif html[index] == '<' and _looks_like_tag(html, index):
            index = _copy_tag(html, index, parts)
        else:
            index = _copy_text(html, index, parts)

    return ''.join(parts)


def _copy_until(html: str, index: int, terminator: str, parts: list[str]) -> int:
    """Копирует фрагмент до терминатора включительно."""
    found = html.find(terminator, index + 2)
    end = len(html) if found == -1 else found + len(terminator)
    parts.append(html[index:end])
    return end


def _copy_django_tag(html: str, index: int, parts: list[str]) -> int:
    """Копирует тег Django; блоки verbatim и comment оставляет как есть."""
    end = _copy_until(html, index, '%}', parts)
    tag = html[index:end]
    block = next(
        (name for prefix, name in _BLOCK_TAGS if tag.startswith(prefix)),
        None,
    )
    if block is None:
        return end

    close = html.lower().find(f'{{% end{block}', end)
    if close == -1:
        return end

    close_end = html.find('%}', close)
    close_end = len(html) if close_end == -1 else close_end + 2
    parts.append(html[end:close_end])
    return close_end


def _looks_like_tag(html: str, index: int) -> bool:
    """Отличает начало тега от знака «меньше» в тексте."""
    if index + 1 >= len(html):
        return False
    nxt = html[index + 1]
    return nxt.isalpha() or nxt in '/!?'


def _find_tag_end(html: str, index: int) -> int:
    """Ищет закрывающую скобку тега, пропуская кавычки атрибутов."""
    quote = ''
    position = index + 1
    while position < len(html):
        char = html[position]
        if quote:
            if char == quote:
                quote = ''
        elif char in '"\'':
            quote = char
        elif char == '>':
            return position + 1
        position += 1
    return len(html)


def _copy_tag(html: str, index: int, parts: list[str]) -> int:
    """Копирует тег; содержимое script/style/pre/code/textarea не трогает."""
    end = _find_tag_end(html, index)
    tag = html[index:end]
    parts.append(tag)

    match = _TAG_NAME_RE.match(tag)
    if not match or match.group(1):
        return end

    name = match.group(2).lower()
    if name not in _SKIP_TAGS:
        return end

    close = re.search(rf'</\s*{name}\s*>', html[end:], re.IGNORECASE)
    if not close:
        return end

    close_end = end + close.end()
    parts.append(html[end:close_end])
    return close_end


def _copy_text(html: str, index: int, parts: list[str]) -> int:
    """Копирует и типографирует текстовый узел до следующей разметки."""
    end = index
    size = len(html)

    while end < size:
        if html[end] == '<' and _looks_like_tag(html, end):
            break
        if html.startswith(_SPECIAL_STARTS, end):
            break
        end += 1

    if end == index:
        parts.append(html[index])
        return index + 1

    parts.append(typograph_text(html[index:end]))
    return end
