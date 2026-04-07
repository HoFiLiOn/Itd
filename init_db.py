import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Таблица новостей
cursor.execute('''
CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    date TEXT NOT NULL
)
''')

# Таблица подписей (петиция)
cursor.execute('''
CREATE TABLE IF NOT EXISTS signatures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    user_id TEXT UNIQUE NOT NULL,
    date TEXT NOT NULL
)
''')

# Таблица блокировок
cursor.execute('''
CREATE TABLE IF NOT EXISTS blocked_resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    date TEXT NOT NULL
)
''')

# Таблица администратора (только один пользователь)
cursor.execute('''
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL
)
''')

# Добавляем админа по умолчанию (login: host, password: control)
cursor.execute("SELECT * FROM admin")
if not cursor.fetchone():
    cursor.execute("INSERT INTO admin (username, password) VALUES ('host', 'control')")

conn.commit()
conn.close()
print("База данных создана")