"""
WikiProject — creates and manages a single wiki on disk.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterator

from wiki_engine.page import WikiPage, PageType

# Root folder where all wikis live (sibling of wiki_engine/)
WIKIS_ROOT = Path(__file__).parent.parent / "wikis"

SCHEMA_TEMPLATE = """\
# Wiki Schema — {name}

## Directory Layout
| Directory   | Purpose                                          |
|-------------|--------------------------------------------------|
| raw/        | Original source files. Never modified by agent.  |
| summaries/  | One page per ingested source document.            |
| entities/   | Pages about specific people, companies, products. |
| topics/     | High-level concept and overview pages.            |

## Frontmatter Fields
Every page must start with YAML frontmatter containing:
- title      : Human-readable page title (string)
- type       : One of: summary | entity | concept | overview
- created    : ISO date (YYYY-MM-DD)
- updated    : ISO date (YYYY-MM-DD) — updated on every write
- tags       : List of lowercase hyphenated strings
- sources    : List of raw/ filenames this page draws from

## Cross-Reference Convention
Use wikilinks: [[Page Title]]
The page title must match the `title` field in the target page's frontmatter exactly.

## Naming Convention
- File names are lowercase, hyphenated versions of the title.
- Example: "Attention Mechanism" → entities/attention-mechanism.md

## Agent Rules
1. Never modify files in raw/.
2. Always update the `updated` field when editing a page.
3. When a new source contradicts an existing claim, note it inline:
   > ⚠️ Contradiction: [source] claims X, but [other-source] claims Y.
4. Create a stub page when an entity is referenced but has no page yet.
"""


@dataclass
class WikiProject:
    name: str
    root: Path

    # ── Directories ───────────────────────────────────────────────

    @property
    def raw_dir(self) -> Path:
        return self.root / "raw"

    @property
    def summaries_dir(self) -> Path:
        return self.root / "summaries"

    @property
    def entities_dir(self) -> Path:
        return self.root / "entities"

    @property
    def topics_dir(self) -> Path:
        return self.root / "topics"

    @property
    def schema_path(self) -> Path:
        return self.root / "SCHEMA.md"

    @property
    def index_path(self) -> Path:
        return self.root / "index.md"

    @property
    def log_path(self) -> Path:
        return self.root / "log.md"

    # ── Factory methods ───────────────────────────────────────────

    @classmethod
    def create(cls, name: str) -> "WikiProject":
        """Scaffold a brand-new wiki on disk."""
        root = WIKIS_ROOT / name
        if root.exists():
            raise FileExistsError(f"Wiki '{name}' already exists at {root}")

        wiki = cls(name=name, root=root)

        # Create directories
        for d in [wiki.raw_dir, wiki.summaries_dir, wiki.entities_dir, wiki.topics_dir]:
            d.mkdir(parents=True)

        # Write SCHEMA.md
        wiki.schema_path.write_text(
            SCHEMA_TEMPLATE.format(name=name), encoding="utf-8"
        )

        # Seed empty index and log
        wiki.index_path.write_text(
            f"# Index — {name}\n\n_No pages yet. Start by ingesting a source._\n",
            encoding="utf-8",
        )
        wiki.log_path.write_text(
            f"# Log — {name}\n\n## [{date.today().isoformat()}] create | Wiki '{name}' initialised\n",
            encoding="utf-8",
        )

        return wiki

    @classmethod
    def load(cls, name: str) -> "WikiProject":
        """Load an existing wiki by name."""
        root = WIKIS_ROOT / name
        if not root.exists():
            raise FileNotFoundError(f"Wiki '{name}' not found at {root}")
        return cls(name=name, root=root)

    # ── Listing ───────────────────────────────────────────────────

    @classmethod
    def list_all(cls) -> list["WikiProject"]:
        """Return all wikis found under WIKIS_ROOT."""
        if not WIKIS_ROOT.exists():
            return []
        return [
            cls(name=d.name, root=d)
            for d in sorted(WIKIS_ROOT.iterdir())
            if d.is_dir()
        ]

    # ── Page access ───────────────────────────────────────────────

    def iter_pages(self) -> Iterator[WikiPage]:
        """Yield every WikiPage across all content directories."""
        for directory in [self.summaries_dir, self.entities_dir, self.topics_dir]:
            for md_file in sorted(directory.glob("*.md")):
                try:
                    yield WikiPage.load(md_file)
                except Exception as e:
                    print(f"  ⚠️  Could not load {md_file.name}: {e}")

    def get_page(self, filename: str, page_type: PageType) -> WikiPage | None:
        """Look up a page by filename and type."""
        dir_map: dict[PageType, Path] = {
            "summary": self.summaries_dir,
            "entity": self.entities_dir,
            "concept": self.topics_dir,
            "overview": self.topics_dir,
        }
        path = dir_map[page_type] / filename
        return WikiPage.load(path) if path.exists() else None

    # ── Inspection ────────────────────────────────────────────────

    def stats(self) -> dict:
        counts: dict[str, int] = {
            "summaries": len(list(self.summaries_dir.glob("*.md"))),
            "entities": len(list(self.entities_dir.glob("*.md"))),
            "topics": len(list(self.topics_dir.glob("*.md"))),
            "raw_sources": len(list(self.raw_dir.iterdir())),
        }
        counts["total_pages"] = counts["summaries"] + counts["entities"] + counts["topics"]
        return counts

    def __repr__(self) -> str:
        return f"WikiProject(name={self.name!r}, root={self.root})"