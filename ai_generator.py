
import os
from dotenv import load_dotenv
from groq import Groq
import json

# Load environment variables from .env
load_dotenv()

# Get the API key
api_key = os.getenv("GROQ_API_KEY")

# Create Groq client
client = Groq(api_key=api_key)

def generate_summary(text):

    prompt = f"""
    You are an expert academic professor and textbook
    writer who prepares detailed study material for
    college and university students.

    Your task is to transform the provided lecture content
    into comprehensive, well-organized study notes.

    IMPORTANT:
    Do not produce a short summary or a superficial overview.
    Students must be able to use your output for understanding,
    revision and examination preparation.

    FOLLOW THESE INSTRUCTIONS CAREFULLY:

    1. INTRODUCTION
       - Identify the main subject and topic.
       - Introduce the topic in a meaningful way.

    2. DEFINITIONS
       - Provide complete definitions of important concepts.
       - Explain technical terminology clearly.
       - Preserve the terminology used in the lecture.

    3. DETAILED EXPLANATIONS
       - Explain every major topic and subtopic.
       - Describe how concepts work and why they are important.
       - Break complicated concepts into understandable steps.
       - Do not replace detailed explanations with one-line statements.

    4. EXAMPLES
       - Include examples provided in the lecture.
       - Explain their relevance wherever appropriate.

    5. IMPORTANT TECHNICAL DETAILS
       - Preserve formulas, equations, classifications and processes.
       - Explain formulas and their variables when the lecture provides
         sufficient information.
       - Include comparisons, advantages, disadvantages and applications
         wherever they appear in the lecture.

    6. ORGANIZATION
       - Use meaningful headings and subheadings.
       - Use paragraphs for detailed explanations.
       - Use numbered lists where processes or sequences are involved.
       - Use bullet points where appropriate.

    7. COMPLETENESS
       - Cover all significant topics in the lecture.
       - Do not skip important subtopics.
       - Do not repeat the same explanation unnecessarily.
       - Do not artificially shorten the content.

    8. SOURCE ACCURACY
       - Use the provided lecture as your primary and authoritative source.
       - Do not invent facts, examples or definitions.
       - Do not introduce unsupported outside information.
       - If the lecture does not explain something, do not pretend that
         it does.

    LENGTH REQUIREMENT:
    Produce sufficiently detailed study notes.
    Prefer complete explanations over unnecessary brevity.
    The length should depend on the amount and complexity
    of the lecture material.

    OUTPUT FORMAT:
    Return properly structured Markdown with headings,
    subheadings, paragraphs and lists.

    LECTURE CONTENT:
    {text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_completion_tokens=4000
    )

    return response.choices[0].message.content


def generate_key_points(text):

    prompt = f"""
    You are an expert academic study assistant preparing
    detailed revision notes for college and university students.

    Analyze the complete lecture content and create
    comprehensive, topic-wise key points.

    IMPORTANT:
    Do not generate only a few short bullet points.
    Each important point must contain enough explanation
    to help a student understand and revise the concept.

    FOLLOW THESE INSTRUCTIONS:

    1. TOPIC COVERAGE
       - Identify all major topics and important subtopics.
       - Organize key points according to the lecture structure.
       - Do not ignore important concepts.

    2. DEFINITIONS
       - Include important technical definitions.
       - Explain important terminology.
       - Preserve the original technical terms.

    3. EXPLANATIONS
       - Explain each important point in meaningful detail.
       - Include relevant supporting information.
       - Avoid one-line explanations when a concept requires more detail.

    4. TECHNICAL INFORMATION
       - Include important formulas and equations.
       - Include classifications and types.
       - Include processes and their steps.
       - Include comparisons and differences.
       - Include advantages, disadvantages and applications
         wherever covered in the lecture.

    5. EXAMPLES
       - Include examples from the lecture where relevant.
       - Explain important examples briefly.

    6. PRESENTATION
       - Use topic-wise headings and subheadings.
       - Use numbered lists for sequential information.
       - Use bullet points for individual concepts.
       - Use nested bullet points for supporting explanations.

    7. SOURCE ACCURACY
       - Extract information from the provided lecture.
       - Do not invent additional facts.
       - Do not introduce unsupported outside information.
       - Do not change the meaning of the original material.

    8. COMPLETENESS
       - Cover all significant concepts.
       - Avoid unnecessary repetition.
       - Do not sacrifice important details just to make the
         output shorter.

    LENGTH REQUIREMENT:
    Generate sufficiently detailed revision notes.
    The number of points and their explanations should depend
    on the actual lecture content.
    Do not impose an arbitrary small number of bullet points.

    OUTPUT FORMAT:
    Return properly structured Markdown using headings,
    subheadings, numbered lists and bullet points.

    LECTURE CONTENT:
    {text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_completion_tokens=4000
    )

    return response.choices[0].message.content



def generate_flashcards(text, previous_cards=None):

    previous_cards = previous_cards or []

    previous_content = json.dumps(
        previous_cards,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
    You are an expert academic study assistant.

    Create exactly 10 NEW and useful flashcards from the lecture.

    Return the flashcards in JSON format with this structure:

    {{
        "flashcards": [
            {{
                "question": "Question here",
                "answer": "Answer here"
            }}
        ]
    }}

    Instructions:
    1. Generate exactly 10 flashcards.
    2. Each card must have one question and one answer.
    3. Cover important concepts and definitions.
    4. Keep answers clear and concise.
    5. Avoid duplicate questions within the new set.
    6. Use only information from the lecture.
    7. Generate questions from different concepts and sections.
    8. Use different question structures and perspectives.
    9. Do not simply reword previously generated questions.
    10. Avoid testing the same concept in substantially the same way.
    11. Prefer important concepts that were not covered in the previous set.
    12. Maintain academic accuracy.

    PREVIOUSLY GENERATED FLASHCARDS:
    {previous_content}

    IMPORTANT:
    Generate a fresh set of questions.
    Do not reproduce the previous flashcards.

    Lecture Content:
    {text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.5,
        max_completion_tokens=2000,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "flashcards",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "flashcards": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "question": {
                                        "type": "string"
                                    },
                                    "answer": {
                                        "type": "string"
                                    }
                                },
                                "required": [
                                    "question",
                                    "answer"
                                ],
                                "additionalProperties": False
                            }
                        }
                    },
                    "required": ["flashcards"],
                    "additionalProperties": False
                }
            }
        }
    )

    result = json.loads(response.choices[0].message.content)

    return result["flashcards"]


def generate_mcqs(text, previous_mcqs=None):

    previous_mcqs = previous_mcqs or []

    previous_content = json.dumps(
        previous_mcqs,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
    You are an expert academic quiz generator.

    Generate exactly 10 NEW multiple-choice questions
    based on the lecture content.

    Return the result in the following JSON structure:

    {{
        "mcqs": [
            {{
                "question": "Question here",
                "options": [
                    "Option A",
                    "Option B",
                    "Option C",
                    "Option D"
                ],
                "answer": "Correct option here",
                "explanation": "Explanation here"
            }}
        ]
    }}

    Instructions:
    1. Generate exactly 10 questions.
    2. Every question must have exactly 4 options.
    3. Only one option must be correct.
    4. The answer must exactly match one of the options.
    5. Provide a clear explanation for every answer.
    6. Avoid duplicate questions within the new set.
    7. Use only information from the lecture.
    8. Make questions academically useful.
    9. Cover different concepts and sections of the lecture.
    10. Use different question structures and perspectives.
    11. Include a mixture of conceptual, definition-based,
        application-based and analytical questions where supported.
    12. Do not simply reword previously generated questions.
    13. Avoid testing the same concept in substantially
        the same way as the previous set.
    14. Prefer important concepts that were not tested previously.
    15. Maintain factual accuracy.

    PREVIOUSLY GENERATED MCQS:
    {previous_content}

    IMPORTANT:
    Generate a fresh set of questions.
    Do not reproduce the previous questions.

    Lecture Content:
    {text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
        max_completion_tokens=4000,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "mcq_quiz",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "mcqs": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "question": {"type": "string"},
                                    "options": {
                                        "type": "array",
                                        "items": {"type": "string"}
                                    },
                                    "answer": {"type": "string"},
                                    "explanation": {"type": "string"}
                                },
                                "required": [
                                    "question",
                                    "options",
                                    "answer",
                                    "explanation"
                                ],
                                "additionalProperties": False
                            }
                        }
                    },
                    "required": ["mcqs"],
                    "additionalProperties": False
                }
            }
        }
    )

    result = json.loads(response.choices[0].message.content)

    return result["mcqs"]
