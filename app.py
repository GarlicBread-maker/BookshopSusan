from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os

app = Flask(__name__) # flask bu kod sayesinde templates , static ve.s fayllarin yerlerini tapa bilir
app.secret_key = 'pizza_shop_gizli_acar_2029'  
# Nədir? Təhlükəsizlik üçün gizli açar (şifrə).
# Nə işə yarayır?
# Session (Sessiya): İstifadəçi login etdikdən sonra səhifəni yeniləsə belə, çıxış etməməsi üçün istifadəçi məlumatları (user_id, username) şifrələnmiş cookie-də saxlanılır. Bu şifrə olmadan session işləməz.
# Flash Mesajlar: Əvvəlki dərslərdə öyrəndiyiniz {% with messages = get_flashed_messages... %} kodu session üzərində işləyir. Secret key yoxdursa, flash mesajları işləməyəcək.
# Təhlükəsizlik Xəbərdarlığı: Bu kodu heç vaxt GitHub-a yükləməyin. Real layihədə bunu təsadüfi və uzun bir simvol etməlisiniz (məsələn: os.urandom(24)). 
DB_NAME = 'database.db'

# ========== VERİTABANI FUNKSİYALARI ==========

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # dataya column adları ilə müraciət etməyə imkan verir.
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # İstifadəçi cədvəli
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Sifariş cədvəli
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()

# ========== DEKORATOR (Login Yoxlaması) ==========

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Zəhmət olmasa əvvəlcə daxil olun!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ========== ROUTE-LAR ==========

@app.route('/templates/final.html')
@app.route('/final.html')
@app.route('/home.html')
@app.route('/home')
@app.route('/')
def home():
    user = session.get('username')
    return render_template('home.html', user=user)

@app.route('/index')
def index():
    return redirect(url_for('home'))

@app.route('/templates/contact.html')
@app.route('/contact.html')
@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/templates/privacy.html')
@app.route('/privacy.html')
@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/templates/shipping.html')
@app.route('/shipping.html')
@app.route('/shipping')
def shipping():
    return render_template('shipping.html')

@app.route('/templates/login.html', methods=['GET', 'POST'])
@app.route('/login.html', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Xoş gəldiniz, ' + user['username'] + '!', 'success')
            return redirect(url_for('home'))
        else:
            flash('İstifadəçi adı və ya şifrə yanlışdır!', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/templates/sign.html', methods=['GET', 'POST'])
@app.route('/sign.html', methods=['GET', 'POST'])
@app.route('/sign', methods=['GET', 'POST'])
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not username or not email or not password:
            flash('Bütün sahələri doldurun!', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                (username, email, hashed_password)
            )
            conn.commit()
            conn.close()
            flash('Qeydiyyat uğurlu! İndi daxil ola bilərsiniz.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Bu istifadəçi adı və ya email artıq mövcuddur!', 'danger')
            return redirect(url_for('register'))
    
    return render_template('sign.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Çıxış edildi!', 'info')
    return redirect(url_for('home'))

@app.route('/order', methods=['POST'])
@login_required
def order():
    # Səbət məlumatlarını buradan alacaqsınız
    flash('Sifarişiniz qəbul edildi!', 'success')
    return redirect(url_for('home'))


try:
    init_db()
except sqlite3.OperationalError:
    pass

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)