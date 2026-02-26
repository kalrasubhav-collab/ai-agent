import os
import re
import anthropic

# Initialize the Anthropic client using ANTHROPIC_API_KEY from environment
client = anthropic.Anthropic()
MODEL = "claude-opus-4-6"


def generate_research_questions(topic: str) -> list[str]:
    """Step 2: Ask Claude to break the topic into 5 key research questions."""
    print("\n🔍 Generating research questions...")

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": (
                    f"You are a research assistant. Given the topic '{topic}', "
                    "generate exactly 5 key research questions that would comprehensively "
                    "cover the most important aspects of this topic. "
                    "Return ONLY the 5 questions as a numbered list (1. ... 2. ... etc.), "
                    "with no extra commentary."
                ),
            }
        ],
    )

    raw = response.content[0].text.strip()

    # Parse numbered lines into a clean list
    questions = []
    for line in raw.splitlines():
        line = line.strip()
        # Match lines that start with a number followed by . or )
        match = re.match(r"^\d+[\.\)]\s*(.+)", line)
        if match:
            questions.append(match.group(1).strip())

    if len(questions) != 5:
        raise ValueError(
            f"Expected 5 questions from the model, got {len(questions)}. "
            f"Raw response:\n{raw}"
        )

    print(f"   Generated {len(questions)} questions about '{topic}'")
    return questions


def answer_question(topic: str, question: str, index: int, total: int) -> str:
    """Step 3: Ask Claude to answer a single research question thoroughly."""
    print(f"\n📝 Answering question {index} of {total}...")
    print(f"   Q: {question}")

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": (
                    f"You are an expert researcher on the topic of '{topic}'. "
                    f"Please answer the following question thoroughly and accurately:\n\n"
                    f"{question}\n\n"
                    "Provide a detailed, well-structured answer with key facts, "
                    "explanations, and any relevant context. Aim for 2-4 paragraphs."
                ),
            }
        ],
    )

    answer = response.content[0].text.strip()
    print(f"   Answered ({len(answer)} characters)")
    return answer


def synthesize_report(topic: str, questions: list[str], answers: list[str]) -> str:
    """Step 4: Ask Claude to synthesize all Q&A pairs into a structured markdown report."""
    print("\n✍️  Synthesizing final report...")

    # Build a combined Q&A block to feed to the synthesizer
    qa_block = ""
    for i, (q, a) in enumerate(zip(questions, answers), start=1):
        qa_block += f"**Question {i}:** {q}\n\n**Answer:** {a}\n\n---\n\n"

    response = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": (
                    f"You are a professional research writer. Using the following research "
                    f"questions and answers about '{topic}', synthesize a comprehensive, "
                    f"well-structured markdown report.\n\n"
                    f"The report should:\n"
                    f"- Have a clear title (# heading)\n"
                    f"- Include an executive summary section\n"
                    f"- Cover each research question in its own section (## heading)\n"
                    f"- End with a conclusion that ties everything together\n"
                    f"- Be written in clear, engaging prose\n\n"
                    f"Research material:\n\n{qa_block}"
                ),
            }
        ],
    )

    report = response.content[0].text.strip()
    print(f"   Report synthesized ({len(report)} characters)")
    return report


def save_report(topic: str, report: str) -> str:
    """Step 5: Save the report to reports/<slug>.md and return the file path."""
    # Create a URL-friendly slug from the topic
    slug = re.sub(r"[^\w\s-]", "", topic.lower())
    slug = re.sub(r"[\s_]+", "-", slug).strip("-")

    reports_dir = os.path.join(os.path.dirname(__file__), "reports")
    os.makedirs(reports_dir, exist_ok=True)

    file_path = os.path.join(reports_dir, f"{slug}.md")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(report)

    return file_path


def main():
    print("=" * 60)
    print("       AI Research Agent — powered by Claude")
    print("=" * 60)

    # Step 1: Get the topic from the user
    topic = input("\nEnter a topic to research: ").strip()
    if not topic:
        print("No topic provided. Exiting.")
        return

    print(f"\nResearching: '{topic}'")
    print("-" * 60)

    # Step 2: Generate research questions
    questions = generate_research_questions(topic)

    print("\n   Questions:")
    for i, q in enumerate(questions, start=1):
        print(f"   {i}. {q}")

    # Step 3: Answer each question
    answers = []
    for i, question in enumerate(questions, start=1):
        answer = answer_question(topic, question, i, len(questions))
        answers.append(answer)

    # Step 4: Synthesize into a final report
    report = synthesize_report(topic, questions, answers)

    # Step 5: Save the report
    file_path = save_report(topic, report)

    # Step 6: Print summary
    print("\n" + "=" * 60)
    print(f"✅ Report saved to {file_path}")
    print("=" * 60)
    print("\nReport preview (first 500 chars):")
    print("-" * 60)
    print(report[:500] + ("..." if len(report) > 500 else ""))
    print("-" * 60)


if __name__ == "__main__":
    main()
