import json
import os
import re
from datetime import datetime, timezone
import pandas as pd

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from auth import get_authenticated_client, logout, show_auth_page

load_dotenv()

st.set_page_config(page_title="AI Study Buddy", page_icon="🤖", layout="wide")

# ---------- Authentication ----------
supabase = get_authenticated_client()
if supabase is None:
    show_auth_page()
    st.stop()

user_id = st.session_state["user_id"]
user_email = st.session_state.get("email", "")
display_name = user_email.split("@")[0] if user_email else "Learner"

streak = 0

# ---------- Groq AI ----------
groq_key = os.getenv("GROQ_API_KEY")
ai_client = (
    OpenAI(api_key=groq_key, base_url="https://api.groq.com/openai/v1")
    if groq_key
    else None
)


def ask_ai(prompt):
    if ai_client is None:
        return "Groq API key not found. Check GROQ_API_KEY in your .env file."

    try:
        response = ai_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": "You are a friendly, patient and accurate Python tutor."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        return response.choices[0].message.content or "The AI returned an empty response."
    except Exception as exc:
        return f"AI request failed: {exc}"


# ---------- Supabase data access ----------
def save_quiz_result(subject, score, total):
    row = {
        "user_id": user_id,
        "name": display_name,
        "subject": subject,
        "score": int(score),
        "total": int(total),
        "percentage": round((score / total) * 100, 2),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    supabase.table("quiz_history").insert(row).execute()


def save_assessment(topic, understanding, feedback, score):
    row = {
        "user_id": user_id,
        "topic": topic,
        "understanding": understanding,
        "feedback": feedback,
        "score": int(score),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    supabase.table("assessment_history").insert(row).execute()


def load_quiz_history():
    response = (
        supabase.table("quiz_history")
        .select("id,name,subject,score,total,percentage,created_at")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def load_assessment_history():
    response = (
        supabase.table("assessment_history")
        .select("id,topic,understanding,feedback,score,created_at")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def parse_quiz_json(raw_text):
    """Accept JSON returned directly or inside a Markdown code fence."""
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    data = json.loads(cleaned)

    questions = data.get("questions")
    if not isinstance(questions, list) or len(questions) != 5:
        raise ValueError("The AI response must contain exactly five questions.")

    for question in questions:
        if not all(key in question for key in ("question", "options", "answer", "explanation")):
            raise ValueError("A question is missing a required field.")
        if question["answer"] not in ("A", "B", "C", "D"):
            raise ValueError("A question has an invalid correct-answer key.")
        if not all(option in question["options"] for option in ("A", "B", "C", "D")):
            raise ValueError("Each question must have options A, B, C and D.")

    return data


# ---------- App shell ----------
st.sidebar.title("📚 Navigation")
st.sidebar.caption(f"Signed in as {user_email}")
if st.sidebar.button("Logout"):
    logout()

menu = st.sidebar.radio(
    "Choose an option:",
    [
        "Home",
        "Explain a Topic",
        "Generate a Quiz",
        "Check My Knowledge",
        "Learning History",
        "AI Recommendations",
    ],
)

st.title("🤖 AI Study Buddy")
st.subheader("Your Personal AI-Powered Learning Assistant")

# Load only the signed-in user's records. RLS is the actual security boundary;
# the user_id filter is also included for clarity and efficient queries.
try:
    quiz_history = load_quiz_history()
    assessment_history = load_assessment_history()
except Exception as exc:
    st.error(f"Could not load your private learning data from Supabase: {exc}")
    st.stop()



# ========== Home ==========
if menu == "Home":
    st.header(f"Welcome back, {display_name}! 👋")

    # Calculate quiz statistics
    total_quizzes = len(quiz_history)

    percentages = [
        float(row.get("percentage") or 0)
        for row in quiz_history
    ]

    average_score = (
        sum(percentages) / total_quizzes
        if total_quizzes else 0
    )

    best_score = max(percentages) if percentages else 0

    # Calculate assessment statistics
    assessment_scores = [
        float(row.get("score") or 0)
        for row in assessment_history
        if row.get("score") is not None
    ]

    total_assessments = len(assessment_history)

    assessment_average = (
        sum(assessment_scores) / len(assessment_scores)
        if assessment_scores else 0
    )

        # Learning analytics

    from datetime import date, timedelta

    # Collect learning activity dates
    activity_dates = set()

    for record in quiz_history + assessment_history:
        created_at = record.get("created_at")

        if created_at:
            try:
                activity_date = datetime.fromisoformat(
                    created_at.replace("Z", "+00:00")
                ).date()

                activity_dates.add(activity_date)

            except (ValueError, TypeError):
                pass

    # Calculate learning streak
    today = datetime.now(timezone.utc).date()
    streak = 0

    if activity_dates:
        latest_activity = max(activity_dates)

        if latest_activity >= today - timedelta(days=1):
            current_day = latest_activity

            while current_day in activity_dates:
                streak += 1
                current_day -= timedelta(days=1)

    # Calculate recent performance trend
    score_trend = None

    if len(percentages) >= 2:
        score_trend = percentages[-1] - percentages[-2]

    # Calculate topic-wise average scores
    topic_scores = {}

    for quiz in quiz_history:
        topic = quiz.get('subject', 'General').strip().lower()

        topic_scores.setdefault(topic, []).append(
            float(quiz.get("percentage") or 0)
        )

    topic_averages = {
        topic: sum(scores) / len(scores)
        for topic, scores in topic_scores.items()
    }

    # Determine learning level
    if not total_quizzes or average_score < 50:
        learning_level = "Beginner"
    elif average_score < 75:
        learning_level = "Intermediate"
    else:
        learning_level = "Advanced"

    # Main statistics
    st.subheader("📊 Your Learning Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Quizzes Attempted", total_quizzes)
    col2.metric("Average Quiz Score", f"{average_score:.1f}%")
    col3.metric("Learning Level", learning_level)

    col1, col2, col3 = st.columns(3)

    col1.metric("Best Quiz Score", f"{best_score:.1f}%")
    col2.metric("Knowledge Assessments", total_assessments)
    col3.metric(
        "Average Assessment Score",
        f"{assessment_average:.1f}/100"
    )

    st.divider()
    # Learning Analytics
    st.divider()
    st.subheader("📊 Your Learning Analytics")

    col1, col2, col3 = st.columns(3)
    col1.metric("🔥 Learning Streak", f"{streak} days")

    if score_trend is not None:
        trend_text = f"{score_trend:+.1f}%"
    else:
        trend_text = "Not enough data"

    col2.metric("📈 Score Trend", trend_text)
    col3.metric("📚 Topics Practiced", len(topic_averages))

    # Topic-wise performance
    if topic_averages:
        st.subheader("📖 Topic-wise Performance")
        topic_data = pd.DataFrame({
            "Topic": list(topic_averages.keys()),
            "Average Score": list(topic_averages.values())
        })
        st.bar_chart(topic_data.set_index("Topic"))
    else:
        st.info("Complete a quiz to see topic-wise performance.")

    # Quiz progress chart
    st.subheader("📈 Your Learning Progress")
    if percentages:
        progress_data = pd.DataFrame({
            "Quiz Attempt": [
                f"Quiz {i}" for i in range(1, len(percentages) + 1)
            ],
            "Quiz Score (%)": list(reversed(percentages))
        })
        progress_data = progress_data.set_index("Quiz Attempt")
        st.bar_chart(progress_data)
    else:
        st.info("Complete your first quiz to see your progress!")

    # Recent quiz activity
    st.subheader("📝 Recent Quiz Activity")
    if quiz_history:
        for quiz in quiz_history[:5]:
            with st.expander(
                f"{quiz.get('subject', 'Quiz')} — "
                f"{quiz.get('percentage', 0)}%"
            ):
                st.write(f"Score: {quiz.get('score')}/{quiz.get('total')}")
                st.write(f"Quiz ID: {quiz.get('id')}")
                st.write(f"Date: {quiz.get('created_at', 'Unavailable')}")
    else:
        st.info("No quiz attempts yet.")

    st.divider()

    # Recent knowledge assessments
    st.subheader("🧠 Recent Knowledge Assessments")
    if assessment_history:
        for assessment in assessment_history[:5]:
            with st.expander(
                f"{assessment.get('topic', 'Assessment')} — "
                f"{assessment.get('score', 0)}/100"
            ):
                st.write(
                    f"Understanding: "
                    f"{assessment.get('understanding', 'N/A')}"
                )
                st.write(
                    f"Feedback: "
                    f"{assessment.get('feedback', 'N/A')}"
                )
                st.write(
                    f"Date: "
                    f"{assessment.get('created_at', 'Unavailable')}"
                )
    else:
        st.info("No knowledge assessments yet.")

    st.divider()
    st.caption(
        "Keep learning every day! Your progress is saved securely."
    )


# ---------- Explain a Topic ----------
elif menu == "Explain a Topic":
    st.header("📖 Explain a Topic")
    topic = st.text_input("What would you like to learn?")

    if st.button("Explain", type="primary"):
        if not topic.strip():
            st.warning("Please enter a topic.")
        else:
            prompt = (
                f"Explain {topic.strip()} to a beginner. Use simple language, "
                "practical examples and Python code wherever relevant. "
                "Structure the answer with useful headings."
            )
            with st.spinner("AI is preparing your explanation..."):
                answer = ask_ai(prompt)
            st.markdown("### 📚 AI Explanation")
            st.markdown(answer)


# ---------- Generate a Quiz ----------
elif menu == "Generate a Quiz":
    st.header("📝 Generate a Quiz")
    topic = st.text_input("Enter a topic for your quiz")
    difficulty = st.selectbox("Choose difficulty", ["Beginner", "Intermediate", "Advanced"])

    if st.button("Generate Quiz", type="primary"):
        if not topic.strip():
            st.warning("Please enter a topic.")
        else:
            prompt = f"""
Create exactly 5 multiple-choice questions about {topic.strip()}
at {difficulty} level. Return ONLY valid JSON, with no Markdown fences,
using this exact structure:
{{
  "questions": [
    {{
      "question": "Question text",
      "options": {{"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"}},
      "answer": "A",
      "explanation": "Why this answer is correct"
    }}
  ]
}}
The answer field must be exactly A, B, C or D.
"""
            with st.spinner("Generating your quiz..."):
                raw_quiz = ask_ai(prompt)

            try:
                quiz_data = parse_quiz_json(raw_quiz)
                st.session_state["quiz_data"] = quiz_data
                st.session_state["quiz_topic"] = topic.strip()
                st.session_state["quiz_difficulty"] = difficulty
                st.session_state["quiz_submitted"] = False
                st.session_state.pop("quiz_score", None)
            except (json.JSONDecodeError, ValueError, TypeError) as exc:
                st.error(f"Could not process the generated quiz: {exc}")
                st.code(raw_quiz)

    if "quiz_data" in st.session_state:
        quiz_data = st.session_state["quiz_data"]
        st.divider()
        st.subheader(f"📚 {st.session_state['quiz_topic']} — {st.session_state['quiz_difficulty']}")

        if not st.session_state.get("quiz_submitted", False):
            with st.form("quiz_form"):
                answers = {}
                for index, question in enumerate(quiz_data["questions"]):
                    st.markdown(f"### Question {index + 1}")
                    st.write(question["question"])
                    answers[index] = st.radio(
                        "Choose your answer:",
                        ["A", "B", "C", "D"],
                        format_func=lambda key, opts=question["options"]: f"{key}. {opts[key]}",
                        key=f"quiz_answer_{index}",
                    )
                    st.divider()
                submitted = st.form_submit_button("Submit Quiz")

            if submitted:
                score = sum(
                    answers[index] == question["answer"]
                    for index, question in enumerate(quiz_data["questions"])
                )
                total = len(quiz_data["questions"])
                try:
                    save_quiz_result(st.session_state["quiz_topic"], score, total)
                    st.session_state["quiz_score"] = int(score)
                    st.session_state["quiz_submitted"] = True
                    st.rerun()
                except Exception as exc:
                    st.error(f"Your result could not be saved to Supabase: {exc}")

        if st.session_state.get("quiz_submitted", False):
            score = st.session_state["quiz_score"]
            total = len(quiz_data["questions"])
            percentage = score / total * 100
            st.subheader("🏆 Your Quiz Results")
            st.metric("Your Score", f"{score}/{total}")
            st.metric("Percentage", f"{percentage:.1f}%")

            if percentage >= 80:
                st.success("Excellent work! You're doing great! 🎉")
            elif percentage >= 60:
                st.info("Good effort! Keep practising! 👍")
            else:
                st.warning("Keep learning! You'll improve with practice. 💪")

            st.subheader("📖 Answer Review")
            for index, question in enumerate(quiz_data["questions"]):
                st.markdown(f"**Question {index + 1}: {question['question']}**")
                st.write(f"Correct answer: {question['answer']}. {question['options'][question['answer']]}")
                st.write(f"Explanation: {question['explanation']}")
                st.divider()


# ---------- Check My Knowledge ----------
elif menu == "Check My Knowledge":
    st.header("🧠 Check My Knowledge")
    st.write("Test your understanding with AI-powered feedback!")

    topic = st.text_input("What topic have you studied?", placeholder="e.g. Python Functions")
    understanding = st.text_area(
        "Explain what you have learned in your own words:",
        placeholder="Write your explanation here...",
        height=200,
    )

    if st.button("Evaluate My Understanding", type="primary"):
        if not topic.strip() or not understanding.strip():
            st.warning("Please enter both a topic and your explanation.")
        else:
            prompt = f"""
You are a friendly, experienced programming tutor.
A student has studied: {topic.strip()}
Their explanation:
{understanding.strip()}

Evaluate their understanding honestly. Your FIRST line must be exactly:
SCORE: 78
Replace 78 with an integer score from 0 to 100. Then include:
## What You Got Right
## What Needs Improvement
## Correct Explanation
## Recommended Next Steps
Suggest 3 next steps.
## Follow-up Questions
Ask 3 questions to test their understanding.
Be encouraging, accurate and constructive. Do not give an arbitrary high score.
"""
            with st.spinner("🧠 AI is evaluating your understanding..."):
                feedback = ask_ai(prompt)

            match = re.search(r"(?im)^\s*SCORE:\s*(\d{1,3})\s*$", feedback)
            if not match:
                st.error("The AI response did not contain a valid SCORE line. Please try again.")
                st.markdown(feedback)
            else:
                score = max(0, min(int(match.group(1)), 100))
                feedback_body = re.sub(
                    r"(?im)^\s*SCORE:\s*\d{1,3}\s*$", "", feedback, count=1
                ).strip()
                try:
                    save_assessment(topic.strip(), understanding.strip(), feedback, score)
                    st.success("Your assessment has been saved to your account.")
                    st.subheader("📊 Your Learning Assessment")
                    st.metric("Understanding Score", f"{score}/100")
                    st.progress(score / 100)
                    st.markdown(feedback_body)
                except Exception as exc:
                    st.error(f"Your assessment could not be saved to Supabase: {exc}")


# ---------- Learning History ----------
elif menu == "Learning History":
    st.header("📊 Learning History")
    if quiz_history:
        st.success(f"You have completed {len(quiz_history)} quiz(es).")
        st.subheader("Your Previous Quiz Attempts")
        for index, quiz in enumerate(quiz_history, 1):
            with st.expander(
                f"Quiz {index}: {quiz.get('subject', 'Untitled')} — {float(quiz.get('percentage') or 0):.1f}%"
            ):
                st.write(f"**Score:** {quiz.get('score')}/{quiz.get('total')}")
                st.write(f"**Percentage:** {quiz.get('percentage')}%")
                st.write(f"**Date:** {quiz.get('created_at', 'Not recorded')}")
    else:
        st.info("No quiz history found. Complete your first quiz!")

    st.divider()
    st.subheader("🧠 Your AI Knowledge Assessments")
    if assessment_history:
        for index, assessment in enumerate(assessment_history, 1):
            with st.expander(
                f"Assessment {index}: {assessment.get('topic', 'Unknown topic')} — {assessment.get('score', 0)}/100"
            ):
                st.write(f"**Date:** {assessment.get('created_at', 'Not recorded')}")
                st.markdown("**Your explanation**")
                st.write(assessment.get("understanding", ""))
                st.markdown("**AI feedback**")
                st.markdown(assessment.get("feedback", ""))
    else:
        st.info("No AI assessments found. Complete your first knowledge assessment!")



# ---------- AI Recommendations ----------
elif menu == "AI Recommendations":
    st.header("🚀 AI Recommendations")
    st.write("Your personalized Python learning roadmap.")

    if st.button("Generate My Learning Plan", type="primary"):

        quiz_data = [
            {
                "topic": row.get("subject", "Unknown"),
                "score": row.get("percentage", 0)
            }
            for row in quiz_history
        ]

        assessment_data = [
            {
                "topic": row.get("topic", "Unknown"),
                "understanding": row.get("understanding", ""),
                "score": row.get("score", 0),
                "feedback": row.get("feedback", "")
            }
            for row in assessment_history
        ]

        prompt = f"""
You are an expert Python programming tutor.
Analyze the student's actual learning history carefully.

Quiz results:
{json.dumps(quiz_data, indent=2)}

Knowledge assessments:
{json.dumps(assessment_data, indent=2)}

Create a personalized Python learning plan with these
five sections:

## 1. Overall Learning Progress
Create a Markdown table with columns:
Area | Evidence | Current Mastery

Include quiz performance and assessment performance.
Use actual scores from the supplied history.

## 2. Topics You're Strong In
Create a Markdown table with columns:
Topic | Why It's a Strength

Every row must have a meaningful explanation.
Only identify strengths supported by the history.

## 3. Topics That Need Improvement
Create a Markdown table with columns:
Area | Specific Gaps

Every row must contain a meaningful explanation.
If there is insufficient evidence, say so honestly.

## 4. Five Recommended Topics to Study Next
Create a numbered list of five relevant Python topics.
For each topic, explain what the student will learn.

## 5. Practical 7-Day Python Study Roadmap
Create a Markdown table with columns:
Day | Goal | Mini-Lesson | Hands-On Exercise

Include all seven days with practical exercises.

IMPORTANT:
- Never leave table cells empty.
- Do not invent quiz scores or assessment results.
- Base recommendations on actual learning history.
- If information is unavailable, explicitly say so.
- Use beginner-friendly explanations.
- Make the roadmap practical and achievable.
- Format everything using clean Markdown.
"""

        with st.spinner("Analyzing your learning progress..."):
            recommendations = ask_ai(prompt)

        st.subheader("📚 Your Personalized Learning Plan")
        st.markdown(recommendations)
