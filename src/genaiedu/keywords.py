"""Keyword parsing, synonym merging and stop-word handling."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from .io import load_yaml
from .models import Paper


class LexiconError(ValueError):
    """Raised when a synonym or stop-word configuration is invalid."""


def split_raw_keywords(raw: str | Iterable[str] | None) -> list[str]:
    """Lower-case and split raw OpenAlex keywords (``a|b|c`` or an iterable)."""
    if raw is None:
        return []
    tokens = raw.split("|") if isinstance(raw, str) else list(raw)
    out: list[str] = []
    seen: set[str] = set()
    for token in tokens:
        text = " ".join(str(token).lower().split())
        if not text or text in seen:
            continue
        seen.add(text)
        out.append(text)
    return out


@dataclass(frozen=True)
class KeywordLexicon:
    """Canonical keyword mapper plus stop-word and context-term sets."""

    canonical_by_alias: Mapping[str, str]
    removed: frozenset[str]
    context_terms: frozenset[str]

    @property
    def canonical_terms(self) -> tuple[str, ...]:
        """Canonical keyword forms in lexicon order."""
        seen: dict[str, None] = {}
        for canonical in self.canonical_by_alias.values():
            seen.setdefault(canonical, None)
        return tuple(seen)

    def canonical(self, keyword: str) -> str:
        """Return the canonical label for one lower-case keyword."""
        return self.canonical_by_alias.get(keyword, keyword)

    def normalise(self, raw_keywords: str | Iterable[str] | None) -> tuple[str, ...]:
        """Split, map to canonical labels, drop stop words and de-duplicate."""
        out: list[str] = []
        seen: set[str] = set()
        for token in split_raw_keywords(raw_keywords):
            canonical = self.canonical(token)
            key = canonical.lower()
            if key in self.removed or canonical in seen:
                continue
            seen.add(canonical)
            out.append(canonical)
        return tuple(out)

    def role(self, keyword: str) -> str:
        """Return ``context`` for search/HCI context terms, else ``concept``."""
        return "context" if keyword.lower() in self.context_terms else "concept"


def load_lexicon(synonyms_path: str | Path, stopwords_path: str | Path) -> KeywordLexicon:
    """Load and validate the synonym groups and stop-word lists.

    Raises:
        LexiconError: on malformed YAML or conflicting alias mappings.
    """
    syn_doc = load_yaml(synonyms_path)
    groups = syn_doc.get("groups")
    if not isinstance(groups, list) or not groups:
        raise LexiconError("synonyms.yaml must contain a non-empty 'groups' list")
    alias_map: dict[str, str] = {}
    owner: dict[str, str] = {}
    for index, group in enumerate(groups):
        if not isinstance(group, Mapping):
            raise LexiconError(f"synonym group #{index} is not a mapping")
        canonical = str(group.get("canonical") or "").strip()
        if not canonical:
            raise LexiconError(f"synonym group #{index} has an empty canonical label")
        aliases = group.get("aliases") or []
        if not isinstance(aliases, list):
            raise LexiconError(f"aliases of {canonical!r} must be a list")
        for alias in [canonical, *aliases]:
            key = " ".join(str(alias).lower().split())
            if not key:
                raise LexiconError(f"empty alias in synonym group {canonical!r}")
            if key in owner and owner[key] != canonical:
                raise LexiconError(
                    f"alias {key!r} assigned to both {owner[key]!r} and {canonical!r}"
                )
            owner[key] = canonical
            alias_map[key] = canonical

    stop_doc = load_yaml(stopwords_path)
    removed_raw = stop_doc.get("removed") or []
    context_raw = stop_doc.get("context_terms") or []
    if not isinstance(removed_raw, list) or not isinstance(context_raw, list):
        raise LexiconError("stopwords.yaml must define lists 'removed' and 'context_terms'")
    removed = frozenset(" ".join(str(item).lower().split()) for item in removed_raw)
    context = frozenset(" ".join(str(item).lower().split()) for item in context_raw)
    overlap = removed & context
    if overlap:
        raise LexiconError(f"terms both removed and context: {sorted(overlap)}")
    return KeywordLexicon(canonical_by_alias=alias_map, removed=removed, context_terms=context)


def normalise_paper_keywords(paper: Paper, lexicon: KeywordLexicon) -> Paper:
    """Return a copy of ``paper`` with normalised keywords."""
    return replace(paper, keywords=lexicon.normalise(paper.keywords))


def normalise_corpus_keywords(papers: Iterable[Paper], lexicon: KeywordLexicon) -> list[Paper]:
    """Apply keyword normalisation to every paper in an iterable."""
    return [normalise_paper_keywords(paper, lexicon) for paper in papers]
