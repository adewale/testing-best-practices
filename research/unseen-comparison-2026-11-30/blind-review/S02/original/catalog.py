"""Filter an edition feed for a publishing desk."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Edition:
    code: str
    language: str
    topics: tuple[str, ...]


def select_editions(
    editions: Iterable[Edition],
    *,
    topics: Iterable[str] = (),
    languages: Iterable[str] = (),
) -> Sequence[Edition]:
    wanted_topics = frozenset(topics)
    wanted_languages = frozenset(languages)
    matches = []
    for edition in editions:
        topic_ok = not wanted_topics or not wanted_topics.isdisjoint(edition.topics)
        language_ok = not wanted_languages or edition.language in wanted_languages
        if topic_ok and language_ok:
            matches.append(edition)
    return matches
