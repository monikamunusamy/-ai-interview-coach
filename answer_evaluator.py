import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from prompts import EVALUATOR_PROMPT

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def evaluate_answer(role: str, question: str, user_answer: str) -> dict:
    if not user_answer or len(user_answer.strip()) < 10:
        return {
            "score": 0,
            "verdict": "weak",
            "what_was_right": "No answer provided.",
            "what_was_missing": "You need to attempt an answer to receive feedback.",
            "model_answer": "",
            "interview_tip": "Even if unsure, always attempt an answer. Thinking out loud shows your reasoning process."
        }

    prompt = EVALUATOR_PROMPT.format(
        role=role,
        question=question,
        user_answer=user_answer.strip()
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=800
    )

    raw = response.choices[0].message.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "score": 5,
            "verdict": "good",
            "what_was_right": "Answer received.",
            "what_was_missing": "Could not parse detailed feedback — try again.",
            "model_answer": raw,
            "interview_tip": "Practice giving structured answers using the definition → example → trade-off format."
        }