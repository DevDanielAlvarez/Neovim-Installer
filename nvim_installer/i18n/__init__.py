from __future__ import annotations

import json
from pathlib import Path

_LOCALES_DIR = Path(__file__).parent

SUPPORTED_LOCALES: dict[str, str] = {
    "en": "English",
    "es": "Español",
    "pt_BR": "Português (Brasil)",
}
_DEFAULT_LOCALE = "en"

_cache: dict[str, dict[str, str]] = {}
_current_locale = _DEFAULT_LOCALE


def _load(locale: str) -> dict[str, str]:
    if locale not in _cache:
        path = _LOCALES_DIR / f"{locale}.json"
        _cache[locale] = json.loads(path.read_text(encoding="utf-8"))
    return _cache[locale]


def set_locale(locale: str) -> None:
    global _current_locale
    _current_locale = locale if locale in SUPPORTED_LOCALES else _DEFAULT_LOCALE
    _load(_current_locale)


def t(key: str, **kwargs) -> str:
    strings = _load(_current_locale)
    template = strings.get(key) or _load(_DEFAULT_LOCALE).get(key, key)
    return template.format(**kwargs) if kwargs else template
