import os
from dotenv import load_dotenv
from openai import OpenAI
from prompts import QUESTION_PROMPT

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_question(role: str, topic: str, difficulty: str) -> str:
    prompt = QUESTION_PROMPT.format(
        role=role,
        topic=topic,
        difficulty=difficulty
    )
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.9,
        max_tokens=300
    )
    return response.choices[0].message.content.strip()
