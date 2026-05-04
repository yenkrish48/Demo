# Bug Report Agent - LangChain Single Agent Project

A beginner-friendly project that teaches you how to build a **single agent** using **LangChain + OpenAI**. The agent takes a bug report or error description and generates a ranked list of probable root causes,
also provide actionable debugging checklist.

## What You'll Learn

- How LangChain works (LLMs, prompts, tools, agents)
- How to create tools using the `@tool` decorator
- How an agent decides which tools to call and in what order
- How `PromptTemplate` shapes LLM output
- How the agent's tool-calling loop works (think -> act -> observe -> repeat)

## How It Works

```
User's bug report / error description
       |
       v
  [Agent thinks: "I need to analyze this bug report"]
       |
       v
  [Tool: identify_root_causes] --> generate a ranked list of probable root causes
       |
       v
  [Agent thinks: "Now generate an actionable debugging checklist"]
       |
       v
  [Too2: suggest_debugging_steps] --> generate an actionable debugging checklist
       |
       v
  Final Root causes and Debugging checklist returned to user
```

## Prerequisites

- Python 3.10 or higher
- An OpenAI API key ([get one here](https://platform.openai.com/api-keys))

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/NisargKadam/Bug_Report_Analyzer.git
cd Bug_Report_Analyzer
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Copy the example env file and add your real key:

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder with your actual OpenAI API key:

```
OPENAI_API_KEY=sk-your-actual-key-here
```

## Run

```bash
python bug_report_agent.py
```

You'll see an interactive prompt:

```
============================================================
  EMAIL Bug_Report_Agent AGENT
  Powered by LangChain + OpenAI
============================================================

Describe the bug or error, and the agent will analyze it and provide root causes debugging steps.

Type 'quit' to exit.

Your email idea:
```

Type your Bug Report / Error Description (e.g., `thank my team for finishing the project on time`) and the agent will generate root causes debugging steps. You'll also see detailed logs showing the agent's reasoning and tool calls.

## Example

**Input:**
```
"java.lang.ClassNotFoundException: com.mysql.jdbc.Driver"
```

**Output:**
```
 YOUR ANALYSIS:
============================================================
The probable root causes for the error "java.lang.ClassNotFoundException: com.mysql.jdbc.Driver" are:

1. Missing MySQL JDBC Driver JAR in Classpath  
2. Incorrect Driver Class Name Specified  
3. Corrupted or Incomplete MySQL Driver JAR  
4. ClassLoader Isolation Issues in Application Server  
5. Incorrect Packaging of Application WAR/JAR  

To debug this issue, you can follow these steps:

1. Verify MySQL JDBC Driver Presence  
   - Check if the MySQL JDBC JAR file is included in the application's classpath.  
   - Inspect build files (e.g., pom.xml, build.gradle) and server startup logs.  
   - Test loading the driver class manually.  
   - Add the correct MySQL JDBC JAR to the classpath if missing.

2. Confirm Correct Driver Class Name  
   - Verify that the driver class name is correct for your MySQL Connector/J version (likely "com.mysql.cj.jdbc.Driver" for newer versions).  
   - Check configuration files and database connection code.  
   - Correct the driver class name if needed.

3. Check Integrity of MySQL Driver JAR  
   - Validate that the driver JAR is not corrupted by listing its contents or comparing checksums.  
   - Replace with a fresh copy from the official source if corrupted.

4. Investigate ClassLoader Issues in Application Server  
   - Look for class loading conflicts or isolation problems in your server environment.  
   - Check for duplicate driver JARs and review classloader policies.  
   - Adjust server configuration or relocate the driver JAR as necessary.

5. Validate Application Packaging  
   - Ensure the driver JAR is properly packaged inside your application archive (WAR/JAR).  
   - Inspect the contents of your deployment artifact to confirm inclusion of the driver.  
   - Modify build scripts to include the driver if omitted.

Following these steps should help you identify and fix the root cause of the ClassNotFoundException for the MySQL driver.
============================================================
```

## Project Structure

```
.
├── bug_report_agent.py   # Main agent code (fully commented)
├── requirements.txt     # Python dependencies
├── .env.example         # API key template
├── .gitignore           # Keeps secrets and venv out of git
└── README.md            # This file
```

## Tech Stack

- [LangChain](https://python.langchain.com/) - Framework for building LLM applications
- [OpenAI GPT-4o-mini](https://platform.openai.com/) - The LLM powering the agent
- [python-dotenv](https://pypi.org/project/python-dotenv/) - Environment variable management