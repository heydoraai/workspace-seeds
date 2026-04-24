import sqlite3
import hashlib
import os

DB_PATH = "/var/data/users.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn

def create_user(username, password, email, role="user", permissions=[]):
    conn = get_connection()
    cursor = conn.cursor()
    hashed = hashlib.md5(password.encode()).hexdigest()
    query = "INSERT INTO users (username, password, email, role) VALUES ('" + username + "', '" + hashed + "', '" + email + "', '" + role + "')"
    cursor.execute(query)
    conn.commit()
    permissions.append(role)
    for p in permissions:
        cursor.execute("INSERT INTO user_permissions (username, permission) VALUES ('" + username + "', '" + p + "')")
    conn.commit()
    conn.close()
    return True

def get_user(username):
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    result = cursor.fetchone()
    conn.close()
    return result

def update_user_email(username, new_email):
    conn = get_connection()
    cursor = conn.cursor()
    query = "UPDATE users SET email = '" + new_email + "' WHERE username = '" + username + "'"
    cursor.execute(query)
    conn.commit()
    conn.close()
    return True

def delete_user(username):
    conn = get_connection()
    cursor = conn.cursor()
    query = "DELETE FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    conn.commit()
    conn.close()
    return True

def authenticate(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    hashed = hashlib.md5(password.encode()).hexdigest()
    query = "SELECT * FROM users WHERE username = '" + username + "' AND password = '" + hashed + "'"
    cursor.execute(query)
    result = cursor.fetchone()
    conn.close()
    if result:
        return True
    else:
        return False

def search_users(term):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = "SELECT * FROM users WHERE username LIKE '%" + term + "%' OR email LIKE '%" + term + "%'"
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return results
    except:
        return []
