"""
Run this after Step 0 setup to confirm everything is wired up.
Usage: python scripts/verify_setup.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

def check_oracle():
    print("\n── Oracle DB ──")
    from wiki_engine.db import verify_connection
    verify_connection()

def check_embeddings():
    print("\n── Embedding Model ──")
    from wiki_engine.embeddings import verify_embeddings
    verify_embeddings()

def check_openai():
    print("\n── OpenAI API ──")
    from openai import OpenAI
    from wiki_engine.config import OPENAI_API_KEY
    client = OpenAI(api_key=OPENAI_API_KEY)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Reply with exactly: OpenAI OK"}],
        max_tokens=10
    )
    msg = resp.choices[0].message.content.strip()
    print(f"✅ OpenAI API: {msg}")

if __name__ == "__main__":
    errors = []
    for check in [check_oracle, check_embeddings, check_openai]:
        try:
            check()
        except Exception as e:
            print(f"❌ {e}")
            errors.append(e)

    print("\n── Summary ──")
    if not errors:
        print("✅ All checks passed. Ready for Step 1.")
    else:
        print(f"❌ {len(errors)} check(s) failed. Fix them before continuing.")
        sys.exit(1)