import os
from dotenv import load_dotenv
from openai import OpenAI
import json
from pathlib import Path

HISTORY_FILE = Path(__file__).resolve().parent / "quiz_history.json"

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

def ask_ai(prompt, json_mode=False):

    request_options = {}

    if json_mode:
        request_options["response_format"] = {
            "type": "json_object"
        }
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        
        messages=[
            {
                "role": "system",
                "content": "You are a friendly and patient study tutor."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        **request_options

    )

    return response.choices[0].message.content

def save_quiz_result(name, subject, score, total):

    result = {
        "name": name,
        "subject": subject,
        "score": score,
        "total": total,
        "percentage": (score / total) * 100
    }

    with HISTORY_FILE.open("a", encoding="utf-8") as file:
        json.dump(result, file)
        file.write("\n")

def generate_quiz():

    topic = input("What topic would you like a quiz on? ")

    # Ask the student to select difficulty

    print("\nChoose your quiz difficulty:")
    print("1. Beginner")
    print("2. Intermediate")
    print("3. Advanced")

    difficulty_options = {
        "1": "Beginner",
        "2": "Intermediate",
        "3": "Advanced"
    }

    difficulty = input("Enter your choice (1/2/3): ").strip()

    while difficulty not in difficulty_options:
        print("Invalid choice. Please select 1, 2 or 3.")
        difficulty = input("Enter your choice (1/2/3): ").strip()

    difficulty = difficulty_options[difficulty]

    print(f"\nGenerating a {difficulty} level quiz...")


    if topic.strip() == "":
        print("Please enter a valid topic.")
        return

    prompt = f"""
    Create exactly 5 multiple-choice questions about {topic}.
    The difficulty level must be {difficulty}.

    Each question must have:
    - One question
    - Four options (A, B, C, D)
    - One correct answer
    - A short explanation

    Return ONLY valid JSON in this format:

    {{
        "questions": [
            {{
                "question": "Question here",
                "options": {{
                    "A": "Option A",
                    "B": "Option B",
                    "C": "Option C",
                    "D": "Option D"
                }},
                "correct_answer": "A",
                "explanation": "Explanation here"
            }}
        ]
    }}

    Make the questions suitable for beginners.
    """

    response = ask_ai(prompt, json_mode=True)

    try:
        quiz = json.loads(response)

        score = 0

        for i, question in enumerate(quiz["questions"], start=1):

            print(f"\nQuestion {i}: {question['question']}")

            for option, answer in question["options"].items():
                print(f"{option}. {answer}")

            user_answer = input("Your answer (A/B/C/D): ").strip().upper()

            if user_answer not in ["A", "B", "C", "D"]:
                print("Invalid answer. Question marked incorrect.")

            elif user_answer == question["correct_answer"]:
                print("Correct!")
                score += 1

            else:
                print("Incorrect!")
                print("Correct answer:", question["correct_answer"])

            print("Explanation:", question["explanation"])

        print("\n===== QUIZ RESULTS =====")
        print(f"Your score: {score}/5")

        percentage = (score / 5) * 100
        print(f"Percentage: {percentage}%")
        student_name = input("Enter your name to save the result: ").strip()
        save_quiz_result(student_name, topic, score, 5)
        print("Your quiz result has been saved!")

    except json.JSONDecodeError:
        print("Could not process the AI response.")
        print("AI response:", response)


def check_knowledge():

    print("\n===== CHECK MY KNOWLEDGE =====")

    topic = input("What topic would you like to test yourself on? ").strip()

    if topic == "":
        print("Please enter a valid topic.")
        return

    print("\nGenerating your questions...")

    # Step 1: Generate questions using AI

    prompt = f"""
    You are an experienced and friendly programming tutor.

    Generate exactly 5 short-answer questions
    to test a student's understanding of {topic}.

    Instructions:
    1. Start with basic questions.
    2. Gradually increase the difficulty.
    3. Test actual understanding, not memorization.
    4. Do not provide the answers.
    5. Number the questions from 1 to 5.

    Return only the questions.
    """

    questions = ask_ai(prompt)

    print("\n===== YOUR QUESTIONS =====")
    print(questions)

    # Step 2: Collect student's answers

    answers = []

    for i in range(1, 6):

        answer = input(f"\nYour answer to question {i}: ").strip()

        if answer == "":
            answer = "No answer provided."

        answers.append(answer)

    # Step 3: Ask AI to evaluate the answers

    evaluation_prompt = f"""
    You are a friendly and patient programming tutor.

    Evaluate the student's understanding of {topic}.

    Here are the questions:
    {questions}

    Here are the student's answers:
    {answers}

    Evaluate all 5 answers carefully.

    Give the student:

    1. A score out of 10.
    2. Individual feedback for each answer.
    3. Correct explanations for incorrect answers.
    4. Three strengths demonstrated by the student.
    5. Three areas that need improvement.
    6. An encouraging final message.

    Award partial marks where appropriate.
    Be fair, accurate and constructive.
    """

    print("\nEvaluating your answers...")

    result = ask_ai(evaluation_prompt)

    # Step 4: Display results

    print("\n===== YOUR PERFORMANCE REPORT =====")
    print(result)

    print("\n===== KNOWLEDGE CHECK COMPLETED =====")

def welcome():
    print("         AI STUDY BUDDY")
    name=input("what is your name :").strip().title()
    while name=="":
        print("enter a valid name")
        name=input("what is your name :").strip().title()
        
    sub= input("what subject or topic you want to study :").strip().title()
    while sub=="":
        print("enter a valid sub")
        sub= input("what subject or topic you want to study :").strip().title()

    level = input("What is your programming level? ").strip().title()
    while level == "":
        print("Please enter a valid programming level!")
        level = input("What is your programming level? ").strip().title()
    
    
    print("\n" + "=" * 55)
    print("          🤖 AI STUDY BUDDY 🤖")
    print("       YOUR PERSONAL AI LEARNING ASSISTANT")
    print("=" * 55)

    print(f"\n  Welcome, {name}!")

    print("\n  YOUR LEARNING PROFILE")
    print("  " + "-" * 35)
    print(f"  Student Name : {name}")
    print(f"  Subject      : {sub}")
    print(f"  Level        : {level}")

    print("\n" + "=" * 55)
    print("       READY TO START LEARNING?")
    print("=" * 55)



def view_history():

    print("\n===== YOUR LEARNING HISTORY =====")

    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as file:

            history = []

            for line in file:
                if line.strip():
                    history.append(json.loads(line))

            if not history:
                print("No quiz history available yet.")
                return

            total_percentage = 0

            for i, result in enumerate(history, start=1):

                print(f"\nQuiz {i}")
                print(f"Student: {result['name']}")
                print(f"Subject: {result['subject']}")
                print(f"Score: {result['score']}/{result['total']}")
                print(f"Percentage: {result['percentage']}%")

                total_percentage += result['percentage']

            average = total_percentage / len(history)

            print("\n===== OVERALL PERFORMANCE =====")
            print(f"Total quizzes: {len(history)}")
            print(f"Average percentage: {average:.2f}%")

    except FileNotFoundError:
        print("No quiz history found.")

    except (json.JSONDecodeError, KeyError, TypeError):
        print("Unable to read quiz history.")


def progress_report():

    print("\n===== YOUR LEARNING PROGRESS =====")

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = [
                json.loads(line)
                for line in file
                if line.strip()
            ]

        if not history:
            print("No quiz records available yet.")
            return

        total_quizzes = len(history)

        average_score = sum(
            quiz["percentage"] for quiz in history
        ) / total_quizzes

        best_score = max(
            quiz["percentage"] for quiz in history
        )

        print(f"\nTotal quizzes attempted: {total_quizzes}")
        print(f"Average score: {average_score:.1f}%")
        print(f"Best score: {best_score:.1f}%")

        # Analyze performance by topic
        topic_scores = {}

        for quiz in history:
            topic = quiz["subject"]

            if topic not in topic_scores:
                topic_scores[topic] = []

            topic_scores[topic].append(quiz["percentage"])

        print("\n===== TOPIC PERFORMANCE =====")

        for topic, scores in topic_scores.items():
            topic_average = sum(scores) / len(scores)

            print(f"{topic}: {topic_average:.1f}%")

        weakest_topic = min(
            topic_scores,
            key=lambda topic: sum(topic_scores[topic]) /
            len(topic_scores[topic])
        )

        strongest_topic = max(
            topic_scores,
            key=lambda topic: sum(topic_scores[topic]) /
            len(topic_scores[topic])
        )

        print("\n===== PERSONALIZED RECOMMENDATIONS =====")
        print(f"Strongest topic: {strongest_topic}")
        print(f"Topic to improve: {weakest_topic}")

        print(f"\nRecommendation: Spend more time practising {weakest_topic}.")

    except FileNotFoundError:
        print("No learning history found.")

    except (json.JSONDecodeError, KeyError, TypeError):
        print("Unable to process your learning history.")

def smart_recommendations():

    print("\n===== SMART AI LEARNING RECOMMENDATIONS =====")

    history = []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    history.append(json.loads(line))

        if not history:
            print("Take some quizzes first to receive recommendations!")
            return

        performance = {}

        for quiz in history:
            topic = quiz["subject"]
            percentage = quiz["percentage"]

            if topic not in performance:
                performance[topic] = []

            performance[topic].append(percentage)

        summary = ""

        for topic, scores in performance.items():
            average = sum(scores) / len(scores)

            summary += (
                f"{topic}: Average score {average:.1f}% "
                f"across {len(scores)} quizzes\n"
            )

        prompt = f"""
You are a friendly AI programming tutor.

Analyze this student's quiz performance:

{summary}

Create a personalized learning plan.

Include:
1. Strongest topic.
2. Weakest topic.
3. Three topics to study next.
4. A practical 7-day study plan.
5. Encouraging advice.

Keep the recommendations beginner-friendly and practical.
"""

        print("\nAnalyzing your learning performance...")

        recommendation = ask_ai(prompt)

        print("\n===== YOUR PERSONALIZED AI STUDY PLAN =====")
        print(recommendation)

    except FileNotFoundError:
        print("No quiz history found.")

    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        print("Could not process quiz history:", error)

def study_menu():
    while True:
        print("\n" + "=" * 45)
        print("             MAIN MENU")
        print("=" * 45)

        print("  [1] 📚 Explain a Topic")
        print("  [2] 📝 Generate a Quiz")
        print("  [3] 🧠 Check My Knowledge")
        print("  [4] 📖 View Learning History")
        print("  [5] 📊 View Learning Progress")
        print("  [6] 🤖 Smart AI Recommendations")
        print("  [7] 🚪 Exit")

        print("=" * 45)

        choice=input("enter a choice: ")
        if choice == "1":
            topic = input("What topic would you like me to explain? ")

            prompt = f"""
            Explain {topic} in simple language.
            Give a practical example.
            Explain it step by step.
            """

            answer = ask_ai(prompt)

            print("\n===== AI EXPLANATION =====")
            print(answer)
        elif choice=="2":
            generate_quiz()
        elif choice=="3":
            check_knowledge()
        elif choice == "4":
            view_history()
        elif choice == "5":
            progress_report()
        elif choice == "6":
            smart_recommendations()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("please enter valid choice")
welcome()
study_menu()