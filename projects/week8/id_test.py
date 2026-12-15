import sqlite3

conn = sqlite3.connect("cases.db")
conn.execute("DELETE FROM cases")
conn.execute("DELETE FROM sqlite_sequence WHERE name = 'cases'")

for n in ["甲", "乙", "丙"]:
    conn.execute(
        "INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)",
        (n, "杭州", "商业", 100),
    )
conn.commit()
print("插入三条: ", conn.execute("SELECT id, name FROM cases").fetchall())

conn.execute("DELETE FROM cases WHERE id = 2")
conn.commit()
print("删除 id = 2: ", conn.execute("SELECT id, name FROM cases").fetchall())

conn.execute(
    "INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)",
    ("丁", "上海", "文化", 800),
)
conn.commit()
print("再插入一条：", conn.execute("SELECT id, name FROM cases").fetchall())
conn.close()