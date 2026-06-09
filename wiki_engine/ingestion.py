from datetime import date
from pathlib import Path

from wiki_engine.graph import ingestion_graph
from wiki_engine.page import WikiPage
from wiki_engine.wiki import WikiProject


def slugify(text: str) -> str:
    return (
        text.lower()
        .replace(" ", "-")
        .replace("/", "-")
    )


class IngestionService:

    @staticmethod
    def ingest(
        wiki_name: str,
        source_filename: str,
    ):
        wiki = WikiProject.load(
            wiki_name
        )

        source_path = (
            wiki.raw_dir
            / source_filename
        )

        content = source_path.read_text(
            encoding="utf-8"
        )

        result = ingestion_graph.invoke(
            {
                "wiki_name": wiki_name,
                "source_filename": source_filename,
                "source_content": content,
                "entities": [],
                "concepts": [],
                "summary": "",
            }
        )

        IngestionService._create_summary_page(
            wiki,
            source_filename,
            result["summary"],
        )

        IngestionService._create_entity_pages(
            wiki,
            result["entities"],
            source_filename,
        )

        IngestionService._create_concept_pages(
            wiki,
            result["concepts"],
            source_filename,
        )

        IngestionService._append_log(
            wiki,
            source_filename,
        )

        print(
            f"✓ {len(result['entities'])} entities"
        )

        print(
            f"✓ {len(result['concepts'])} concepts"
        )

        return result

    @staticmethod
    def _create_summary_page(
        wiki,
        source_filename,
        summary,
    ):
        today = date.today()

        filename = (
            Path(source_filename)
            .stem
            + ".md"
        )

        page = WikiPage(
            path=wiki.summaries_dir / filename,
            title=Path(source_filename).stem,
            type="summary",
            created=today,
            updated=today,
            tags=[],
            sources=[source_filename],
            body=summary,
        )

        page.save()

    @staticmethod
    def _create_entity_pages(
        wiki,
        entities,
        source_filename,
    ):
        today = date.today()

        for entity in entities:

            filename = (
                slugify(entity)
                + ".md"
            )

            path = (
                wiki.entities_dir
                / filename
            )

            if path.exists():
                continue

            page = WikiPage(
                path=path,
                title=entity,
                type="entity",
                created=today,
                updated=today,
                tags=[],
                sources=[source_filename],
                body=(
                    f"# {entity}\n\n"
                    "Stub page.\n\n"
                    "Created during ingestion."
                ),
            )

            page.save()

    @staticmethod
    def _create_concept_pages(
        wiki,
        concepts,
        source_filename,
    ):
        today = date.today()

        for concept in concepts:

            filename = (
                slugify(concept)
                + ".md"
            )

            path = (
                wiki.topics_dir
                / filename
            )

            if path.exists():
                continue

            page = WikiPage(
                path=path,
                title=concept,
                type="concept",
                created=today,
                updated=today,
                tags=[],
                sources=[source_filename],
                body=(
                    f"# {concept}\n\n"
                    "Stub page.\n\n"
                    "Created during ingestion."
                ),
            )

            page.save()

    @staticmethod
    def _append_log(
        wiki,
        source_filename,
    ):
        from datetime import datetime

        entry = (
            f"\n## "
            f"[{datetime.now().date()}] "
            f"ingest | "
            f"{source_filename}\n"
        )

        with open(
            wiki.log_path,
            "a",
            encoding="utf-8",
        ) as f:
            f.write(entry)