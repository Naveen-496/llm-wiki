import json

from openai import OpenAI

from wiki_engine.config import OPENAI_API_KEY
from wiki_engine.prompts import (
    EXTRACTION_PROMPT,
    SUMMARY_PROMPT,
)

client = OpenAI(api_key=OPENAI_API_KEY)


def _chat(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    return response.choices[0].message.content


def extract_entities_and_concepts(article: str) -> dict:
    response = _chat(
        EXTRACTION_PROMPT.format(
            article=article
        )
    )

    return json.loads(response)


def generate_summary(article: str) -> str:
    return _chat(
        SUMMARY_PROMPT.format(
            article=article
        )
    )