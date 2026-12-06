import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")

else:
    try:
        # Connect to Groq
        client = Groq(api_key=api_key)

        # Send a test prompt
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": "Explain artificial intelligence in two simple sentences."
                }
            ]
        )

        print("Groq API is working!")
        print("\nAI Response:")
        print(response.choices[0].message.content)

    except Exception as e:
        print("Something went wrong:")
        print(e)