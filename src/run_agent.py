"""CLI for the published Foundry LearningCopilot agent.

Thin wrapper over src.foundry_agent.ask(). The agent performs policy
retrieval and tool invocation server-side; nothing is orchestrated locally.

Usage:
    python -m src.run_agent "Analyze Information Security training compliance..."
"""

import sys

from src.foundry_agent import ask

DEFAULT_MESSAGE = (
    "Analyze Information Security training compliance according to company policy."
)


def main() -> None:
    message = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MESSAGE
    try:
        print(ask(message))
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
