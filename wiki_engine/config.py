from dotenv import load_dotenv
import os

load_dotenv()

ORACLE_HOST = os.getenv("ORACLE_HOST", "localhost")
ORACLE_PORT = int(os.getenv("ORACLE_PORT", 1521))
ORACLE_SERVICE = os.getenv("ORACLE_SERVICE", "FREEPDB1")
ORACLE_USER = os.getenv("ORACLE_USER", "SYSTEM")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-ai/nomic-embed-text-v2-moe")