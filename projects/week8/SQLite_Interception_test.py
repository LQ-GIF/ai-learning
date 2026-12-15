import sqlite3
conn = sqlite3.connect(":memory:")          # 冒号开头 = 内存里的临时库，不落地
conn.execute("CREATE TABLE t (area INTEGER, name TEXT)")
conn.execute("INSERT INTO t VALUES ('abc', 12345)")   # 故意乱塞
print(conn.execute("SELECT area, typeof(area), name, typeof(name) FROM t").fetchall())
