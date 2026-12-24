import os, secrets
from flask_wtf import CSRFProtect
from flask import Flask, render_template, redirect, url_for, session, g, request, abort

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
csrf = CSRFProtect(app)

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

@app.route('/auth/<page>')
def auth(page):
    if page not in ('login', 'signup', 'forgot'):
        abort(404)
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

