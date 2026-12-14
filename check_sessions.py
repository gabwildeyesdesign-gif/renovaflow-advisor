import sqlite3

conn = sqlite3.connect("advisor/memory/renovaflow_advisor.db")
cursor = conn.cursor()

# Primero vemos qué tablas hay, por si el nombre no es "agent_sessions"
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("Tablas:", cursor.fetchall())

cursor.execute("SELECT session_id FROM agent_sessions;")
for row in cursor.fetchall():
    print(row[0])

conn.close()