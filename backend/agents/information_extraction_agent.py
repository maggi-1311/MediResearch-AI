
import os
import json

from dotenv import load_dotenv
from openai import OpenAI


# Load API key from backend/.env
load_dotenv()


def extract_information(paper):

    title = paper.get("title", "")
    abstract = paper.get("abstract", "")

    # If the paper has no abstract, do not invent information
    if not abstract or not abstract.strip():
        return {
            "pmid": paper.get("pmid"),
            "title": title,
            "year": paper.get("year"),
            "objective": "Not stated in abstract",
            "study_design": "Not stated in abstract",
            "sample_size": "Not stated in abstract",
            "methodology": ["Not stated in abstract"],
            "results": "Not stated in abstract",
            "limitations": "Not stated in abstract",
            "source": paper.get("source", "PubMed"),
            "url": paper.get("url")
        }

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY not found. Check your backend .env file."
        )

    client = OpenAI(api_key=api_key)

    prompt = f"""
You are a medical research information extraction assistant.

Extract information from the research paper below.

TITLE:
{title}

ABSTRACT:
{abstract}

Extract these six fields:

1. objective
2. study_design
3. sample_size
4. methodology
5. results
6. limitations

STRICT RULES:
- Use only information explicitly supported by the title or abstract.
- Never invent or assume research information.
- If a field is unavailable, write "Not stated in abstract".
- Do not confuse the number of cells or laboratory samples
  with the number of human participants.
- Preserve important numerical findings when available.
- Return methodology as a JSON array of strings.
- Return only valid JSON.
- Do not include Markdown or explanations.

Required JSON structure:

{{
    "objective": "string",
    "study_design": "string",
    "sample_size": "string",
    "methodology": ["string"],
    "results": "string",
    "limitations": "string"
}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-6-luna",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a careful medical research "
                        "information extraction assistant."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            max_completion_tokens=1000
        )

        result_text = response.choices[0].message.content

        if not result_text:
            raise ValueError("The AI returned an empty response.")

        extracted = json.loads(result_text)

        return {
            "pmid": paper.get("pmid"),
            "title": title,
            "year": paper.get("year"),
            "objective": extracted.get(
                "objective", "Not stated in abstract"
            ),
            "study_design": extracted.get(
                "study_design", "Not stated in abstract"
            ),
            "sample_size": extracted.get(
                "sample_size", "Not stated in abstract"
            ),
            "methodology": extracted.get(
                "methodology", ["Not stated in abstract"]
            ),
            "results": extracted.get(
                "results", "Not stated in abstract"
            ),
            "limitations": extracted.get(
                "limitations", "Not stated in abstract"
            ),
            "source": paper.get("source", "PubMed"),
            "url": paper.get("url")
        }

    except Exception as error:
        raise RuntimeError(
            f"AI information extraction failed: {error}"
        ) from error