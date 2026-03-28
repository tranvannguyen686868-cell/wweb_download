from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from database import get_db_connection, init_db
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey' # Change this in production

# Initialize database
init_db()

@app.route('/')
def index():
    conn = get_db_connection()
    apks = conn.execute('SELECT * FROM apks ORDER BY date_added DESC').fetchall()
    conn.close()
    return render_template('index.html', apks=apks)

@app.route('/apk/<int:id>')
def details(id):
    conn = get_db_connection()
    apk = conn.execute('SELECT * FROM apks WHERE id = ?', (id,)).fetchone()
    conn.close()
    if apk is None:
        return "APK not found", 404
    return render_template('details.html', apk=apk)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        admin = conn.execute('SELECT * FROM admin WHERE username = ? AND password_hash = ?', (username, password)).fetchone()
        conn.close()
        
        if admin:
            session['logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin_dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    apks = conn.execute('SELECT * FROM apks ORDER BY date_added DESC').fetchall()
    conn.close()
    return render_template('admin.html', apks=apks)

@app.route('/admin/upload', methods=['POST'])
def upload_apk():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    name = request.form['name']
    version = request.form['version']
    gdrive_link = request.form['gdrive_link']
    notification = request.form.get('notification', '')
    
    if name and version and gdrive_link:
        conn = get_db_connection()
        conn.execute('INSERT INTO apks (name, version, gdrive_link, notification) VALUES (?, ?, ?, ?)',
                     (name, version, gdrive_link, notification))
        conn.commit()
        conn.close()
        flash('APK added successfully!', 'success')
    else:
        flash('All fields except notification are required!', 'warning')
        
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete/<int:id>')
def delete_apk(id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM apks WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('APK deleted successfully!', 'info')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
