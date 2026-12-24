from flask import Flask, render_template, redirect, url_for, session, g, request
app = Flask(__name__)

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
    return f"this is the auth page for {page}"

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("home"))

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

