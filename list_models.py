from google import genai
from dotenv import load_dotenv
import os

# Load .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: GEMINI_API_KEY is missing in .env file")
    exit()

client = genai.Client(api_key=api_key)

print("\n=== Available Gemini Models in this SDK ===\n")
for model in client.models.list():
    print(model.name)
