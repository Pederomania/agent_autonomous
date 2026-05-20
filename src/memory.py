"""Memory: Event-sourced persistent storage for agent sessions."""

import os
import json
from pathlib import Path
from datetime import datetime
<<<<<<< HEAD


class Memory:
    """Event-sourced memory store - stores events as JSONL for each session."""
    
    def __init__(self, path=None):
        self.base_path = Path(path or os.environ.get("AGENT_MEMORY_PATH", ".agent_memory"))
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _session_file(self, session_id):
        return self.base_path / f"{session_id}.jsonl"
    
    def add_event(self, session_id, event, meta=None):
=======
from typing import Any


class Memory:
    """
    Event-sourced memory store.
    
    Stores events as JSONL (JSON Lines) for each session.
    Similar to OpenHands ConversationState.
    """
    
    def __init__(self, path: str = None):
        self.base_path = Path(path or os.environ.get("AGENT_MEMORY_PATH", ".agent_memory"))
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _session_file(self, session_id: str) -> Path:
        """Get session file path."""
        return self.base_path / f"{session_id}.jsonl"
    
    def add_event(self, session_id: str, event: str, meta: dict = None) -> None:
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        """Add event to session."""
        record = {
            "timestamp": datetime.now().isoformat(),
            "event": event,
            "meta": meta or {}
        }
<<<<<<< HEAD
        with open(self._session_file(session_id), "a") as f:
            f.write(json.dumps(record) + "\n")
    
    def get_events(self, session_id, limit=None):
=======
        
        with open(self._session_file(session_id), "a") as f:
            f.write(json.dumps(record) + "\n")
    
    def get_events(self, session_id: str, limit: int = None) -> list[dict]:
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        """Get events for session."""
        file_path = self._session_file(session_id)
        if not file_path.exists():
            return []
        
        events = []
        with open(file_path, "r") as f:
            for line in f:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        
        return events[-limit:] if limit else events
    
<<<<<<< HEAD
    def get_last_event(self, session_id):
        events = self.get_events(session_id, limit=1)
        return events[-1] if events else None
    
    def clear(self, session_id):
=======
    def get_last_event(self, session_id: str) -> dict | None:
        """Get last event."""
        events = self.get_events(session_id, limit=1)
        return events[-1] if events else None
    
    def clear(self, session_id: str) -> None:
        """Clear session events."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        file_path = self._session_file(session_id)
        if file_path.exists():
            file_path.unlink()
    
<<<<<<< HEAD
    def list_sessions(self):
        return [f.stem for f in self.base_path.glob("*.jsonl")]
    
    def get_context(self, session_id, max_events=5):
        events = self.get_events(session_id, max_events)
        if not events:
            return ""
=======
    def list_sessions(self) -> list[str]:
        """List all sessions."""
        return [f.stem for f in self.base_path.glob("*.jsonl")]
    
    def get_context(self, session_id: str, max_events: int = 5) -> str:
        """Get events as context string."""
        events = self.get_events(session_id, max_events)
        if not events:
            return ""
        
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        lines = []
        for e in events:
            event = e.get("event", "")
            ts = e.get("timestamp", "")[11:19]
            lines.append(f"[{ts}] {event}")
<<<<<<< HEAD
        return "\n".join(lines)
    
    def get_history(self, session_id):
=======
        
        return "\n".join(lines)
    
    def get_history(self, session_id: str) -> str:
        """Get full history as string."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        events = self.get_events(session_id)
        return "\n".join([e.get("event", "") for e in events])


# Global memory instance
<<<<<<< HEAD
_memory = None

def get_memory():
=======
_memory: Memory | None = None


def get_memory() -> Memory:
    """Get global memory instance."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    global _memory
    if _memory is None:
        _memory = Memory()
    return _memory