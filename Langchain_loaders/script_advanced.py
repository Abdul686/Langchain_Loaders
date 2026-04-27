import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

prompt = """
Act as a Senior Technical Recruiter. Generate 15 Multiple Choice Questions (MCQs) for a Junior Python Developer role.

**Topics to Cover:**
- Linux: find, grep, chmod, directory structure.
- Python Basics: Strings, Lists, Tuples, Loops, Conditionals.

**Format:**
Question [Number]: [Text]
Options:
A. [Option]
B. [Option]
C. [Option]
D. [Option]

Correct Answer: [Letter]
"""

print("--- Requesting MCQs from Gemma-3-1b-it ---")

try:
    response = client.models.generate_content(
        model='gemma-3-1b-it', 
        contents=prompt
    )
    
    mcq_text = response.text
    
    print("\nGenerated Content:\n")
    print(mcq_text)
    
    filename = "interview_questions.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(mcq_text)
        
    print(f"\n Success! MCQs have been saved to: {filename}")

except Exception as e:
    print(f" An error occurred: {e}")