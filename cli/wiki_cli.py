"""
Wiki CLI — manage wiki projects from the command line.

Usage:
  python cli/wiki_cli.py create <name>
  python cli/wiki_cli.py list
  python cli/wiki_cli.py inspect <name>
"""
import argparse
import sys
from pathlib import Path

# Make sure wiki_engine is importable regardless of cwd
sys.path.insert(0, str(Path(__file__).parent.parent))

from wiki_engine.wiki import WikiProject


def cmd_create(args: argparse.Namespace) -> None:
    try:
        wiki = WikiProject.create(args.name)
        print(f"✅ Created wiki '{wiki.name}' at {wiki.root}")
        print(f"   Directories: raw/ summaries/ entities/ topics/")
        print(f"   Schema:      {wiki.schema_path}")
    except FileExistsError as e:
        print(f"❌ {e}")
        sys.exit(1)


def cmd_list(_args: argparse.Namespace) -> None:
    wikis = WikiProject.list_all()
    if not wikis:
        print("No wikis found. Create one with: python cli/wiki_cli.py create <name>")
        return
    print(f"{'NAME':<25} {'PAGES':>6}  {'RAW SOURCES':>11}  PATH")
    print("─" * 70)
    for w in wikis:
        s = w.stats()
        print(f"{w.name:<25} {s['total_pages']:>6}  {s['raw_sources']:>11}  {w.root}")


def cmd_inspect(args: argparse.Namespace) -> None:
    try:
        wiki = WikiProject.load(args.name)
    except FileNotFoundError as e:
        print(f"❌ {e}")
        sys.exit(1)

    s = wiki.stats()
    print(f"\n📚 Wiki: {wiki.name}")
    print(f"   Root:        {wiki.root}")
    print(f"   Schema:      {wiki.schema_path.name}")
    print(f"   Total pages: {s['total_pages']}")
    print(f"   ├─ summaries:  {s['summaries']}")
    print(f"   ├─ entities:   {s['entities']}")
    print(f"   └─ topics:     {s['topics']}")
    print(f"   Raw sources:  {s['raw_sources']}")

    pages = list(wiki.iter_pages())
    if pages:
        print(f"\n   Pages:")
        for p in pages:
            links = f"  → {', '.join(p.wikilinks)}" if p.wikilinks else ""
            print(f"   [{p.type:>8}]  {p.title}{links}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="wiki_cli",
        description="LLM Wiki — manage your knowledge base projects",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # create
    p_create = sub.add_parser("create", help="Create a new wiki")
    p_create.add_argument("name", help="Wiki name (slug, no spaces)")
    p_create.set_defaults(func=cmd_create)

    # list
    p_list = sub.add_parser("list", help="List all wikis")
    p_list.set_defaults(func=cmd_list)

    # inspect
    p_inspect = sub.add_parser("inspect", help="Inspect a wiki's structure")
    p_inspect.add_argument("name", help="Wiki name")
    p_inspect.set_defaults(func=cmd_inspect)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()