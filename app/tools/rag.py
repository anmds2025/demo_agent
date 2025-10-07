import os
import re
from typing import List, Dict, Any

from rank_bm25 import BM25Okapi  # type: ignore


def _load_corpus(corpus_dir: str) -> List[Dict[str, Any]]:
	docs: List[Dict[str, Any]] = []
	if not os.path.isdir(corpus_dir):
		return docs
	for name in os.listdir(corpus_dir):
		p = os.path.join(corpus_dir, name)
		if os.path.isfile(p) and name.lower().endswith((".txt", ".md")):
			with open(p, "r", encoding="utf-8") as f:
				text = f.read().strip()
				if text:
					docs.append({"id": name, "text": text})
	return docs


def _simple_tokenize(text: str) -> List[str]:
	# very simple tokenizer: lowercase and split by non-letters/digits
	return [t for t in re.split(r"[^\w]+", text.lower()) if t]


class RAGTool:
	def __init__(self) -> None:
		self.corpus_dir = os.getenv("RAG_CORPUS_DIR", "./data/corpus")
		self._docs: List[Dict[str, Any]] = _load_corpus(self.corpus_dir)
		self._tokenized: List[List[str]] = [_simple_tokenize(d["text"]) for d in self._docs]
		self._bm25 = BM25Okapi(self._tokenized) if self._tokenized else None

	def rebuild_index(self) -> None:
		self._docs = _load_corpus(self.corpus_dir)
		self._tokenized = [_simple_tokenize(d["text"]) for d in self._docs]
		self._bm25 = BM25Okapi(self._tokenized) if self._tokenized else None

	def search(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
		if not query.strip() or not self._bm25:
			return []
		q_tokens = _simple_tokenize(query)
		scores = self._bm25.get_scores(q_tokens)
		# get top k indices by score
		idxs = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
		results: List[Dict[str, Any]] = []
		for i in idxs:
			meta = self._docs[i]
			results.append({
				"id": meta["id"],
				"score": float(scores[i]),
				"text": meta["text"][:1200]
			})
		return results
