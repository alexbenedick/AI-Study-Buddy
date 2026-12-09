
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env
load_dotenv()

# Retrieve the Groq API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found! Check your .env file.")

# Connect to Groq
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# Send our first question to the AI
response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "system",
            "content": "You are a friendly Python tutor. Explain concepts to beginners."
        },
        {
            "role": "user",
            "content":input("what would you like to learn today: ")
        }
    ]
)

# Display the AI response
print("\n===== AI STUDY BUDDY =====")
print(response.choices[0].message.content)
