"""A command-line chat assistant that works on Ollama or OpenAI.

    python chat.py
    python chat.py --provider openai --instructions "You are a patient maths tutor."

Type /help in the chat to see the commands.
"""

import argparse
import json
import os
import re
from pathlib import Path

import openai
from dotenv import load_dotenv
from openai import OpenAI

CHATS_FOLDER = Path(__file__).parent / "chats"  # git-ignored, because chats can be private
HELP = """/help         show this list
/history      show the conversation so far
/tokens       show the tokens used
/reset        forget everything and start again
/save NAME    save the conversation
/load NAME    load a saved conversation
/quit         leave"""


def connect(provider):
    """Return (client, model name), as in M02. M10 turns this into a shared module."""
    if provider == "ollama":
        url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        return OpenAI(base_url=url, api_key="ollama", timeout=120), os.getenv("OLLAMA_MODEL", "llama3.2")
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY is not set. Add it to your .env file.")
    return OpenAI(api_key=key, timeout=60), os.getenv("OPENAI_MODEL", "gpt-6-luna")


class Conversation:
    """Keeps the history and sends all of it with every message."""

    def __init__(self, client, model, instructions):
        self.client = client
        self.model = model
        self.instructions = instructions
        self.reset()

    def reset(self):
        self.history = []
        self.input_tokens = 0
        self.output_tokens = 0

    def send(self, text):
        """Send a message and return the reply. If the call fails, the history is unchanged."""
        new_history = self.history + [{"role": "user", "content": text}]
        response = self.client.responses.create(
            model=self.model,
            instructions=self.instructions,  # sent every time, because calls have no memory
            input=new_history,
            store=False,  # we keep the history, so OpenAI doesn't need to
        )
        # Keep every output item, not just the text. Reasoning models need them all back.
        self.history = new_history + [item.to_dict() for item in response.output]
        self.input_tokens += response.usage.input_tokens
        self.output_tokens += response.usage.output_tokens
        return response.output_text

    def transcript(self):
        """Return the visible messages as (speaker, text) pairs."""
        lines = []
        for item in self.history:
            if item.get("role") == "user":
                lines.append(("You", item["content"]))
            elif item.get("type") == "message":
                lines.append(("Assistant", "".join(part.get("text", "") for part in item["content"])))
        return lines

    def save(self, path):
        path.parent.mkdir(exist_ok=True)
        data = {"instructions": self.instructions, "history": self.history}
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def load(self, path):
        data = json.loads(path.read_text(encoding="utf-8"))
        self.reset()
        self.instructions = data["instructions"]
        self.history = data["history"]


def run_command(chat, line):
    """Handle a line that starts with '/'. Return False to leave the chat."""
    command, _, argument = line.partition(" ")
    argument = argument.strip()

    if command == "/quit":
        return False
    if command == "/help":
        print(HELP)
    elif command == "/history":
        for speaker, text in chat.transcript():
            print(f"{speaker}: {text}")
    elif command == "/tokens":
        print(f"{chat.input_tokens} in, {chat.output_tokens} out since the chat was started or loaded")
    elif command == "/reset":
        chat.reset()
        print("Started again.")
    elif command in ("/save", "/load"):
        if not re.fullmatch(r"[\w-]+", argument):
            print(f"Use letters, numbers, - or _ for the name, for example: {command} my-chat")
            return True
        path = CHATS_FOLDER / f"{argument}.json"
        if command == "/save":
            chat.save(path)
            print(f"Saved to {path}")
        elif path.exists():
            chat.load(path)
            print(f"Loaded {len(chat.transcript())} messages.")
        else:
            print(f"There is no saved chat called {argument!r}.")
    else:
        print("Unknown command. Type /help for the list.")
    return True


def main():
    parser = argparse.ArgumentParser(description="Chat with a model on Ollama or OpenAI.")
    parser.add_argument("--provider", choices=["ollama", "openai"], default="ollama")
    parser.add_argument("--instructions", default="You are a friendly, concise assistant.")
    args = parser.parse_args()

    load_dotenv()
    client, model = connect(args.provider)
    chat = Conversation(client, model, args.instructions)
    print(f"Chatting with {model}. Type /help for commands.")

    while True:
        try:
            line = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):  # Ctrl+D or Ctrl+C
            print()
            break
        if not line:
            continue
        if line.startswith("/"):
            if not run_command(chat, line):
                break
            continue
        try:
            print("\nAssistant:", chat.send(line))
        except openai.APIError as error:
            print(f"That didn't work ({type(error).__name__}): {error}")


if __name__ == "__main__":
    main()
