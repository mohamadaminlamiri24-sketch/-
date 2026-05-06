from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# إعداد المسار ديال قاعدة البيانات والتصاور
DB_PATH = 'restaurant.db'
UPLOAD_FOLDER = 'static/images'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# دالة باش نفتحو قاعدة البيانات
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# إنشاء قاعدة البيانات إلا مكناتش (أول مرة)
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            image_filename TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# الصفحة الرئيسية (المنيو)
@app.route('/')
def index():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM items').fetchall()
    conn.close()
    return render_template('index.html', items=items)

# صفحة الأدمن (عرض الوجبات وإضافتهم)
@app.route('/admin', methods=('GET', 'POST'))
def admin():
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        image = request.files['image']
        
        if image:
            # حفظ التصويرة في دوسي images
            image_filename = image.filename
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
            
            # حفظ المعلومات في قاعدة البيانات
            conn.execute('INSERT INTO items (name, price, image_filename) VALUES (?, ?, ?)',
                         (name, price, image_filename))
            conn.commit()
            return redirect(url_for('admin'))

    items = conn.execute('SELECT * FROM items').fetchall()
    conn.close()
    return render_template('admin.html', items=items)

# دالة لمسح وجبة (إلا بغيتي تزيدها)
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM items WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_db()  # تأكد أن الطبلة كاينة
    app.run(debug=True)