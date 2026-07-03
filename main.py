"""AI SQL Agent - command line interface.

Type a request in plain English; the agent converts it to SQL,
validates it, executes it, and shows a formatted result.
"""

from tabulate import tabulate

from agent import run_agent

BANNER = """
==================================================
   AI SQL AGENT
   Ask your database questions in plain English.
   Type 'exit' to quit.
==================================================
"""


def print_result(result: dict) -> None:
    if not result["success"]:
        print(f"\nError: {result['error']}")
        return

    if result.get("type") == "select":
        rows = result["rows"]

        if not rows:
            print("\nNo records found.")
            return

        headers = rows[0].keys()
        table = [row.values() for row in rows]
        print()
        print(tabulate(table, headers=headers, tablefmt="grid"))
        print(f"\n{len(rows)} row(s) returned.")
    else:
        print(f"\n{result['message']}")


def main() -> None:
    print(BANNER)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        result = run_agent(user_input)
        print_result(result)


if __name__ == "__main__":
    main()
