
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send first message
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Hello Gemini! I am building NetGuardian AI, a network troubleshooting agent. Introduce yourself briefly."
)

print("GEMINI AI RESPONSE")
print("------------------")
print(response.text)
