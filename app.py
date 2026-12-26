import os, secrets, re
from flask_wtf import CSRFProtect
from flask import Flask, render_template, redirect, url_for, session, g, request, abort, flash
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError

load_dotenv()  

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
csrf = CSRFProtect(app)


app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    "mysql+pymysql",
    username="portzero_app",
    password=os.environ["DB_PASSWORD"],
    host="127.0.0.1",
    port=3306,
    database="portzero",
)
db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(24), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="learner")
    display_name = db.Column(db.String(60))
    bio = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, server_default=db.func.now())

@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Tables created")
    
@app.route('/')
def home():
    return "this is the home page"

@app.route('/challenges')
def challenges():
    return "this is the challenges page"

@app.route('/paths/<key>')
def path(key):
    return f"Path page for {key}"

@app.route('/challenges/<key>')
def challenge(key):
    return f"Challenge page for {key}"

@app.route('/dashboard')
def dashboard():
    return "this is the dashboard page"

@app.route('/auth/<page>', methods=['GET', 'POST'])
def auth(page):
    if page not in ('login', 'signup', 'forgot'):
        abort(404)

    if page == 'signup' and request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not re.fullmatch(r'[A-Za-z0-9_]{3,24}', username):
            flash('Username must be 3 to 24 letters, digits or underscores.')
        elif not 8 <= len(password) <= 128:
            flash('Password must be 8 to 128 characters. Passphrases are recommended.')
        elif password != confirm:
            flash('Passwords do not match.')
        else:
            user = User(username=username, password_hash=generate_password_hash(password))
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash('That username is taken.')
            else:
                flash('Account has been successfully created. You can sign in now.')
                return redirect(url_for('auth', page='login'))

    return render_template('auth.html', page=page)

@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth', page='login'))

@app.route('/profile')
def profile():
    return "this is the profile page"

@app.route('/paths')
def catalog():
    return "this is the catalog page"

@app.route('/settings')
def settings():
    return "this is the settings page"

if __name__ == '__main__':
    app.run(debug=True)

