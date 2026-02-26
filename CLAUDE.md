Now write your CLAUDE.md. Open it in VS Code and type:

```markdown
# AI Research Agent

## Project Goal
An AI agent that takes a topic from the user and autonomously:
1. Breaks the topic into key research questions
2. Answers each question thoroughly
3. Synthesizes everything into a structured report
4. Saves the report to a markdown file

## Tech Stack
- Python 3
- Anthropic Python SDK
- Standard Python libraries only

## How it works
The agent runs in a loop:
- Step 1: Take user's topic
- Step 2: Generate 5 key research questions about the topic
- Step 3: Answer each question one by one
- Step 4: Synthesize all answers into a final report
- Step 5: Save report to reports/topic-name.md
- Step 6: Print summary to terminal

## Code Style
- Clean, readable Python
- Each step is its own function
- Print progress so user can see what the agent is doing
- Comments explaining the agent's reasoning at each step

## Commands
- Run agent: python agent.py

## What NOT to do
- No web scraping
- No external APIs other than Anthropic
- Keep it simple and clear