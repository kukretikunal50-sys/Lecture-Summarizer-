
from ai_generator import generate_mcqs

sample_text = """
Software Engineering is a systematic approach to the
development, operation and maintenance of software.

The Software Development Life Cycle (SDLC) consists
of several phases including requirement analysis,
system design, implementation, testing and maintenance.

The waterfall model is a sequential software
development model in which each phase is completed
before the next phase begins.

Advantages of the waterfall model include simplicity,
easy project management and clearly defined phases.

Its disadvantages include difficulty handling changing
requirements and late detection of problems.
"""

mcqs = generate_mcqs(sample_text)

print("\n========== GENERATED MCQ QUIZ ==========\n")
for i, mcq in enumerate(mcqs, start=1):
    print(f"Question {i}: {mcq['question']}")

    for option in mcq["options"]:
        print(f"- {option}")

    print("Correct Answer:", mcq["answer"])
    print("Explanation:", mcq["explanation"])
    print("-" * 50)
