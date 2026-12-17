# 🤖 AI Study Buddy

### Your Personal AI-Powered Learning Assistant

AI Study Buddy is an AI-powered learning application built using Python and Streamlit. It helps students understand programming concepts, generate quizzes, assess their knowledge, track learning progress, and receive personalised study recommendations.

The application integrates Groq's LLM API for AI-powered responses and Supabase for user authentication and cloud database management.

## ✨ Features

- 📚 AI-powered topic explanations
- 📝 Automated quiz generation
- 🧠 Knowledge assessments with personalised feedback
- 📊 Learning history and performance tracking
- 🎯 AI-powered personalised learning recommendations
- 📅 Seven-day structured learning plans
- 🔐 User registration and login using Supabase Authentication
- ☁️ Cloud-based storage of individual learning records

## 🛠️ Technologies Used

- Python
- Streamlit
- Groq API
- OpenAI Python SDK (OpenAI-compatible API integration)
- Supabase Authentication
- Supabase PostgreSQL Database
- Python-dotenv
- JSON

## 🏗️ Application Architecture

1. Users register or log in through Supabase Authentication.
2. Streamlit manages the application's user interface and Python logic.
3. Groq API generates AI-powered explanations, quizzes, and feedback.
4. Supabase stores quiz results, knowledge assessments, and learning history.
5. The application analyses individual user performance to generate personalised seven-day learning recommendations.

## 🔒 Security

- Supabase handles user authentication and session management.
- User records are associated with authenticated user IDs.
- API credentials are stored in environment variables.
- Database Row Level Security (RLS) should enforce user-level data isolation.

## 📁 Project Structure

```text
AI-Study-Buddy/
│
├── app.py
├── auth.py
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env (not committed)
```

## ⚙️ Installation

1. Clone the repository:

```bash
git clone https://github.com/alexbenedick/AI-Study-Buddy.git
```

2. Navigate into the project:

```bash
cd AI-Study-Buddy
```

3. Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Configure your `.env` file with:

```env
GROQ_API_KEY=your_groq_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_publishable_key
```

6. Run the application:

```bash
streamlit run app.py
```

## 🚀 Future Improvements

- Advanced learning analytics
- More AI-powered learning paths
- Expanded subject support
- Improved adaptive learning recommendations

---

**Developed as a hands-on project exploring Python, Generative AI, API integration, authentication, and cloud database management.**
