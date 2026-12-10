import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional


class MemoryError(Exception):
    """Raised when saved memory cannot be safely read or written."""


class MemoryStore:
    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = path or Path.home() / ".small_ai" / "memory.json"
        self._memories: List[Dict[str, str]] = []
        self.load()

    @property
    def memories(self) -> List[Dict[str, str]]:
        return [dict(memory) for memory in self._memories]

    def load(self) -> None:
        if not self.path.exists():
            self._memories = []
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise MemoryError("Could not read memory file: {}".format(error)) from error
        if not isinstance(data, list) or any(
            not isinstance(item, dict)
            or not isinstance(item.get("text"), str)
            or not isinstance(item.get("created_at"), str)
            for item in data
        ):
            raise MemoryError("Memory file has an invalid format; it was not changed.")
        self._memories = data

    def add(self, text: str) -> bool:
        normalized = text.strip()
        if not normalized:
            raise ValueError("Memory cannot be empty.")
        if any(memory["text"].casefold() == normalized.casefold() for memory in self._memories):
            return False
        self._memories.append(
            {
                "text": normalized,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        try:
            self._save()
        except MemoryError:
            self._memories.pop()
            raise
        return True

    def remove(self, index: int) -> str:
        if index < 0 or index >= len(self._memories):
            raise IndexError("Memory number is out of range.")
        removed = self._memories.pop(index)
        try:
            self._save()
        except MemoryError:
            self._memories.insert(index, removed)
            raise
        return removed["text"]

    def clear(self) -> None:
        previous = self._memories
        self._memories = []
        try:
            self._save()
        except MemoryError:
            self._memories = previous
            raise

    def _save(self) -> None:
        parent = self.path.parent
        parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=str(parent),
                prefix=".memory-",
                delete=False,
            ) as temporary:
                temporary_path = Path(temporary.name)
                os.chmod(str(temporary_path), 0o600)
                json.dump(self._memories, temporary, ensure_ascii=False, indent=2)
                temporary.write("\n")
                temporary.flush()
                os.fsync(temporary.fileno())
            os.replace(str(temporary_path), str(self.path))
        except OSError as error:
            if temporary_path is not None:
                try:
                    temporary_path.unlink()
                except OSError:
                    pass
            raise MemoryError("Could not save memory: {}".format(error)) from error
