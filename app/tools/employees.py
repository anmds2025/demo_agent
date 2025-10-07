import os
import sqlite3
from typing import List, Dict, Any, Optional


class EmployeesDB:
	def __init__(self) -> None:
		self.path = os.getenv("SQLITE_PATH", "./data/app.db")
		os.makedirs(os.path.dirname(self.path), exist_ok=True)
		self._ensure()

	def _ensure(self) -> None:
		with sqlite3.connect(self.path) as con:
			con.execute(
				"""
				CREATE TABLE IF NOT EXISTS employees (
					id INTEGER PRIMARY KEY AUTOINCREMENT,
					name TEXT NOT NULL,
					birth_year INTEGER
				);
				"""
			)
			con.execute("CREATE INDEX IF NOT EXISTS idx_employees_name ON employees(name)")

	def add(self, name: str, birth_year: Optional[int]) -> Dict[str, Any]:
		if not name.strip():
			return {"error": "name is empty"}
		with sqlite3.connect(self.path) as con:
			cur = con.execute("INSERT INTO employees(name, birth_year) VALUES(?, ?)", (name, birth_year))
			eid = cur.lastrowid
			row = con.execute("SELECT id, name, birth_year FROM employees WHERE id = ?", (eid,)).fetchone()
		return {"id": row[0], "name": row[1], "birth_year": row[2]}

	def list(self, limit: int = 50) -> List[Dict[str, Any]]:
		with sqlite3.connect(self.path) as con:
			rows = con.execute("SELECT id, name, birth_year FROM employees ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
		return [{"id": r[0], "name": r[1], "birth_year": r[2]} for r in rows]

	def search_by_name(self, keyword: str) -> List[Dict[str, Any]]:
		kw = f"%{keyword}%"
		with sqlite3.connect(self.path) as con:
			rows = con.execute(
				"SELECT id, name, birth_year FROM employees WHERE LOWER(name) LIKE LOWER(?) ORDER BY id DESC",
				(kw,),
			).fetchall()
		return [{"id": r[0], "name": r[1], "birth_year": r[2]} for r in rows]

	def delete_by_id(self, emp_id: int) -> Dict[str, Any]:
		with sqlite3.connect(self.path) as con:
			row = con.execute("SELECT id, name, birth_year FROM employees WHERE id = ?", (emp_id,)).fetchone()
			if not row:
				return {"deleted": 0}
			con.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
		return {"deleted": 1, "id": row[0], "name": row[1], "birth_year": row[2]}

	def delete_by_name(self, name: str) -> Dict[str, Any]:
		with sqlite3.connect(self.path) as con:
			row = con.execute(
				"SELECT id, name, birth_year FROM employees WHERE LOWER(name) LIKE LOWER(?) ORDER BY id DESC",
				(name,),
			).fetchone()
			if not row:
				return {"deleted": 0}
			con.execute("DELETE FROM employees WHERE id = ?", (row[0],))
		return {"deleted": 1, "id": row[0], "name": row[1], "birth_year": row[2]}

	def update_by_id(self, emp_id: int, new_name: Optional[str] = None, new_birth_year: Optional[int] = None) -> Dict[str, Any]:
		if new_name is None and new_birth_year is None:
			return {"error": "nothing to update"}
		with sqlite3.connect(self.path) as con:
			row = con.execute("SELECT id, name, birth_year FROM employees WHERE id = ?", (emp_id,)).fetchone()
			if not row:
				return {"updated": 0}
			name = new_name if new_name is not None else row[1]
			by = new_birth_year if new_birth_year is not None else row[2]
			con.execute("UPDATE employees SET name = ?, birth_year = ? WHERE id = ?", (name, by, emp_id))
		return {"updated": 1, "id": emp_id, "name": name, "birth_year": by}

	def update_by_name(self, name: str, new_name: Optional[str] = None, new_birth_year: Optional[int] = None) -> Dict[str, Any]:
		if new_name is None and new_birth_year is None:
			return {"error": "nothing to update"}
		with sqlite3.connect(self.path) as con:
			row = con.execute(
				"SELECT id, name, birth_year FROM employees WHERE LOWER(name) LIKE LOWER(?) ORDER BY id DESC",
				(name,),
			).fetchone()
			if not row:
				return {"updated": 0}
			emp_id = row[0]
			name_final = new_name if new_name is not None else row[1]
			by_final = new_birth_year if new_birth_year is not None else row[2]
			con.execute("UPDATE employees SET name = ?, birth_year = ? WHERE id = ?", (name_final, by_final, emp_id))
		return {"updated": 1, "id": emp_id, "name": name_final, "birth_year": by_final}

	def seed_demo(self) -> int:
		count = 0
		for (n, by) in [
			("Nguyễn Văn A", 1990),
			("Phạm Văn C", 1995),
			("Lê Quốc An", 2001),
		]:
			self.add(n, by)
			count += 1
		return count
