import streamlit as st
import re
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime

HISTORY_FILE = Path(__file__).parent / "quiz_history.jsonl"


def save_quiz_result(name, subject, score, total):

    result = {
        "name": name,
        "subject": subject,
        "score": score,
        "total": total,
        "percentage": round((score / total) * 100, 2)
    }

    with open(HISTORY_FILE, "a", encoding="utf-8") as file:
        json.dump(result, file)
        file.write("\n")

# Assessment history file
ASSESSMENT_FILE = Path(__file__).parent / "assessment_history.json"


# Save AI knowledge assessments
def save_assessment(topic, understanding, feedback, score):
    history = []

    if ASSESSMENT_FILE.exists():
        try:
            with open(ASSESSMENT_FILE, "r", encoding="utf-8") as file:
                history = json.load(file)

            if not isinstance(history, list):
                history = []

        except (json.JSONDecodeError, OSError):
            history = []

    assessment = {
        "topic": topic,
        "understanding": understanding,
        "feedback": feedback,
        "score": score,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    history.append(assessment)

    with open(ASSESSMENT_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)

# Load environment variables
load_dotenv()

# Connect to Groq
api_key = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# AI function
def ask_ai(prompt):

    if not api_key:
        return "Groq API key not found. Check your .env file."

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": "You are a friendly and patient Python tutor."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Something went wrong: {e}"


# Page configuration
st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="🤖",
    layout="wide"
)

# Application title
st.title("🤖 AI Study Buddy")

st.subheader("Your Personal AI-Powered Learning Assistant")

st.write(
    "Welcome! I'm your AI Study Buddy. "
    "Let's make learning Python easier and smarter."
)

# Sidebar
st.sidebar.title("📚 Navigation")

menu = st.sidebar.radio(
    "Choose an option:",
    [
        "Home",
        "Explain a Topic",
        "Generate a Quiz",
        "Check My Knowledge",
        "Learning History",
        "AI Recommendations"
    ]
)

# Load quiz history
def load_quiz_history():
    history = []

    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            for line in file:
                try:
                    history.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    return history

# Home page
if menu == "Home":

    st.header("Welcome to your learning dashboard!")

    
    # Load saved quiz history
    history = load_quiz_history()

    # Calculate dashboard statistics
    total_quizzes = len(history)

    if total_quizzes > 0:

        average_score = sum(
            quiz["percentage"] for quiz in history
        ) / total_quizzes

        best_score = max(
            quiz["percentage"] for quiz in history
        )

        if average_score < 50:
            learning_level = "Beginner"
        elif average_score < 75:
            learning_level = "Intermediate"
        else:
            learning_level = "Advanced"

    else:
        average_score = 0
        best_score = 0
        learning_level = "Beginner"

    # Display metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Quizzes Attempted", total_quizzes)

    with col2:
        st.metric("Average Score", f"{average_score:.1f}%")

    with col3:
        st.metric("Learning Level", learning_level)

    st.metric("Best Quiz Score", f"{best_score:.1f}%")


# Learning performance chart
    if history:
        st.subheader("📈 Your Learning Progress")

        scores = [
            quiz["percentage"] for quiz in history
        ]

        st.line_chart(scores)

    else:
        st.info("Complete your first quiz to see your progress!")

        st.info("Select an option from the sidebar to get started!")

# Topic explanation
elif menu == "Explain a Topic":

    st.header("📖 Explain a Topic")

    topic = st.text_input("What would you like to learn?")

    if st.button("Explain"):

        if topic:

            with st.spinner("AI is preparing your explanation..."):

                prompt = f"""
                Explain {topic} to a beginner.
                Use simple language, practical examples,
                and Python code wherever relevant.
                """

                answer = ask_ai(prompt)

            st.markdown("### 📚 AI Explanation")
            st.markdown(answer)

        else:
            st.warning("Please enter a topic.")

# Quiz section


# Quiz section
elif menu == "Generate a Quiz":

    st.header("📝 Generate a Quiz")

    topic = st.text_input("Enter a topic for your quiz")

    difficulty = st.selectbox(
        "Choose difficulty",
        ["Beginner", "Intermediate", "Advanced"]
    )

    if st.button("Generate Quiz"):

        if topic:

            prompt = f"""
            Create exactly 5 multiple-choice questions about {topic}
            at {difficulty} level.

            Return ONLY valid JSON in this format:

            {{
                "questions": [
                    {{
                        "question": "Your question",
                        "options": {{
                            "A": "Option A",
                            "B": "Option B",
                            "C": "Option C",
                            "D": "Option D"
                        }},
                        "answer": "A",
                        "explanation": "Explain why A is correct"
                    }}
                ]
            }}

            Make sure answer contains only A, B, C, or D.
            """

            with st.spinner("Generating your quiz..."):

                try:
                    quiz = ask_ai(prompt)
                    quiz_data = json.loads(quiz)

                    if len(quiz_data["questions"]) != 5:
                        raise ValueError("AI did not generate 5 questions.")

                    st.session_state["quiz_data"] = quiz_data
                    st.session_state["quiz_topic"] = topic
                    st.session_state["quiz_difficulty"] = difficulty
                    st.session_state["quiz_submitted"] = False

                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    st.error(f"Could not process the quiz: {e}")

        else:
            st.warning("Please enter a topic.")

    # Display interactive quiz
    if "quiz_data" in st.session_state:

        quiz_data = st.session_state["quiz_data"]

        st.divider()
        st.subheader(f"📚 {st.session_state['quiz_topic']} Quiz")

        with st.form("quiz_form"):

            answers = {}

            for i, question in enumerate(quiz_data["questions"]):

                st.markdown(f"### Question {i + 1}")
                st.write(question["question"])

                options = question["options"]

                selected = st.radio(
                    "Choose your answer:",
                    list(options.keys()),
                    format_func=lambda x: f"{x}. {options[x]}",
                    key=f"answer_{i}"
                )

                answers[i] = selected

                st.divider()

            submitted = st.form_submit_button("Submit Quiz")

        if submitted:

            score = 0

            for i, question in enumerate(quiz_data["questions"]):

                if answers[i] == question["answer"]:
                    score += 1
                # Save quiz result permanently
            total = len(quiz_data["questions"])

            save_quiz_result(
                "Alex",
                topic,
                score,
                total
            )
            st.session_state["quiz_score"] = score
            st.session_state["quiz_submitted"] = True

        # Display results
        if st.session_state.get("quiz_submitted", False):

            score = st.session_state["quiz_score"]
            total = len(quiz_data["questions"])
            percentage = (score / total) * 100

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

            for i, question in enumerate(quiz_data["questions"]):

                correct = question["answer"]

                st.markdown(f"**Question {i + 1}: {question['question']}**")

                st.write(f"Correct answer: {correct}")

                st.write(
                    f"Explanation: {question['explanation']}"
                )

                st.divider()


# Knowledge section

# Knowledge section
elif menu == "Check My Knowledge":

    st.header("🧠 Check My Knowledge")
    st.write("Test your understanding with AI-powered feedback!")

    # Topic input
    topic = st.text_input(
        "What topic have you studied?",
        placeholder="e.g. Python Functions"
    )

    # Student explanation
    understanding = st.text_area(
        "Explain what you have learned in your own words:",
        placeholder="Write your explanation here...",
        height=200
    )

    # Evaluate button
    if st.button("Evaluate My Understanding"):

        if not topic.strip() or not understanding.strip():
            st.warning("Please enter both a topic and your explanation.")

        else:
            prompt = f"""
            You are a friendly and experienced programming tutor.

            A student has studied: {topic}

            Here is the student's explanation:
            {understanding}

            Evaluate the student's understanding.

            Provide your response in this format:
            ## Understanding Score
            Your FIRST line MUST be exactly in this format:
            SCORE: 78

            Replace 78 with the actual integer score from 0 to 100.
            Then provide the remaining feedback sections.

            ## What You Got Right
            Explain the concepts the student understood correctly.

            ## What Needs Improvement
            Identify missing or incorrect concepts.

            ## Correct Explanation
            Explain the topic in simple beginner-friendly language.

            ## Recommended Next Steps
            Suggest 3 things the student should study next.

            ## Follow-up Questions
            Ask 3 questions to test their understanding.

            Be encouraging, accurate and constructive.
            Do not give an arbitrary high score.
            """

            with st.spinner("🧠 AI is evaluating your understanding..."):

                try:
                    feedback = ask_ai(prompt)

                    # Extract numerical score from anywhere in AI response
                    import re

                    score_match = re.search(
                        r"SCORE:\s*(\d{1,3})",
                        feedback,
                        re.IGNORECASE
                    )

                    if score_match:
                        score = int(score_match.group(1))
                        score = max(0, min(score, 100))
                    else:
                        score = 0
                        st.warning("Could not extract the assessment score.")

                    # Remove score line from feedback
                    feedback_body = re.sub(
                        r"(?im)^\s*SCORE:\s*\d{1,3}\s*$",
                        "",
                        feedback
                    ).strip()

                    # Save assessment permanently
                    save_assessment(topic, understanding, feedback, score)

                    st.success("Your assessment has been saved!")

                    st.markdown("## 📊 Your Learning Assessment")

                    st.metric("Understanding Score", f"{score}/100")

                    st.progress(score / 100)

                    st.markdown(feedback_body)

                except Exception as e:
                    st.error(f"Something went wrong: {e}")

# History section
elif menu == "Learning History":
    st.header("📊 Learning History")

    history = load_quiz_history()

    if history:
        st.success(f"You have completed {len(history)} quizzes!")

        st.subheader("Your Previous Quiz Attempts")

        for i, quiz in enumerate(reversed(history), 1):
            with st.expander(
                f"Quiz {i}: {quiz['subject']} - {quiz['percentage']}%"
            ):
                st.write(f"**Name:** {quiz['name']}")
                st.write(f"**Subject:** {quiz['subject']}")
                st.write(f"**Score:** {quiz['score']}/{quiz['total']}")
                st.write(f"**Percentage:** {quiz['percentage']}%")

    else:
        st.info("No quiz history found. Complete your first quiz!")


    # AI Assessment History
    st.divider()
    st.subheader("🧠 Your AI Knowledge Assessments")

    assessment_history = []

    if ASSESSMENT_FILE.exists():
        try:
            with open(ASSESSMENT_FILE, "r", encoding="utf-8") as file:
                assessment_history = json.load(file)

            if not isinstance(assessment_history, list):
                assessment_history = []

        except (json.JSONDecodeError, OSError):
            st.warning("Could not load assessment history.")
            assessment_history = []

    if assessment_history:

        st.success(
            f"You have completed {len(assessment_history)} AI assessments!"
        )

        for i, assessment in enumerate(
            reversed(assessment_history), 1
        ):

            topic = assessment.get("topic", "Unknown Topic")
            date = assessment.get("date", "Unknown Date")

            with st.expander(
                f"Assessment {i}: {topic} — {date}"
            ):

                st.markdown("### 📚 Topic")
                st.write(topic)

                st.markdown("### 📝 Your Explanation")
                st.write(
                    assessment.get("understanding", "")
                )

                st.markdown("### 🤖 AI Feedback")
                st.markdown(
                    assessment.get("feedback", "")
                )

    else:
        st.info(
            "No AI assessments found. Complete your first knowledge assessment!"
        )

# Recommendations

elif menu == "AI Recommendations":

    st.header("🚀 AI Recommendations")
    st.write("Your personalized Python learning roadmap.")

    if st.button("Generate My Learning Plan"):

        history = load_quiz_history()

        assessment_history = []

        if ASSESSMENT_FILE.exists():
            try:
                with open(ASSESSMENT_FILE, "r", encoding="utf-8") as file:
                    assessment_history = json.load(file)
            except (json.JSONDecodeError, OSError):
                assessment_history = []

        quiz_data = [
            {
                "topic": q.get("subject", "Unknown"),
                "score": q.get("percentage", 0)
            }
            for q in history
        ]

        assessment_data = [
    {
        "topic": a.get("topic", "Unknown"),
        "understanding": a.get("understanding", ""),
        "score": a.get("score", "Not recorded"),
        "feedback": a.get("feedback", "")
    }
    for a in assessment_history
]

        prompt = f"""
        You are an expert Python programming tutor.

        Analyze this student's learning history.

        Quiz Results:
        {json.dumps(quiz_data, indent=2)}

        Knowledge Assessments:
        {json.dumps(assessment_data, indent=2)}

        Create a personalized learning plan.

        Include:
        1. Overall learning progress.
        2. Topics the student is strong in.
        3. Topics that need improvement.
        4. Five recommended topics to study next.
        5. A practical 7-day Python study roadmap.

        Be specific, encouraging and beginner-friendly.
        """

        with st.spinner("Analyzing your learning progress..."):
            recommendations = ask_ai(prompt)

        st.subheader("📚 Your Personalized Learning Plan")
        st.markdown(recommendations)
