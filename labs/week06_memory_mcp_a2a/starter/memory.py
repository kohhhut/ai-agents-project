"""The memory store, and the handle. TODO 1 to 3.

Two things live here and they are easy to confuse.

**Memory** is what the agent remembers about a resident across runs: facts,
written once and searched later. It is a store.

**A handle** is a name for a piece of state that the agent carries in its own
messages. It is not memory, it is an address. `open_case` mints one, and
every later call passes it back as an ordinary argument.

The distinction is the whole week. Block 2 shows why: when the protocol stops
carrying state for you, the state does not vanish, it becomes an argument
with a name the model can see.
"""

from __future__ import annotations

import json
import secrets
import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Anchored to the repository root, so the server and the scripts find the
# same file whatever directory they were started from.
DEFAULT_PATH = Path(__file__).resolve().parents[3] / "artifacts" / "memory_store.json"

# Retention: a fact older than this is dropped when the store is loaded.
RETENTION_DAYS = 90

_WORD = re.compile(r"[a-z0-9]+")
_STOP = {"a", "an", "the", "is", "are", "was", "to", "of", "and", "or", "in",
         "on", "for", "with", "my", "i", "it", "what", "about", "do", "does"}


def _words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower()) if w not in _STOP}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Fact:
    subject: str
    kind: str
    text: str
    handle: str
    written_at: str


@dataclass
class MemoryStore:
    """A file-backed store. Deliberately not a database and not a vector store.

    Week 7 replaces `search` with real retrieval over embeddings. Keep the
    keyword version behind this one method and next week costs you ten lines
    instead of a refactor.
    """

    path: Path = DEFAULT_PATH
    facts: list[Fact] = field(default_factory=list)
    cases: dict[str, str] = field(default_factory=dict)
    # Next sequential fact number. Kept separately, not derived from
    # len(facts), so a forgotten handle is never re-issued to a new fact.
    next_fact: int = 1

    # ----------------------------------------------------------------
    # TODO 1. Writing, and the handle it returns.
    # ----------------------------------------------------------------

    def write(self, subject: str, kind: str, text: str) -> str:
        """TODO 1. Append one fact and return a handle for it.

        Three decisions here, and all three go in DECISIONS.md with a reason.

        What does a handle look like? A sequential `fact-0007` tells anyone
        who sees it how many facts exist and lets them guess `fact-0006`,
        which is a read of somebody else's data. Week 12 attacks exactly
        this.

        What happens when a new fact contradicts an older one? Keeping both
        means `recall` can return two contradictory facts and something has
        to cope. Overwriting means losing what changed and when. Pick one.

        How long does a record live? Nothing here expires, which is a choice
        and the wrong one for a real service holding residents' data. If you
        keep it, say so rather than leaving it unsaid.
        """
        # Handle: sequential fact-0001, fact-0002, ... (decision in DECISIONS.md;
        # guessable, see entry 1; the authorization check is homework).
        # Conflict: keep both. A contradicting fact is appended, never merged;
        # `search` breaks ties newest first and shows the date, so the newer
        # one wins on equal relevance and the history stays visible.
        handle = f"fact-{self.next_fact:04d}"
        self.next_fact += 1
        self.facts.append(Fact(subject=subject, kind=kind, text=text,
                               handle=handle, written_at=_now()))
        self.save()
        return handle

    # ----------------------------------------------------------------
    # TODO 2. Searching, and what k costs.
    # ----------------------------------------------------------------

    def search(self, subject: str, query: str, k: int = 3) -> list[str]:
        """TODO 2. Return at most k remembered facts about ONE subject.

        Scope to the subject BEFORE you score anything. That is not an
        optimization, it is the boundary that stops one resident's memory
        leaking into another's conversation, and it belongs here rather than
        in a sentence asking the model not to do it.

        Keyword overlap is fine. Week 7 replaces the body of this method
        with embeddings and the signature does not change, so keep the
        matching inside this one method.

        Then answer, at the checkpoint: what does k cost you in tokens per
        call, and what happens when the store holds four hundred facts?
        """
        # 1. The boundary: only this subject's facts are candidates at all.
        own = [f for f in self.facts if f.subject == subject]
        # 2. Score by keyword overlap with the fact text and its kind.
        wanted = _words(query)
        scored = []
        for fact in own:
            score = len(wanted & _words(f"{fact.kind} {fact.text}"))
            if score > 0 or not wanted:     # empty query: newest facts
                scored.append((score, fact.written_at, fact.handle, fact))
        # Highest overlap first; on a tie, newest first (conflict policy).
        scored.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
        return [f"{f.handle} ({f.written_at[:10]}) [{f.kind}] {f.text}"
                for *_, f in scored[:max(k, 0)]]

    # ----------------------------------------------------------------
    # TODO 3. Forgetting, which is not optional.
    # ----------------------------------------------------------------

    def forget(self, handle: str) -> bool:
        """TODO 3. Hard delete by handle. Return whether it existed.

        Not optional. A store that can only be written to is not a store you
        can operate, and "we keep everything forever" is an answer with a
        legal department attached to it.

        One line in DECISIONS.md about what this does NOT reach: anything
        already copied into a running conversation's messages. Deleting the
        fact does not un-say it.
        """
        before = len(self.facts)
        self.facts = [f for f in self.facts if f.handle != handle]
        existed = len(self.facts) < before
        if existed:
            self.save()
        return existed

    # ----------------------------------------------------------------
    # The handle, which is block 2's subject
    # ----------------------------------------------------------------

    def open_case(self, subject: str) -> str:
        """Mint an explicit handle for a piece of ongoing state."""
        handle = f"case-{secrets.token_hex(6)}"
        self.cases[handle] = subject
        self.save()
        return handle

    def subject_of(self, handle: str) -> str | None:
        return self.cases.get(handle)

    # ----------------------------------------------------------------
    # Persistence
    # ----------------------------------------------------------------

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({
            "facts": [vars(f) for f in self.facts],
            "cases": self.cases,
            "next_fact": self.next_fact,
        }, indent=2, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path: Path = DEFAULT_PATH) -> "MemoryStore":
        store = cls(path=path)
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            store.facts = [Fact(**f) for f in data.get("facts", [])]
            store.cases = data.get("cases", {})
            store.next_fact = data.get("next_fact", len(store.facts) + 1)
            store.expire()
        return store

    def expire(self, days: int = RETENTION_DAYS) -> int:
        """Retention: hard-delete facts older than `days`. Returns how many."""
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        before = len(self.facts)
        self.facts = [f for f in self.facts if f.written_at >= cutoff]
        dropped = before - len(self.facts)
        if dropped:
            self.save()
        return dropped
