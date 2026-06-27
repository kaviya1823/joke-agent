"""
main.py
-------
Entry point for the Joke Agent.
Runs an interactive REPL that feeds user input to JokeAgent.respond().
"""

import sys

from agent import JokeAgent


def print_banner() -> None:
    """Print a friendly startup banner."""
    banner = r"""
    ╔══════════════════════════════════════════════════╗
    ║           🎭  J E S T E R  A I  🎭              ║
    ║      Your Personal Comedy Assistant              ║
    ╠══════════════════════════════════════════════════╣
    ║  Say 'tell me a joke' to get started            ║
    ║  Say 'bye' or 'exit' to quit                    ║
    ╚══════════════════════════════════════════════════╝
    """
    print(banner)


def main() -> None:
    """Run the interactive joke agent loop."""
    print_banner()
    agent = JokeAgent()

    print("Jester: Hey there! 👋 I'm Jester, your comedy AI companion.")
    print("        Ask me for a joke, tell me a category, or just say hi!")
    print()

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nJester: Goodbye! Keep laughing! 👋")
            sys.exit(0)

        if not user_input:
            continue

        response = agent.respond(user_input)
        print(f"\nJester: {response}\n")

        # Check for farewell intents to exit gracefully
        farewell_words = {"bye", "goodbye", "exit", "quit", "farewell", "see you", "see ya"}
        if any(w in user_input.lower() for w in farewell_words):
            sys.exit(0)


if __name__ == "__main__":
    main()
