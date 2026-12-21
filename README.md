# PortZero

PortZero is a cybersecurity learning website for a university project. Choose Web Penetration Testing, SOC Analyst or Network Security, then work through illustrated lessons and check your understanding with quizzes. The GitHub repository is named Mini-HTB.

## Project Directories
```
./PortZero
├── templates
│   ├── settings.html
│   ├── profile.html
│   ├── paths.html
│   ├── path.html
│   ├── dashboard.html
│   ├── courses
│   │   ├── web-pen-testing.html
│   │   ├── soc-analyst.html
│   │   ├── secure-web-development.html
│   │   ├── quiz.html
│   │   ├── network-security.html
│   │   ├── figure-markers.html
│   │   ├── feedback.html
│   │   ├── digital-forensics.html
│   │   ├── cover.html
│   │   └── catalog.html
│   ├── challenges.html
│   ├── challenge.html
│   ├── base.html
│   └── auth.html
├── static
│   ├── style.css
│   ├── server.svg
│   ├── script.js
│   ├── portzero.png
│   └── courses.css
├── requirements.txt
├── README.md
├── quizzes.py
├── __pycache__
│   ├── quizzes.cpython-314.pyc
│   └── app.cpython-314.pyc
└── app.py
```

## Run the local preview

This frontend uses Jinja templates, CSS and JavaScript. Flask renders the pages and checks quiz submissions. The current frontend commit leaves `app.py` and `requirements.txt` local, so a fresh clone needs those preview files before it can run. Opening a template directly in Live Server shows the Jinja source.

From the project directory on Linux, set up the environment once.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

For later sessions, run the following from the same directory.

```bash
source .venv/bin/activate
python app.py
```

Open [PortZero](http://127.0.0.1:5000). Sign in with username `demo` and password `practice-only`, or register a temporary learner to test password changes. Restarting Flask resets accounts, profile edits, enrollments and solves. The demo password is fixed. Email recovery is unavailable.

