from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from wiki_engine.llm import (
    extract_entities_and_concepts,
    generate_summary,
)


class IngestionState(TypedDict):
    wiki_name: str

    source_filename: str

    source_content: str

    entities: list[str]

    concepts: list[str]

    summary: str


def read_source(state: IngestionState):
    return state


def extract_information(state: IngestionState):
    result = extract_entities_and_concepts(
        state["source_content"]
    )

    return {
        "entities": result.get("entities", []),
        "concepts": result.get("concepts", []),
    }


def summarize(state: IngestionState):
    summary = generate_summary(
        state["source_content"]
    )

    return {
        "summary": summary
    }


builder = StateGraph(IngestionState)

builder.add_node(
    "read_source",
    read_source
)

builder.add_node(
    "extract_information",
    extract_information
)

builder.add_node(
    "summarize",
    summarize
)

builder.add_edge(
    START,
    "read_source"
)

builder.add_edge(
    "read_source",
    "extract_information"
)

builder.add_edge(
    "extract_information",
    "summarize"
)

builder.add_edge(
    "summarize",
    END
)

ingestion_graph = builder.compile()