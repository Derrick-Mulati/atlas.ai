# small_ai

A local-first personal assistant that starts with no saved memories. It can use
user-approved facts in later conversations and lets you review or remove them.

## Requirements

- Python 3.9+
- An API key for an OpenAI-compatible chat-completions provider

## Run

Set `OPENAI_API_KEY`, then from the repository root run:

```sh
export OPENAI_API_KEY="your-api-key"
python3 -m small_ai
```

By default, requests go to `https://api.openai.com/v1` using the `gpt-4o-mini`
model. Set `OPENAI_BASE_URL` and `SMALL_AI_MODEL` to use another compatible
provider or model. The provider receives chat messages and approved memories.

## Memory and privacy

The memory file is created on first save at `~/.small_ai/memory.json`; it is not
created during startup. Memory suggestions are generated from each conversation
turn, but nothing is saved unless you explicitly confirm it. Review suggestions
before approving them: they may be mistaken. Use `/memory` to inspect saved
facts, `/forget <number>` to remove one, or `/forget all` to clear them. Memory
is stored locally with owner-only file permissions. Conversation history stays
in process memory and is not written to disk by this application.

The assistant sends prompts and conversation context to your configured model
provider. Do not share information you do not want that provider to receive.
No AI system can guarantee mistake-free answers; verify important information.

## Commands

- `/help` — show available commands
- `/memory` — list saved memories
- `/remember <fact>` — save a fact directly
- `/forget <number>` — delete one memory
- `/forget all` — delete all memories
- `/quit` — exit

Run the test suite with:

```sh
python3 -m unittest discover -s tests
```
