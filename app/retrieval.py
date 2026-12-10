"""The index and the two retrievers. TODO 3.

Chroma is a black box here, exactly as the syllabus asks. You put vectors in
with metadata and you get ranked ids out. What is worth your attention is
what you put in and how you score what comes back.

Two retrievers, because block 2 compares them:

  dense     embeddings, cosine similarity. Good at meaning, indifferent to
            exact strings.
  keyword   term overlap. The reverse. Deliberately crude, so it is obvious
            what it is doing.
"""

from __future__ import annotations

import json
import re
import urllib.request

from .chunking import Chunk

from project.models import EMBED, OLLAMA_URL

EMBED_MODEL = EMBED.name


def embed(texts: list[str], batch: int = 32) -> list[list[float]]:
    """TODO 3a. Embed a list of texts, in batches.

    One call per chunk is the obvious version and it is roughly thirty times
    slower on this corpus. The endpoint takes a list, so give it one.

    POST to f"{OLLAMA_URL}/api/embed" with a JSON body of
    {"model": EMBED_MODEL, "input": [...]} and read the "embeddings" key.
    """
    out: list[list[float]] = []
    for start in range(0, len(texts), batch):
        body = json.dumps({"model": EMBED_MODEL,
                           "input": texts[start:start + batch]}).encode()
        request = urllib.request.Request(
            f"{OLLAMA_URL}/api/embed", data=body,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(request, timeout=120) as response:
            out.extend(json.loads(response.read())["embeddings"])
    return out


class DenseIndex:
    """TODO 3b. Build once per configuration, then query it."""

    def __init__(self, chunks: list[Chunk], name: str = "run_a"):
        """Build the index.

        chromadb.EphemeralClient(), then get_or_create_collection(name),
        then add() with ids, embeddings, and metadatas carrying doc_id and
        section.

        Give the collection a NAME that encodes the configuration. Two
        chunkings have to be able to coexist during the block 3 sweep, and
        rebuilding without deleting is the classic way to end up with two
        chunkings in one index and numbers nobody can explain.

        Keep a dict from chunk_id to Chunk, because search has to map the
        ids Chroma returns back to objects. Set self.dim so the brief's
        conditions line has something to record.
        """
        import chromadb
        self.by_id = {c.chunk_id: c for c in chunks}
        vectors = embed([c.text for c in chunks])
        self.dim = len(vectors[0])
        client = chromadb.EphemeralClient()
        name = f"chunks-{name}"   # Chroma needs 3+ chars
        # Name encodes the configuration; drop any old one of the same name
        # so two chunkings never share an index.
        try:
            client.delete_collection(name)
        except Exception:                                  # noqa: BLE001
            pass
        self.collection = client.get_or_create_collection(
            name, metadata={"hnsw:space": "cosine"})
        self.collection.add(
            ids=[c.chunk_id for c in chunks], embeddings=vectors,
            metadatas=[{"doc_id": c.doc_id, "section": c.section}
                       for c in chunks])

    def search_vector(self, vector: list[float],
                      k: int = 20) -> list[tuple[Chunk, float]]:
        """Like search, for an already embedded query; returns (chunk, cosine distance)."""
        k = min(k, len(self.by_id))
        found = self.collection.query(query_embeddings=[vector], n_results=k)
        return [(self.by_id[i], d)
                for i, d in zip(found["ids"][0], found["distances"][0])]

    def search(self, query: str, k: int = 20) -> list[Chunk]:
        """Embed the query, ask the collection, map ids back to Chunks."""
        vector = embed([query])[0]
        k = min(k, len(self.by_id))
        found = self.collection.query(query_embeddings=[vector], n_results=k)
        return [self.by_id[i] for i in found["ids"][0]]


def cosine_distance(a: list[float], b: list[float]) -> float:
    """1 - cosine similarity, the same measure the Chroma collection uses."""
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return 1.0 - dot / (na * nb) if na and nb else 1.0


def keyword_search(chunks: list[Chunk], query: str,
                   k: int = 20) -> list[Chunk]:
    """TODO 3c. Term overlap. No model, no cost.

    Score each chunk by how many query terms appear in it, return the top k.
    Crude on purpose: in block 2 you will see a document that repeats a term
    in the wrong section outrank the section that answers the question.

    Break ties deterministically, by chunk_id, or two runs of your own code
    will disagree and you will spend ten minutes blaming the embedder.
    """
    terms = _terms(query)
    scored = [(len(terms & _terms(c.text)), c.chunk_id, c) for c in chunks]
    # Highest overlap first; ties by chunk_id so every run agrees.
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [c for _, _, c in scored[:k]]


_STOP = {"a", "an", "the", "is", "are", "of", "to", "in", "on", "for", "and",
         "or", "i", "my", "do", "does", "what", "how", "it", "be", "has",
         "have", "must", "by", "when", "which", "who", "there", "at", "me"}


def _terms(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9-]+", text.lower())
            if w not in _STOP}
