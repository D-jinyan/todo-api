from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app)

DATABASE = 'todos.db'

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed BOOLEAN DEFAULT 0,
            due_date TEXT
        )
    ''')
    try:
        c.execute('ALTER TABLE todos ADD COLUMN due_date TEXT')
    except:
        pass
    conn.commit()
    conn.close()

init_db()

def get_db():
    return sqlite3.connect(DATABASE)

@app.route('/todos', methods=['GET'])
def get_todos():
    db = get_db()
    cursor = db.execute('SELECT id, title, completed, due_date FROM todos')
    todos = [{'id': row[0], 'title': row[1], 'completed': bool(row[2]), 'due_date': row[3]} for row in cursor.fetchall()]
    db.close()
    return jsonify(todos)

@app.route('/todos', methods=['POST'])
def add_todo():
    data = request.get_json()
    title = data.get('title')
    due_date = data.get('due_date', '')  # 可选，格式如 "2025-05-10"
    if not title:
        return jsonify({'error': '标题不能为空'}), 400
    db = get_db()
    cursor = db.execute('INSERT INTO todos (title, due_date) VALUES (?, ?)', (title, due_date))
    db.commit()
    new_id = cursor.lastrowid
    db.close()
    return jsonify({'id': new_id, 'title': title, 'completed': False, 'due_date': due_date}), 201

@app.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.get_json()
    completed = data.get('completed')
    db = get_db()
    db.execute('UPDATE todos SET completed = ? WHERE id = ?', (completed, todo_id))
    db.commit()
    db.close()
    return jsonify({'message': '更新成功'})

@app.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    db = get_db()
    db.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    db.commit()
    db.close()
    return jsonify({'message': '删除成功'})


@app.route('/')
def index():
    return send_from_directory('.', 'index.html')
if __name__ == '__main__':
    app.run(debug=True, port=5000)