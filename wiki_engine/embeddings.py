from sentence_transformers import SentenceTransformer
from wiki_engine.config import EMBEDDING_MODEL

_model = None

def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        print(f"Loading embedding model: {EMBEDDING_MODEL} ...")
        _model = SentenceTransformer(EMBEDDING_MODEL, trust_remote_code=True)
    return _model

def embed(text: str) -> list[float]:
    """Embed a single string, return as plain Python list."""
    model = get_model()
    vector = model.encode(text, convert_to_numpy=True)
    return vector.tolist()

def verify_embeddings():
    vec = embed("hello world")
    print(f"✅ Embedding model: vector dim = {len(vec)}")
    assert len(vec) == 768, f"Expected 768 dims, got {len(vec)}"