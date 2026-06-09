import sys
import os

sys.path.insert(
    0,
    os.path.dirname(
        os.path.dirname(__file__)
    )
)

from wiki_engine.ingestion import (
    IngestionService
)

if len(sys.argv) != 3:
    print(
        "Usage:\n"
        "uv run scripts/ingest_source.py "
        "<wiki-name> "
        "<source-file>"
    )
    sys.exit(1)

wiki_name = sys.argv[1]
source_file = sys.argv[2]

IngestionService.ingest(
    wiki_name,
    source_file,
)