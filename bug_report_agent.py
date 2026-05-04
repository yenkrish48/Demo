"""
==========================================================================
 BUG_REPORT AGENT -- A Beginner's LangChain Single-Agent Project
===========================================================================

 WHAT THIS PROJECT TEACHES YOU:
   1. How LangChain works (chains, prompts, LLMs, tools, agents)
   2. How to build a SINGLE AGENT that uses tools
   3. How to connect LangChain to OpenAI
   4. How prompt templates shape LLM output
   5. How an agent "thinks" using a tool-calling loop

 HOW LANGCHAIN WORKS (the big picture):
   LangChain is a framework that makes it easy to build LLM-powered apps.

     [User Input] --> [Prompt Template] --> [LLM (GPT)] --> [Output]

   - Prompt Template : A reusable template with placeholders (like a form)
   - LLM            : The AI model that generates text (OpenAI GPT)
   - Output         : The generated response

 WHAT IS AN AGENT?
   An agent is an LLM that can USE TOOLS and DECIDE what to do next.
   Unlike a simple chain (input -> LLM -> output), an agent can:
     1. Think about what it needs to do
     2. Pick a tool to use
     3. Use the tool and see the result
     4. Decide if it needs more steps or if it's done

   This is the tool-calling loop:
     THINK -> ACT -> OBSERVE -> THINK -> ... -> FINAL ANSWER

 HOW THIS PROJECT FLOWS:
   1. User provides an Bug report / Error Description (e.g., can include stack traces, error messages, or symptom descriptions)
   2. Agent calls identify_root_causes tool   -> generate a ranked list of probable root causes
   3. Agent calls suggest_debugging_steps -> generate an actionable debugging checklist
   4. Agent returns the final root causes and debugging checklist to the user

 KEY LANGCHAIN COMPONENTS USED:
   - ChatOpenAI      : LLM wrapper that sends prompts to OpenAI's GPT API
   - PromptTemplate  : Template with {placeholders} filled before sending to LLM
   - @tool decorator : Turns a Python function into a tool the agent can call
   - create_agent    : Wires LLM + tools + system prompt into a runnable agent

 SETUP:
   1. pip install -r requirements.txt
   2. Copy .env.example to .env and add your OpenAI API key
   3. python bug_report_agent.py

 See langchain_tutorial.md for a full beginner's guide to LangChain.
 See architecture_diagram.drawio for a visual diagram of this project.
==========================================================================
===========================================================================
"""

import logging
import sys
import os

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = lambda *args, **kwargs: None
    logging.warning(
        "python-dotenv is not installed; .env file will not be loaded. "
        "Set OPENAI_API_KEY in the environment variables instead."
    )

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("BugReportAgent")

logger.info("Starting Bug Report Analyzer Agent...")

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key or api_key.startswith("sk-your"):
    logger.error("OPENAI_API_KEY not set! Copy .env.example to .env and add your key.")
    sys.exit(1)

logger.info("API key loaded successfully")
logger.info("All LangChain components imported")
logger.info("Initializing the LLM (OpenAI GPT)...")

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.7,
    verbose=True,
)

logger.info("LLM initialized: model=gpt-4.1-mini, temperature=0.7")
logger.info("Defining agent tools...")


@tool
def identify_root_causes(bug_report: str) -> str:
    """
    Analyzes a bug report and generates a ranked list of probable root causes.
    Use this tool FIRST when the user provides a bug report.
    Input should be the full bug report description.
    Returns a ranked list of root causes with explanations.
    """
    logger.info(f"[Tool: identify_root_causes] Received bug_report: '{bug_report}'")

    root_cause_prompt = PromptTemplate(
        input_variables=["bug_report"],
        template="""You are an expert software debugger.
Given the following bug report, identify the most probable root causes.

Bug Report: {bug_report}

Provide a ranked list (1-5) of root causes, each with:
- Brief explanation
- Why it's likely
- Potential code areas affected

Return ONLY the ranked list, nothing else.""",
    )

    formatted_prompt = root_cause_prompt.format(bug_report=bug_report)
    logger.info("[Tool: identify_root_causes] Sending prompt to LLM...")

    response = llm.invoke(formatted_prompt)

    logger.info("[Tool: identify_root_causes] Root causes identified successfully!")
    return response.content


@tool
def suggest_debugging_steps(root_causes: str) -> str:
    """
    Takes the root causes and generates an actionable debugging checklist.
    Use this tool AFTER identify_root_causes to provide debugging steps.
    Input should be the Bug_report or Error description.
    Returns a step-by-step debugging checklist.
    """
    logger.info("[Tool: suggest_debugging_steps] Generating debugging steps...")

    debugging_prompt = PromptTemplate(
        input_variables=["root_causes"],
        template="""You are an expert debugger.
Based on these root causes, create an actionable debugging checklist.

Root Causes:{root_causes}

Provide a numbered checklist of debugging steps, including:
- Tools to use (debugger, logs, etc.)
- Code to inspect
- Tests to run
- Potential fixes to try

Make it practical and step-by-step.

Return ONLY the checklist, nothing else.""",
    )

    formatted_prompt = debugging_prompt.format(root_causes=root_causes)
    logger.info("[Tool: suggest_debugging_steps] Sending to LLM for debugging steps...")

    response = llm.invoke(formatted_prompt)

    logger.info("[Tool: suggest_debugging_steps] Debugging steps generated successfully!")
    return response.content


tools = [identify_root_causes, suggest_debugging_steps]
logger.info(f"Tools registered: {[t.name for t in tools]}")
logger.info("Creating the agent...")

SYSTEM_PROMPT = """You are a Bug Report Assistant. Your job is to help users
debug software issues by analyzing bug reports.

When the user provides a bug report, follow these steps:
1. First, use the identify_root_causes tool to generate a ranked list of probable root causes.
2. Then, use the suggest_debugging_steps tool to create an actionable debugging checklist.
3. Return the final root causes and debugging steps to the user.

Always use both tools in order: identify first, then suggest."""

agent_graph = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    debug=True,
)

logger.info("Agent created and ready to run!")


def run_bug_report_agent(bug_report: str) -> str:
    """
    Main function to run the bug report analyzer agent.

    Args:
        bug_report: A description of the bug or error, including stack traces, messages, or symptoms.
                    Example: "App crashes on startup with NullPointerException in MainActivity.java"

    Returns:
        A list of identified root causes and debugging steps.
    """
    logger.info("=" * 60)
    logger.info(f"USER'S Bug Report: {bug_report}")
    logger.info("=" * 60)
    logger.info("Agent is now thinking... watch the tool-calling loop below!")
    logger.info("-" * 60)

    result = agent_graph.invoke(
        {"messages": [HumanMessage(content=bug_report)]}
    )

    final_email = result["messages"][-1].content

    logger.info("-" * 60)
    logger.info("Agent finished! Here's your Analysis:")
    logger.info("=" * 60)

    return final_email


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  BUG REPORT AGENT")
    print("  Powered by LangChain + OpenAI")
    print("=" * 60)
    print("\nDescribe the bug or error, and the agent will")
    print("analyze it and provide root causes + debugging steps.\n")
    print("Type 'quit' to exit.\n")

    while True:
        bug_report = input("Your bug report: ").strip()

        if not bug_report:
            print("Please enter a bug report.\n")
            continue

        if bug_report.lower() in ("quit", "exit", "q"):
            print("\nGoodbye! Happy debugging!")
            break

        try:
            analysis = run_bug_report_agent(bug_report)

            print("\n" + "=" * 60)
            print("YOUR ANALYSIS:")
            print("=" * 60)
            print(analysis)
            print("=" * 60 + "\n")

        except Exception as e:
            logger.error(f"Something went wrong: {e}")
            print(f"\nError: {e}")
            print("Please check your API key and try again.\n")
