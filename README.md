
# 🤖 AI Study Buddy

### Your Personal AI-Powered Learning Assistant

AI Study Buddy is a Python-based AI learning assistant powered by Groq. It helps students understand programming concepts, generate quizzes, evaluate their knowledge, track learning progress, and receive personalized study recommendations.

## ✨ Features

- 📚 AI-powered topic explanations
- 📝 Automated quiz generation
- 🧠 Knowledge assessment with feedback
- 📊 Learning history and performance tracking
- 🎯 Personalized learning recommendations
- 💾 Persistent quiz history using JSON

## 🛠️ Technologies Used

- Python
- Groq API
- OpenAI Python SDK
- python-dotenv
- JSON

## 📁 Project Structure

AI-Study-Buddy/
│
├── main.py
├── quiz_history.json
├── requirements.txt
├── .env
├── .gitignore
└── README.md

## ⚙️ Installation

1. Clone this repository:

   git clone YOUR_GITHUB_REPOSITORY_URL

2. Navigate to the project folder:

   cd AI-Study-Buddy

3. Create a virtual environment:

   python -m venv venv

4. Activate the virtual environment:

   Mac/Linux:
   source venv/bin/activate

   Windows:
   venv\Scripts\activate

5. Install dependencies:

   pip install -r requirements.txt

6. Create a `.env` file and add your Groq API key:

   GROQ_API_KEY=your_api_key_here

7. Run the application:

   python main.py

## 🔐 Security

Never upload your API keys or `.env` file to GitHub.

## 🚀 Future Improvements

- Web-based user interface
- Student login and authentication
- Visual learning analytics
- More advanced AI tutoring capabilities

## 👨‍💻 Author

Alex Benedick
