import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

prompt = "Generate 15 basic MCQs on Python and Linux for a job interview."

print("--- Running Basic Script ---")
try:
    response = client.models.generate_content(
        model='gemma-3-1b-it', 
        contents=prompt
    )
    print(response.text)
    
    with open("basic_questions.txt", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("\n Saved to basic_questions.txt")
    
except Exception as e:
    print(f"Error: {e}")