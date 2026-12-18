
import os
import json
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


def classify_commits(commits):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

    client = Groq(api_key=api_key)

    prompt_path = Path("prompts/classification.txt")
    system_prompt = prompt_path.read_text(encoding="utf-8")

    commit_data = commits[
        ["commit_hash", "message"]
    ].to_dict(orient="records")

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": json.dumps(commit_data)
            }
        ],
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    result = json.loads(
        response.choices[0].message.content
    )

    return result.get("commits", [])
