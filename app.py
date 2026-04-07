from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey_host_control'

# --- Функции работы с БД ---
def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# --- Главная страница (хаб новостей) ---
@app.route('/')
def index():
    conn = get_db()
    news = conn.execute('SELECT * FROM news ORDER BY id DESC').fetchall()
    signatures_count = conn.execute('SELECT COUNT(*) as count FROM signatures').fetchone()['count']
    blocked_count = conn.execute('SELECT COUNT(*) as count FROM blocked_resources').fetchone()['count']
    conn.close()
    return render_template('index.html', news=news, signatures_count=signatures_count, blocked_count=blocked_count)

# --- Подписать петицию (AJAX) ---
@app.route('/sign', methods=['POST'])
def sign():
    data = request.get_json()
    username = data.get('username')
    user_id = data.get('user_id')
    
    if not username or not user_id:
        return {'error': 'Не хватает данных'}, 400
    
    conn = get_db()
    existing = conn.execute('SELECT * FROM signatures WHERE user_id = ?', (user_id,)).fetchone()
    if existing:
        conn.close()
        return {'error': 'Вы уже подписались'}, 400
    
    conn.execute('INSERT INTO signatures (username, user_id, date) VALUES (?, ?, ?)',
                 (username, user_id, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    count = conn.execute('SELECT COUNT(*) as count FROM signatures').fetchone()['count']
    conn.close()
    return {'success': True, 'count': count}

# --- Получить статистику для главной ---
@app.route('/stats')
def stats():
    conn = get_db()
    signatures_count = conn.execute('SELECT COUNT(*) as count FROM signatures').fetchone()['count']
    blocked_count = conn.execute('SELECT COUNT(*) as count FROM blocked_resources').fetchone()['count']
    news_count = conn.execute('SELECT COUNT(*) as count FROM news').fetchone()['count']
    conn.close()
    return {
        'signatures': signatures_count,
        'blocked': blocked_count,
        'news': news_count
    }

# --- АДМИНКА: скрытый вход (по URL /admin_panel_control) ---
ADMIN_SECRET_PATH = '/admin_panel_control'

@app.route(ADMIN_SECRET_PATH, methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db()
        admin = conn.execute('SELECT * FROM admin WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()
        
        if admin:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_panel'))
        else:
            return render_template('admin_login.html', error='Неверные данные')
    
    return render_template('admin_login.html')

@app.route('/admin_panel')
def admin_panel():
    if not session.get('admin_logged_in'):
        return redirect(ADMIN_SECRET_PATH)
    
    conn = get_db()
    news = conn.execute('SELECT * FROM news ORDER BY id DESC').fetchall()
    signatures = conn.execute('SELECT * FROM signatures ORDER BY id DESC').fetchall()
    blocked = conn.execute('SELECT * FROM blocked_resources ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('admin.html', news=news, signatures=signatures, blocked=blocked)

@app.route('/admin/add_news', methods=['POST'])
def add_news():
    if not session.get('admin_logged_in'):
        return redirect(ADMIN_SECRET_PATH)
    
    title = request.form['title']
    content = request.form['content']
    conn = get_db()
    conn.execute('INSERT INTO news (title, content, date) VALUES (?, ?, ?)',
                 (title, content, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/admin/delete_news/<int:id>')
def delete_news(id):
    if not session.get('admin_logged_in'):
        return redirect(ADMIN_SECRET_PATH)
    conn = get_db()
    conn.execute('DELETE FROM news WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/admin/add_block', methods=['POST'])
def add_block():
    if not session.get('admin_logged_in'):
        return redirect(ADMIN_SECRET_PATH)
    
    name = request.form['name']
    conn = get_db()
    try:
        conn.execute('INSERT INTO blocked_resources (name, date) VALUES (?, ?)',
                     (name, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
    except:
        pass
    conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/admin/delete_block/<int:id>')
def delete_block(id):
    if not session.get('admin_logged_in'):
        return redirect(ADMIN_SECRET_PATH)
    conn = get_db()
    conn.execute('DELETE FROM blocked_resources WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/admin/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(ADMIN_SECRET_PATH)

if __name__ == '__main__':
    if not os.path.exists('database.db'):
        print("Сначала создайте базу данных: python init_db.py")
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)