from ai_generator import generate_summary

sample_text = """
Software Engineering is a systematic approach to the
development, operation and maintenance of software.

The Software Development Life Cycle (SDLC) consists
of several phases including requirement analysis,
system design, implementation, testing and maintenance.

The waterfall model is a sequential software
development model in which each phase is completed
before the next phase begins.
"""

summary = generate_summary(sample_text)

print("\n========== GENERATED SUMMARY ==========\n")
print(summary)