from app.tools.db import NotesDB

if __name__ == "__main__":
	db = NotesDB()
	count = db.seed_demo()
	print(f"Seeded {count} demo notes")
