"""Тесты типографики HTML-шаблонов."""

from django.test import SimpleTestCase

from common.typography import typograph_html, typograph_text

MDASH = '\u202f—\u2009'
NBSP = '\u00a0'


class TypographTextTests(SimpleTestCase):
    """Правила типографики на строках без разметки."""

    def test_dash_becomes_mdash(self):
        self.assertEqual(typograph_text('Слово - слово'), f'Слово{MDASH}слово')

    def test_short_word_glued_to_next(self):
        self.assertEqual(typograph_text('и да'), f'и{NBSP}да')

    def test_number_glued_to_word(self):
        self.assertEqual(
            typograph_text('3 направления'),
            f'3{NBSP}направления',
        )

    def test_quotes_become_guillemets(self):
        self.assertEqual(typograph_text('"ёлочки"'), '«ёлочки»')

    def test_nested_quotes(self):
        result = typograph_text('"внешние "внутренние" слова"')
        self.assertIn('«', result)
        self.assertIn('„', result)
        self.assertIn('“', result)

    def test_ellipsis(self):
        self.assertEqual(typograph_text('Загрузка...'), 'Загрузка…')

    def test_number_range_gets_en_dash(self):
        self.assertIn('3–5', typograph_text('срок 3-5 дней'))

    def test_idempotent(self):
        once = typograph_text('Слово - слово и "цитата"...')
        self.assertEqual(typograph_text(once), once)

    def test_edges_preserved(self):
        self.assertEqual(typograph_text('\n  и да \n'), f'\n  и{NBSP}да \n')

    def test_empty_and_spaces(self):
        self.assertEqual(typograph_text('   '), '   ')
        self.assertEqual(typograph_text(''), '')


class TypographHtmlTests(SimpleTestCase):
    """Разметку, атрибуты и код типографика не меняет."""

    def test_tags_and_attributes_untouched(self):
        html = '<p class="a-b" data-x="1 - 2">Текст - текст</p>'
        result = typograph_html(html)
        self.assertIn('<p class="a-b" data-x="1 - 2">', result)
        self.assertNotIn('Текст - текст', result)
        self.assertIn(MDASH, result)

    def test_script_style_pre_code_untouched(self):
        html = (
            '<script>const a = "x" - 1;</script>'
            '<style>.a { color: red; }</style>'
            '<pre>код - код</pre>'
            '<code>a - b</code>'
        )
        self.assertEqual(typograph_html(html), html)

    def test_django_tags_untouched(self):
        html = '{% if a %}{{ user.name }} и да{% endif %}'
        result = typograph_html(html)
        self.assertIn('{% if a %}', result)
        self.assertIn('{{ user.name }}', result)
        self.assertIn(f'и{NBSP}да', result)

    def test_django_comment_untouched(self):
        html = '{% comment %}Текст - текст{% endcomment %}'
        self.assertEqual(typograph_html(html), html)

    def test_django_verbatim_untouched(self):
        html = '{% verbatim %}{{ "a" - 1 }}{% endverbatim %}'
        self.assertEqual(typograph_html(html), html)

    def test_html_comment_untouched(self):
        html = '<!-- Текст - текст -->'
        self.assertEqual(typograph_html(html), html)

    def test_structure_and_newlines_preserved(self):
        html = '\n  <div>\n    <p>и да</p>\n  </div>\n'
        result = typograph_html(html)
        self.assertTrue(result.startswith('\n  <div>\n'))
        self.assertTrue(result.endswith('\n  </div>\n'))

    def test_less_than_in_text_is_not_a_tag(self):
        self.assertEqual(
            typograph_html('5 < 6 и да'),
            f'5 < 6{NBSP}и{NBSP}да',
        )
