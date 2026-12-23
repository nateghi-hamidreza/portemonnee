import sqlite3

connection = sqlite3.connect("portemonnee.db")

connection.execute("""
    CREATE TABLE expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        amount_cents INTEGER NOT NULL,
        category TEXT NOT NULL
    )
""")

connection.execute("""
    INSERT INTO expenses (title, amount_cents, category)
    VALUES
        ('Groceries', 4250, 'food'),
        ('Train ticket', 1280, 'transport'),
        ('Coffee', 375, 'food')
""")

connection.commit()
connection.close()

print("Database created")
