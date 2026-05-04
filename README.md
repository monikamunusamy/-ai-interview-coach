# AI Interview Coach

An AI-powered Streamlit app that generates interview questions for tech/AI roles, evaluates your answers, scores them 1–10, and teaches you interview strategy.

## Features

- Generates unique questions per role, topic, and difficulty
- Scores your answer 1–10 with detailed feedback
- Shows exactly what was right and what was missing
- Provides a model answer for every question
- Gives a specific interview strategy tip after each answer
- Tracks session history with a live score chart

## Setup

### 1. Clone / download the project

```bash
cd interview_coach
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your OpenAI API key

```bash
cp .env.example .env
# Open .env and replace with your real key
# Get key from: https://platform.openai.com/api-keys
```

### 5. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`

## Project structure

```
interview_coach/
├── app.py                      ← main Streamlit app
├── requirements.txt
├── .env                        ← your API key (never commit)
│
├── core/
│   ├── prompts.py              ← all AI prompt templates
│   ├── question_generator.py   ← generates questions via GPT-4o
│   └── answer_evaluator.py     ← evaluates answers, returns JSON feedback
│
└── data/
    └── topics.py               ← roles, topics, difficulty levels
```

## Topics covered

- LangChain & LangGraph
- Python & async programming
- LLMs & prompt engineering
- System design for AI apps
- Data structures & algorithms
- RAG & vector databases
- Model training & fine-tuning
- MLOps & deployment

## Cost estimate

Each session (10 questions + answers): ~$0.05–0.10 using GPT-4o.
