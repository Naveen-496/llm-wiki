"""
WikiPage — reads and writes markdown files with YAML frontmatter.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Literal

import yaml

PageType = Literal["summary", "entity", "concept", "overview"]

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


@dataclass
class WikiPage:
    path: Path
    title: str
    type: PageType
    created: date
    updated: date
    tags: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    body: str = ""

    # ── Serialisation ────────────────────────────────────────────

    def to_markdown(self) -> str:
        fm = {
            "title": self.title,
            "type": self.type,
            "created": self.created.isoformat(),
            "updated": self.updated.isoformat(),
            "tags": self.tags,
            "sources": self.sources,
        }
        frontmatter = yaml.dump(fm, default_flow_style=False, sort_keys=False).strip()
        return f"---\n{frontmatter}\n---\n\n{self.body}"

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(self.to_markdown(), encoding="utf-8")

    # ── Deserialisation ───────────────────────────────────────────

    @classmethod
    def load(cls, path: Path) -> "WikiPage":
        raw = path.read_text(encoding="utf-8")
        m = FRONTMATTER_RE.match(raw)
        if not m:
            raise ValueError(f"No valid frontmatter in {path}")
        fm = yaml.safe_load(m.group(1))
        body = raw[m.end():]
        return cls(
            path=path,
            title=fm["title"],
            type=fm["type"],
            created=date.fromisoformat(str(fm["created"])),
            updated=date.fromisoformat(str(fm["updated"])),
            tags=fm.get("tags", []),
            sources=fm.get("sources", []),
            body=body.strip(),
        )

    # ── Helpers ───────────────────────────────────────────────────

    @property
    def wikilinks(self) -> list[str]:
        """Return all [[Page Name]] references found in body."""
        return re.findall(r"\[\[([^\]]+)\]\]", self.body)

    def __repr__(self) -> str:
        return f"WikiPage(title={self.title!r}, type={self.type}, path={self.path})"