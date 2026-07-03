# AI SQL Agent — Natural Language Database Assistant

Ask your database questions in plain English. The agent converts your request into SQL using a local LLM (Ollama + Llama 3), validates it through a security layer, executes it, and returns a clean, formatted result — with sensitive data automatically masked.

```
You: show all users from mysore

+------+--------+--------------------+------------+--------+
|   id | name   | email              | password   | city   |
+======+========+====================+============+========+
|    1 | nithin | nithin@example.com | ******     | mysore |
+------+--------+--------------------+------------+--------+

1 row(s) returned.
```

## Features

- **Natural language to SQL** — powered by a locally-running LLM (no API keys, no cloud costs)
- **Security validation layer**
  - Only SELECT / INSERT / UPDATE / DELETE statements are allowed
  - Dangerous keywords (DROP, TRUNCATE, ALTER, ...) are blocked with word-boundary matching
  - Multiple chained statements are rejected (SQL injection style attacks)
  - DELETE/UPDATE without a WHERE clause requires explicit user confirmation
- **Sensitive data masking** — password/token/secret columns are masked as `******` in results
- **Conversation memory** — recent requests are fed back into the prompt so follow-ups have context
- **Audit logging** — every generated query and result is logged to `app.log`; set `SHOW_SQL=true` to also display generated SQL in the terminal
- **Works with MySQL or PostgreSQL** — switch with one line in `.env`

## Architecture

```
User input
    │
    ▼
[generate_sql]  ── LLM converts English → SQL, output cleaned & logged
    │
    ▼
[security_check] ── whitelist + dangerous-keyword + single-statement checks
    │
    ▼
[execute_query]  ── SQLAlchemy execution + sensitive-data masking
    │
    ▼
Formatted result table
```

Built as a LangGraph state machine (`agent.py`), with clear separation of concerns:

| File          | Responsibility                                  |
|---------------|--------------------------------------------------|
| `main.py`     | CLI interface and result formatting              |
| `agent.py`    | LangGraph pipeline and SQL extraction            |
| `prompts.py`  | Prompt template with schema and few-shot examples|
| `security.py` | Query validation and data masking                |
| `database.py` | SQLAlchemy database layer (MySQL/PostgreSQL)     |
| `memory.py`   | Conversation history                             |
| `config.py`   | Environment configuration and logging setup      |

## Tech Stack

Python · LangGraph · LangChain · Ollama (Llama 3) · SQLAlchemy · MySQL / PostgreSQL

## Setup

**1. Install [Ollama](https://ollama.com) and pull the model**

```bash
ollama pull llama3
```

**2. Clone and install dependencies**

```bash
git clone https://github.com/VaseNithin/ai-sql-agent.git
cd ai-sql-agent
pip install -r requirements.txt
```

**3. Create the database**

Run `schema.sql` in MySQL Workbench (or psql for PostgreSQL). It creates the demo `users` table with sample data.

**4. Configure the environment**

```bash
cp .env.example .env
# then edit .env with your database password
```

**5. Run**

```bash
python main.py
```

## Example prompts

```
show all users
how many users are from bangalore
add a user named priya email priya@gmail.com city hyderabad password 1234
update city of user with id 2 to mysore
delete user with id 3
```

## Security notes

This is a demo/learning project. The sample schema stores plain-text passwords only to demonstrate the **masking** feature — in a real application, passwords must be hashed (e.g. bcrypt), and the database user given to the agent should have minimal privileges.

## Author

**Nithin Vase**
[LinkedIn](https://www.linkedin.com/in/vase-nithin/) · [GitHub](https://github.com/VaseNithin)
