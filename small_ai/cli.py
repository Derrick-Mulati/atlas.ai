import sys
from typing import List, Optional

from .agent import PersonalAgent
from .memory import MemoryError, MemoryStore
from .provider import ChatProvider, ProviderError


HELP = """Commands:
  /help                 Show this help
  /memory               List saved memories
  /remember <fact>      Save a fact you explicitly provide
  /forget <number>      Delete one saved memory
  /forget all           Delete all saved memories
  /quit                 Exit"""


def _show_memories(memory: MemoryStore) -> None:
    items = memory.memories
    if not items:
        print("No saved memories.")
        return
    for index, item in enumerate(items, start=1):
        print("{}. {}".format(index, item["text"]))


def _review_suggestions(agent: PersonalAgent, user_text: str, answer: str) -> None:
    try:
        suggestions = agent.suggest_memories(user_text, answer)
    except ProviderError as error:
        print("Memory suggestions unavailable: {}".format(error), file=sys.stderr)
        return
    for suggestion in suggestions:
        answer = input("Remember this? {!r} [y/N] ".format(suggestion)).strip().casefold()
        if answer == "y":
            try:
                saved = agent.memory.add(suggestion)
            except (MemoryError, ValueError) as error:
                print("Could not save memory: {}".format(error), file=sys.stderr)
            else:
                print("Memory saved." if saved else "That memory is already saved.")


def main(argv: Optional[List[str]] = None) -> int:
    del argv
    try:
        memory = MemoryStore()
    except MemoryError as error:
        print(error, file=sys.stderr)
        return 1
    provider = ChatProvider()
    agent = PersonalAgent(provider, memory)
    print("Small AI — your memory starts empty. Type /help for commands.")
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not text:
            continue
        command, _, argument = text.partition(" ")
        if command in ("/quit", "/exit"):
            return 0
        if command == "/help":
            print(HELP)
            continue
        if command == "/memory":
            _show_memories(memory)
            continue
        if command == "/remember":
            fact = argument.strip()
            if not fact:
                print("Usage: /remember <fact>")
                continue
            try:
                saved = memory.add(fact)
            except (MemoryError, ValueError) as error:
                print("Could not save memory: {}".format(error), file=sys.stderr)
            else:
                print("Memory saved." if saved else "That memory is already saved.")
            continue
        if command == "/forget":
            target = argument.strip()
            try:
                if target.casefold() == "all":
                    memory.clear()
                    print("All memories deleted.")
                else:
                    removed = memory.remove(int(target) - 1)
                    print("Forgot: {}".format(removed))
            except (ValueError, IndexError, MemoryError) as error:
                print("Could not forget memory: {}".format(error), file=sys.stderr)
            continue
        try:
            answer = agent.reply(text)
        except ProviderError as error:
            print("Assistant unavailable: {}".format(error), file=sys.stderr)
            continue
        print("Assistant: {}".format(answer))
        _review_suggestions(agent, text, answer)


if __name__ == "__main__":
    sys.exit(main())
