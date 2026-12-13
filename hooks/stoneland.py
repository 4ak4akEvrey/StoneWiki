import re
from html import escape

# ── Подзаголовок-описание под H1 и фильтр `plain` для шаблонов ──
# Подзаголовок — из front matter `description:`.
# `plain` убирает эмодзи в начале названия (для крошек, шапки и соседних страниц).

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


# Порядок соответствует сетке спрайта в wiki-pixel-icons.css.
NAV_ICONS = {
    emoji.replace('\ufe0f', ''): index
    for index, emoji in enumerate(
        '🧭 🏠 🌱 🎯 🎭 🌡️ 🎵 ⚔️ 📋 🧑 ⛏️ 🌿 🐈 🐸 👹 🔥 🏰 🏗️ 💰 🗺️ 📜 🌾 🚿 ❓ 🍲 🍵 🌍 🛡️ 🧬 📖'
        .split()
    )
}

_NAV_ICON_PREFIX = re.compile(
    r'(?P<prefix>'
    r'<(?:a|label)\b[^>]*\bclass="md-nav__link(?:\s[^"]*)?"[^>]*>\s*'
    r'<span class="md-ellipsis">\s*'
    r'|<label\b[^>]*\bclass="md-nav__title"[^>]*>\s*'
    r'<span class="md-nav__icon md-icon"></span>\s*'
    r')(?P<emoji>\S+)[ \t]+'
)


# Для вкладок нужны отдельные PNG. У главной страницы остаётся логотип.
TAB_ICONS = {
    '🧭': 'compass', '🌱': 'sprout', '🎯': 'target', '🎭': 'theatre',
    '🌡': 'temperature', '🎵': 'music', '📋': 'overview', '🧑': 'human',
    '⛏': 'dwarf', '🌿': 'elf', '🐈': 'khajiit', '🐸': 'mongrel',
    '👹': 'ogre', '🔥': 'tiefling', '🏗': 'construction', '💰': 'economy',
    '🗺': 'map', '📜': 'contracts', '🚿': 'watering-can', '❓': 'faq',
    '🍵': 'tea', '🌍': 'world', '🛡': 'shield', '🧬': 'ancestry', '📖': 'book',
}


def _browser_tab(output):
    """Keep the navigation symbol out of the tab text and use its pixel icon."""
    title = re.search(r'<title>(\S+) ', output)
    if not title:
        return output
    symbol = title[1].replace('\ufe0f', '')
    if symbol not in NAV_ICONS:
        return output
    output = output[:title.start(1)] + output[title.end():]
    icon = TAB_ICONS.get(symbol)
    if icon:
        output = output.replace('assets/images/favicon.png"', f'assets/images/tab-{icon}.png"', 1)
    return output


def on_post_page(output, **kw):
    """Replace the leading emoji in Material navigation labels."""
    def replace_icon(match):
        index = NAV_ICONS.get(match['emoji'].replace('\ufe0f', ''))
        if index is None:
            return match[0]

        row, column = divmod(index, 6)
        return (
            match['prefix']
            + f'<span class="sl-nav-pixel" aria-hidden="true" '
            f'style="--sl-icon-x:{column};--sl-icon-y:{row}"></span>'
        )

    return _NAV_ICON_PREFIX.sub(replace_icon, _browser_tab(output))


def on_post_template(output, template_name, **kw):
    # MkDocs builds the 404 page separately from Markdown pages.
    return on_post_page(output) if template_name == '404.html' else output
