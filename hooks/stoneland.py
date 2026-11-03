import re
from html import escape

# ── Подзаголовок-описание под H1 и фильтр `plain` для шаблонов ──
# Подзаголовок — из front matter `description:`.
# `plain` убирает эмодзи в начале названия (в меню они остаются, в крошках и шапке — нет).

LEAD = re.compile(r'^[^\w\s«"(]+\s+')


def plain(title):
    return LEAD.sub('', str(title or ''))


def on_env(env, **kw):
    env.filters['plain'] = plain
    return env


def on_page_content(html, page, **kw):
    d = page.meta.get('description')
    if not d or '</h1>' not in html:
        return html
    i = html.index('</h1>') + 5
    return html[:i] + f'<p class="sl-desc">{escape(d)}</p>' + html[i:]
