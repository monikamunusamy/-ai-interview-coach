import time
import streamlit as st
from dotenv import load_dotenv

from question_generator import generate_question
from answer_evaluator import evaluate_answer
from topics import ROLES, TOPICS, DIFFICULTIES, VERDICT_EMOJI

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  .section-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: #888;
    margin-bottom: 0.4rem;
  }
  .question-box {
    background: #f8f7ff;
    border-left: 4px solid #7F77DD;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.25rem;
    font-size: 16px;
    font-weight: 500;
    margin-bottom: 1rem;
    color: #1a1a2e;
  }
  .tip-box {
    background: #e1f5ee;
    border-radius: 10px;
    padding: 0.85rem 1.1rem;
    font-size: 14px;
    color: #085041;
    margin-top: 0.75rem;
  }
  .feedback-card {
    background: #f9f9f9;
    border: 1px solid #eee;
    border-radius: 10px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 0.6rem;
    font-size: 14px;
  }
</style>
""", unsafe_allow_html=True)

# ── Session state initialisation ──────────────────────────────────────────────
defaults = {
    "question":         None,
    "feedback":         None,
    "answer_submitted": False,
    "start_time":       None,
    "history":          [],
    "role":             ROLES[0],
    "topic":            TOPICS[0],
    "difficulty":       DIFFICULTIES[1],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🎯 Interview Coach")
    st.caption("AI-powered prep for tech & AI roles")
    st.divider()

    st.session_state.role = st.selectbox(
        "Target role", ROLES,
        index=ROLES.index(st.session_state.role)
    )
    st.session_state.topic = st.selectbox(
        "Topic", TOPICS,
        index=TOPICS.index(st.session_state.topic)
    )
    st.session_state.difficulty = st.selectbox(
        "Difficulty", DIFFICULTIES,
        index=DIFFICULTIES.index(st.session_state.difficulty)
    )

    st.divider()

    if st.button("Generate new question", use_container_width=True, type="primary"):
        with st.spinner("Generating question..."):
            st.session_state.question = generate_question(
                st.session_state.role,
                st.session_state.topic,
                st.session_state.difficulty
            )
        st.session_state.feedback = None
        st.session_state.answer_submitted = False
        st.session_state.start_time = time.time()
        st.rerun()

    # ── Session history ───────────────────────────────────────────────────────
    if st.session_state.history:
        st.divider()
        st.markdown("**Session history**")
        scores = [h["score"] for h in st.session_state.history]
        avg = sum(scores) / len(scores)
        col1, col2 = st.columns(2)
        col1.metric("Questions", len(scores))
        col2.metric("Avg score", f"{avg:.1f}/10")
        st.line_chart(scores, height=100, use_container_width=True)
        for h in reversed(st.session_state.history[-5:]):
            icon = "🟢" if h["verdict"] == "excellent" else "🟡" if h["verdict"] == "good" else "🔴"
            st.caption(f"{icon} {h['topic']} · {h['difficulty']} · {h['score']}/10")

# ── Main area ─────────────────────────────────────────────────────────────────
st.title("AI / ML Interview Coach")
st.caption(f"Preparing for: **{st.session_state.role}**")

if st.session_state.question is None:
    st.info("👈 Select your role, topic, and difficulty — then click **Generate new question** to start.")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Generate questions**\n\nReal interview questions tailored to your role and difficulty level.")
    with col2:
        st.markdown("**Score your answer**\n\nAI scores 1–10 and explains exactly what was good and what was missing.")
    with col3:
        st.markdown("**Learn strategy**\n\nEvery answer includes a specific interview tip to help you improve.")

else:
    # ── Question display ──────────────────────────────────────────────────────
    diff_icon = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴"}
    st.markdown(
        f"<div class='section-label'>"
        f"{diff_icon.get(st.session_state.difficulty, '')} "
        f"{st.session_state.topic} · {st.session_state.difficulty}"
        f"</div>",
        unsafe_allow_html=True
    )
    st.markdown(
        f"<div class='question-box'>{st.session_state.question}</div>",
        unsafe_allow_html=True
    )

    if st.session_state.start_time and not st.session_state.answer_submitted:
        elapsed = int(time.time() - st.session_state.start_time)
        mins, secs = divmod(elapsed, 60)
        st.caption(f"⏱ Time elapsed: {mins}m {secs:02d}s")

    # ── Answer input ──────────────────────────────────────────────────────────
    if not st.session_state.answer_submitted:
        user_answer = st.text_area(
            "Your answer",
            placeholder="Type your answer here. Explain your reasoning, give examples, mention trade-offs — just like a real interview.",
            height=180,
            key="answer_input"
        )

        col1, col2 = st.columns([1, 4])
        with col1:
            submit = st.button("Submit answer", type="primary", use_container_width=True)
        with col2:
            skip = st.button("Skip → show model answer", use_container_width=True)

        if submit and user_answer.strip():
            with st.spinner("Evaluating your answer..."):
                st.session_state.feedback = evaluate_answer(
                    st.session_state.role,
                    st.session_state.question,
                    user_answer
                )
            st.session_state.answer_submitted = True
            st.session_state.history.append({
                "topic":      st.session_state.topic,
                "difficulty": st.session_state.difficulty,
                "score":      st.session_state.feedback["score"],
                "verdict":    st.session_state.feedback["verdict"],
            })
            st.rerun()

        if submit and not user_answer.strip():
            st.warning("Please type an answer before submitting.")

        if skip:
            with st.spinner("Loading model answer..."):
                st.session_state.feedback = evaluate_answer(
                    st.session_state.role,
                    st.session_state.question,
                    "(no answer provided — show model answer only)"
                )
            st.session_state.answer_submitted = True
            st.rerun()

    # ── Feedback display ──────────────────────────────────────────────────────
    if st.session_state.answer_submitted and st.session_state.feedback:
        fb = st.session_state.feedback
        score   = fb.get("score", 0)
        verdict = fb.get("verdict", "weak")

        score_bg     = {"weak": "#fff3f0", "good": "#f0faf5", "excellent": "#f3f0ff"}
        score_border = {"weak": "#D85A30", "good": "#1D9E75", "excellent": "#7F77DD"}
        bg     = score_bg.get(verdict, "#f9f9f9")
        border = score_border.get(verdict, "#ccc")
        label  = VERDICT_EMOJI.get(verdict, verdict.title())

        st.markdown(f"""
        <div style="background:{bg};border-left:4px solid {border};
                    border-radius:0 10px 10px 0;padding:1rem 1.25rem;margin-bottom:1rem">
            <div style="font-size:28px;font-weight:700;color:{border}">{score}/10</div>
            <div style="font-size:14px;color:{border};font-weight:600">{label}</div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="section-label">What you got right</div>', unsafe_allow_html=True)
            st.markdown(
                f"<div class='feedback-card' style='border-left:3px solid #1D9E75'>"
                f"{fb.get('what_was_right','')}</div>",
                unsafe_allow_html=True
            )
        with col2:
            st.markdown('<div class="section-label">What was missing</div>', unsafe_allow_html=True)
            st.markdown(
                f"<div class='feedback-card' style='border-left:3px solid #D85A30'>"
                f"{fb.get('what_was_missing','')}</div>",
                unsafe_allow_html=True
            )

        with st.expander("See model answer", expanded=score < 7):
            st.markdown(fb.get("model_answer", ""))

        st.markdown(
            f"<div class='section-label'>Interview strategy tip</div>"
            f"<div class='tip-box'>{fb.get('interview_tip','')}</div>",
            unsafe_allow_html=True
        )

        st.divider()

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Next question →", type="primary", use_container_width=True):
                with st.spinner("Generating question..."):
                    st.session_state.question = generate_question(
                        st.session_state.role,
                        st.session_state.topic,
                        st.session_state.difficulty
                    )
                st.session_state.feedback = None
                st.session_state.answer_submitted = False
                st.session_state.start_time = time.time()
                st.rerun()
        with col2:
            if st.button("Retry same topic", use_container_width=True):
                with st.spinner("Generating question..."):
                    st.session_state.question = generate_question(
                        st.session_state.role,
                        st.session_state.topic,
                        st.session_state.difficulty
                    )
                st.session_state.feedback = None
                st.session_state.answer_submitted = False
                st.session_state.start_time = time.time()
                st.rerun()
        with col3:
            if st.button("Change topic →", use_container_width=True):
                st.session_state.feedback = None
                st.session_state.question = None
                st.session_state.answer_submitted = False
                st.rerun()
