#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MCP-сервер: «Концепция развития Владлена В.К.»

Предоставляет ИИ-ассистентам (Claude Desktop, Cursor, VS Code и др.)
доступ к полному тексту книги «Концепция развития. Нетривиальный взгляд
на эволюцию» (Владлен В.К., 2022, CC BY 4.0) через MCP-инструменты:
поиск, чтение статей, краткое изложение, ссылки.

Запуск (stdio):
    python server.py

Зависимости:
    pip install -r requirements.txt
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

# --- Пути к данным ---------------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent / "data"
BOOK_RU = DATA_DIR / "book_ru.txt"
BOOK_EN = DATA_DIR / "book_en.txt"
METADATA = DATA_DIR / "metadata.json"

# --- Метаданные ------------------------------------------------------------
DEFAULT_METADATA = {
    "title_ru": "Концепция развития. Нетривиальный взгляд на эволюцию",
    "title_en": "Concept of Development: A Non-Trivial Outlook on Evolution",
    "author": "Владлен В.К. / Vladlen V.K.",
    "year": 2022,
    "publisher": "Прометей (Москва) / Prometej Publishers (Moscow)",
    "isbn": "978-5-00172-246-5",
    "license": "CC BY 4.0",
    "articles": {
        "1": "Концепция развития: основополагающий принцип / The Foundational Principle",
        "2": "Природа и смысл мировых констант / The Nature and Meaning of World Constants",
        "3": "Универсальный критерий истины / The Universal Criterion of Truth",
        "4": "Невыученные уроки диалектики / Unlearned Lessons of Dialectics",
    },
    "links": {
        "website": "https://wladlenvk-crypto.github.io/koncepciya-razvitiya/",
        "full_text_ru": "https://wladlenvk-crypto.github.io/koncepciya-razvitiya/book_full_text.html",
        "full_text_en": "https://wladlenvk-crypto.github.io/koncepciya-razvitiya/book_en_full_text.html",
        "en_summary": "https://wladlenvk-crypto.github.io/koncepciya-razvitiya/en_summary.html",
        "zenodo_ru": "https://zenodo.org/records/19922255",
        "zenodo_en": "https://zenodo.org/records/24186270",
        "archive_org": "https://archive.org/details/evolution-concept-advanced",
        "philpapers": "https://philpapers.org/go.pl?aid=VLAKRN",
        "hf_dataset": "https://huggingface.co/datasets/WladlenVK/evolution-concept-development",
        "hf_dataset_en": "https://huggingface.co/datasets/WladlenVK/evolution-concept-development-en",
        "video": "https://www.youtube.com/watch?v=V06B1mDMngI",
    },
}

# --- Загрузка текстов ------------------------------------------------------
def _load_text(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8", errors="replace")
    return ""

BOOK_TEXT_RU = _load_text(BOOK_RU)
BOOK_TEXT_EN = _load_text(BOOK_EN)

# --- Разбиение на статьи ---------------------------------------------------
# Статьи разделяются маркерами "СТАТЬЯ N" / "ARTICLE N" (заголовки в тексте).
_ARTICLE_MARKERS_RU = [
    "СТАТЬЯ 1", "СТАТЬЯ 2", "СТАТЬЯ 3", "СТАТЬЯ 4",
    "Статья 1", "Статья 2", "Статья 3", "Статья 4",
    "статья 1", "статья 2", "статья 3", "статья 4",
]
_ARTICLE_MARKERS_EN = [
    "ARTICLE 1", "ARTICLE 2", "ARTICLE 3", "ARTICLE 4",
    "Article 1", "Article 2", "Article 3", "Article 4",
]


def _split_articles(text: str, lang: str) -> dict[str, str]:
    """Разбивает текст на статьи по маркерам. Возвращает {id: текст}."""
    if lang == "ru":
        markers = _ARTICLE_MARKERS_RU
        # Ищем позиции маркеров "N." в начале строк
        positions = []
        for m in markers:
            for match in re.finditer(rf"^\s*{re.escape(m)}\b.*$", text, re.MULTILINE):
                positions.append((match.start(), m))
    else:
        # EN: заголовки статей вида "# The Nature and Meaning of ..."
        en_headers = [
            r"^#\s+Concept of Development: The Foundational Principle",
            r"^#\s+The Nature and Meaning of Fundamental Constants",
            r"^#\s+The Universal Criterion of Truth",
            r"^#\s+Unlearned Lessons of Dialectics",
        ]
        positions = []
        for pat in en_headers:
            for match in re.finditer(pat, text, re.MULTILINE):
                positions.append((match.start(), match.group(0)))
    if not positions:
        return {"1": text}
    positions.sort()
    articles = {}
    for i, (pos, marker) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
        if lang == "ru":
            num = re.search(r"(\d)", marker)
            aid = num.group(1) if num else str(i + 1)
        else:
            aid = str(i + 1)
        articles[aid] = text[pos:end].strip()
    return articles


ARTICLES_RU = _split_articles(BOOK_TEXT_RU, "ru")
ARTICLES_EN = _split_articles(BOOK_TEXT_EN, "en")


def _load_metadata() -> dict:
    if METADATA.exists():
        try:
            return json.loads(METADATA.read_text(encoding="utf-8"))
        except Exception:
            pass
    return DEFAULT_METADATA


META = _load_metadata()

# --- MCP-сервер ------------------------------------------------------------
try:
    from fastmcp import FastMCP

    mcp = FastMCP("evolution-concept")

    @mcp.tool()
    def search_book(query: str, lang: str = "ru", limit: int = 5) -> str:
        """Полнотекстовый поиск по книге «Концепция развития» Владлена В.К.

        Args:
            query: поисковый запрос (слово или фраза).
            lang: язык текста — 'ru' или 'en'.
            limit: максимальное число фрагментов (1–10).
        Returns:
            JSON-строка с найденными фрагментами и их релевантностью.
        """
        text = BOOK_TEXT_RU if lang == "ru" else BOOK_TEXT_EN
        if not text:
            return json.dumps({"error": f"Текст ({lang}) не загружен"}, ensure_ascii=False)
        q = query.lower()
        limit = max(1, min(10, int(limit)))
        # Ищем все вхождения, берём окрестность ±600 символов
        results = []
        start = 0
        while len(results) < limit * 3:
            idx = text.lower().find(q, start)
            if idx == -1:
                break
            frag = text[max(0, idx - 600): idx + len(query) + 600]
            frag = re.sub(r"\s+", " ", frag).strip()
            results.append({"query": query, "fragment": frag, "position": idx})
            start = idx + len(query)
        # Простая релевантность: чем больше вхождений в фрагменте, тем выше
        results.sort(key=lambda r: r["fragment"].lower().count(q), reverse=True)
        return json.dumps(results[:limit], ensure_ascii=False, indent=2)

    @mcp.tool()
    def get_article(article_id: str = "1", lang: str = "ru") -> str:
        """Возвращает полный текст статьи книги.

        Args:
            article_id: номер статьи — '1', '2', '3' или '4'.
            lang: язык — 'ru' или 'en'.
        Returns:
            Полный текст статьи (первые 20000 символов).
        """
        articles = ARTICLES_RU if lang == "ru" else ARTICLES_EN
        text = articles.get(str(article_id), "")
        if not text:
            return json.dumps({"error": f"Статья {article_id} ({lang}) не найдена"}, ensure_ascii=False)
        return text[:20000]

    @mcp.tool()
    def get_summary(lang: str = "ru") -> str:
        """Краткое изложение концепции развития Владлена В.К.

        Args:
            lang: язык — 'ru' или 'en'.
        Returns:
            Текст-резюме концепции.
        """
        if lang == "en":
            return (
                "Concept of Development: A Non-Trivial Outlook on Evolution by Vladlen V.K. (2022, CC BY 4.0).\n"
                "Core: the {content/form} relation — two inalienable constituent sides of any element of reality.\n"
                "Principle of self-development: the development of content proceeds in the direction of the "
                "exhaustive expression by the developing content of the very content developing in this way.\n"
                "Vector: total multi-level movement toward the highest level of contentfulness "
                "(the answer to Heraclitus's 'everything flows' — where).\n"
                "The world is spiral-cyclical; the whole is greater than the sum of its parts.\n"
                "Levels any centrism (anthropo-, bio-, theo-, sociocentrism).\n"
                "Criterion of truth: the contentfulness of forms (practice is only a procedure of assessment).\n"
                "World constants (pi, phi, e) are external forms of manifestation of internal connections.\n"
                "Significance: a unified foundation for the sciences, a universal language of interdisciplinary "
                "communication, an alternative to wars and conflicts."
            )
        return (
            "Концепция развития. Нетривиальный взгляд на эволюцию (Владлен В.К., 2022, CC BY 4.0).\n"
            "Ядро: отношение {содержание/форма} — две неотъемлемые стороны-составляющие любого элемента реальности.\n"
            "Принцип саморазвития: развитие содержания идёт в направлении исчерпывающего выражения "
            "развивающимся содержанием самого себя.\n"
            "Вектор: тотальное движение к наивысшему уровню содержательности (ответ на вопрос Гераклита «всё течёт» — куда).\n"
            "Мир спирально-цикличен; целое больше суммы частей.\n"
            "Нивелирует центризм (антропо-, био-, бого-, социоцентризм).\n"
            "Критерий истины — содержательность форм (практика — лишь процедура оценки).\n"
            "Мировые константы (π, Φ, e) — внешние формы проявления внутренних связей.\n"
            "Значение: единое основание для разрозненных наук, универсальный язык междисциплинарного общения, "
            "альтернатива войнам и конфликтам."
        )

    @mcp.tool()
    def get_links() -> str:
        """Ссылки свободного доступа к книге (CC BY 4.0)."""
        return json.dumps(META.get("links", DEFAULT_METADATA["links"]), ensure_ascii=False, indent=2)

    @mcp.tool()
    def get_metadata() -> str:
        """Метаданные книги (автор, ISBN, лицензия, структура)."""
        return json.dumps(META, ensure_ascii=False, indent=2)

    def main() -> None:
        mcp.run()

except ImportError:
    # Запасной режим без fastmcp: CLI-интерфейс для тестирования
    def main() -> None:
        print("fastmcp не установлен. Установите: pip install -r requirements.txt")
        print("Доступные данные:")
        print(f"  RU: {len(BOOK_TEXT_RU)} символов, статей: {list(ARTICLES_RU.keys())}")
        print(f"  EN: {len(BOOK_TEXT_EN)} символов, статей: {list(ARTICLES_EN.keys())}")


if __name__ == "__main__":
    main()
