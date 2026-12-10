import json
import tempfile
import unittest
from pathlib import Path

from small_ai.agent import PersonalAgent
from small_ai.memory import MemoryStore


class FakeProvider:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def complete(self, messages):
        self.calls.append(messages)
        return self.responses.pop(0)


class PersonalAgentTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.memory = MemoryStore(Path(self.directory.name) / "memory.json")

    def tearDown(self):
        self.directory.cleanup()

    def test_reply_uses_saved_memories_and_keeps_turn_history_in_session(self):
        self.memory.add("I prefer concise answers.")
        provider = FakeProvider(["Understood.", "Shorter next time."])
        agent = PersonalAgent(provider, self.memory)

        self.assertEqual(agent.reply("Please be brief."), "Understood.")
        self.assertEqual(agent.reply("Can you shorten that?"), "Shorter next time.")
        self.assertIn("I prefer concise answers.", provider.calls[0][0]["content"])
        self.assertEqual([message["role"] for message in provider.calls[1]], [
            "system", "user", "assistant", "user"
        ])

    def test_memory_suggestions_are_not_saved_without_explicit_approval(self):
        provider = FakeProvider(
            [json.dumps({"memories": ["I prefer concise answers."]})]
        )
        agent = PersonalAgent(provider, self.memory)

        suggestions = agent.suggest_memories("Be concise.", "Sure.")

        self.assertEqual(suggestions, ["I prefer concise answers."])
        self.assertEqual(self.memory.memories, [])


if __name__ == "__main__":
    unittest.main()
