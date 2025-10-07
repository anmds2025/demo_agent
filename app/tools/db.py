import os
import sqlite3
from typing import List, Dict, Any


class NotesDB:
	def __init__(self) -> None:
		self.path = os.getenv("SQLITE_PATH", "./data/app.db")
		os.makedirs(os.path.dirname(self.path), exist_ok=True)
		self._ensure()

	def _ensure(self) -> None:
		with sqlite3.connect(self.path) as con:
			con.execute(
				"""
				CREATE TABLE IF NOT EXISTS notes (
					id INTEGER PRIMARY KEY AUTOINCREMENT,
					content TEXT NOT NULL,
					created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
				);
				"""
			)

	def add_note(self, content: str) -> Dict[str, Any]:
		if not content.strip():
			return {"error": "empty content"}
		with sqlite3.connect(self.path) as con:
			cur = con.execute("INSERT INTO notes(content) VALUES (?)", (content,))
			note_id = cur.lastrowid
			row = con.execute("SELECT id, content, created_at FROM notes WHERE id = ?", (note_id,)).fetchone()
		return {"id": row[0], "content": row[1], "created_at": row[2]}

	def list_notes(self, limit: int = 10) -> List[Dict[str, Any]]:
		with sqlite3.connect(self.path) as con:
			rows = con.execute(
				"SELECT id, content, created_at FROM notes ORDER BY id DESC LIMIT ?",
				(limit,),
			).fetchall()
		return [{"id": r[0], "content": r[1], "created_at": r[2]} for r in rows]

	def search_notes(self, keyword: str) -> List[Dict[str, Any]]:
		kw = f"%{keyword}%"
		with sqlite3.connect(self.path) as con:
			rows = con.execute(
				"SELECT id, content, created_at FROM notes WHERE content LIKE ? ORDER BY id DESC",
				(kw,),
			).fetchall()
		return [{"id": r[0], "content": r[1], "created_at": r[2]} for r in rows]

	def seed_demo(self) -> int:
		count = 0
		for txt in [
			"Mua cà phê vào sáng mai",
			"Họp nhóm Single Agent lúc 2PM thứ 5",
			"Đọc tài liệu RAG và chuẩn bị demo",
		]:
			self.add_note(txt)
			count += 1
		return count
