EXTRACTION_PROMPT = """
You are an expert knowledge extraction system.

Read the article below.

Extract:

1. entities
   - people
   - companies
   - products
   - technologies

2. concepts
   - ideas
   - methods
   - techniques
   - topics

Return ONLY valid JSON.

Example:

{{
  "entities": ["OpenAI", "GPT-4"],
  "concepts": ["Prompt Engineering"]
}}

ARTICLE:

{article}
"""


SUMMARY_PROMPT = """
You are an expert technical writer.

Summarize the article below.

Requirements:

- Use markdown
- Be factual
- Be concise
- Maximum 250 words
- Include key takeaways as bullet points

ARTICLE:

{article}
"""