import os, secrets, re
from flask_wtf import CSRFProtect
from flask import Flask, render_template, redirect, url_for, session, g, request, abort, flash, render_template_string
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from functools import wraps
from datetime import timedelta
from quizzes import register_quizzes

load_dotenv()  

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
csrf = CSRFProtect(app)

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
HASH_METHOD = "scrypt:131072:8:1"
DUMMY_HASH = generate_password_hash(secrets.token_hex(16), method=HASH_METHOD)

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
    enrollments = db.relationship("Enrollment", cascade="all, delete-orphan")

    @property
    def name(self):
        return self.display_name or self.username

    @property
    def enrolled(self):
        return {e.path_key for e in self.enrollments}

class Enrollment(db.Model):
    __tablename__ = "enrollments"
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    path_key = db.Column(db.String(10), primary_key=True)
    enrolled_at = db.Column(db.DateTime, server_default=db.func.now())
PATHS = {
    "web": ("Web", "Test and secure web applications.", "globe"),
    "soc": ("SOC", "Watch for attacks and investigate incidents.", "shield"),
    "net": ("Network", "Understand traffic and protect networks.", "network"),
}
@app.context_processor
def shared_data():  
    return {
        "user": g.get("user"),
        "paths": PATHS,
        "labs": {},
        "groups": {key: [] for key in PATHS},
        "pending": {key: [] for key in PATHS},
        "solved": set(),
        "points": 0,
    }
@app.before_request
def load_user():
    user_id = session.get('user_id')
    g.user = db.session.get(User, user_id) if user_id else None

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash('Please sign in first.')
            return redirect(url_for('auth', page='login'))
        return view(*args, **kwargs)
    return wrapped

@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Tables created")
    
@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/challenges')
def challenges():
    return "this is the challenges page"

@app.route('/paths')
@login_required
def catalog():
    return render_template('paths.html', pick=request.args.get('interest'))

@app.route('/paths/<key>', methods=['GET', 'POST'])
@login_required
def path(key):
    if key not in PATHS:
        abort(404)
    if request.method == 'POST':
        row = db.session.get(Enrollment, (g.user.id, key))
        if row:
            db.session.delete(row)
        else:
            db.session.add(Enrollment(user_id=g.user.id, path_key=key))
        db.session.commit()
        return redirect(url_for('path', key=key))
    return render_template('path.html', key=key)

@app.route('/challenges/<key>')
def challenge(key):
    return f"Challenge page for {key}"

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
            user = User(username=username, password_hash=generate_password_hash(password, method=HASH_METHOD))
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash('That username is taken.')
            else:
                flash('Account has been successfully created. You can sign in now.')
                return redirect(url_for('auth', page='login'))
            
    if page == 'login' and request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = db.session.execute(
            db.select(User).filter_by(username=username)
        ).scalar_one_or_none()
        stored_hash = user.password_hash if user else DUMMY_HASH

        if len(password) <= 128 and check_password_hash(stored_hash, password) and user:
            session.clear()
            session['user_id'] = user.id
            session.permanent = True
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.')
    return render_template('auth.html', page=page)
    
@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth', page='login'))

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST' and request.args.get('section') != 'security':
        name = request.form.get('name', '').strip()
        bio = request.form.get('bio', '').replace('\r\n', '\n').strip()

        if not 1 <= len(name) <= 32:
            flash('Display name must be 1 to 32 characters.')
        elif len(bio) > 240:
            flash('Bio must be less than 240 characters.')
        else:
            g.user.display_name = name
            g.user.bio = bio
            db.session.commit()
            flash('Profile saved successfully.')
        return redirect(url_for('settings'))

    return render_template('settings.html')

register_quizzes(app)
app.view_functions['grade_answer'] = login_required(app.view_functions['grade_answer'])

if __name__ == '__main__':
    app.run(debug=True)

