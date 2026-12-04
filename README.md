# EduNova — Online Education Website

A beginner-friendly full-stack e-learning project built with **HTML, CSS, JavaScript, Python Flask, and SQLite**.

## Features
- Responsive home page and course catalog with search/category filtering
- Course detail and curriculum pages
- Student registration and login (passwords are hashed)
- Course enrollment
- Student dashboard with enrollment and lesson completion progress
- Learning room with lesson notes and a quick multiple-choice quiz
- SQLite database created and seeded automatically on first run

## Pages
1. Home `/`
2. Explore courses `/courses`
3. Course details `/course/<id>`
4. Student dashboard `/dashboard`
5. Learning room `/learn/<lesson_id>`
6. Login `/login`
7. Register `/register`

## Requirements
- Python 3.10 or newer recommended
- pip
- A browser

## Run the project (Windows)
1. Extract `EduNova_Project.zip`.
2. Open the extracted `edunova` folder in VS Code.
3. Open Terminal in that folder.
4. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
5. Activate it:
   ```bash
   venv\Scripts\activate
   ```
6. Install Flask:
   ```bash
   pip install -r requirements.txt
   ```
7. Start the server:
   ```bash
   python app.py
   ```
8. Open the local address shown in the terminal, usually `http://127.0.0.1:5000`.

## Run the project (macOS / Linux)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Then open `http://127.0.0.1:5000`.

## First-time database setup
When `app.py` starts, it creates `edunova.db` and these tables if they do not exist:
- `users` — account name, email, password hash
- `courses` — course information
- `lessons` — lesson content and order
- `enrollments` — which student joined which course
- `progress` — completed lessons
- `quiz_scores` — quiz attempts and scores

Starter courses and lessons are inserted only when the courses table is empty.

## How frontend, backend, and database connect
1. The browser requests a page such as `/courses`.
2. Flask matches the URL to a Python route in `app.py`.
3. The route queries SQLite using parameterized SQL.
4. Flask passes the database rows into a Jinja HTML template.
5. The browser renders HTML and loads `static/style.css` and `static/main.js`.
6. When a student enrolls or completes a lesson, the browser submits a POST form.
7. Flask validates the session and writes the change to SQLite.

## Project structure
```
edunova/
├── app.py
├── requirements.txt
├── README.md
├── edunova.db          # generated automatically after first run
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── courses.html
│   ├── course_detail.html
│   ├── dashboard.html
│   ├── learn.html
│   ├── login.html
│   ├── register.html
│   └── 404.html
└── static/
    ├── style.css
    └── main.js
```

## Customize courses
Edit `COURSES`, `LESSONS`, and `QUIZ` near the top of `app.py`. For a fresh seed after editing, stop the server, delete `edunova.db`, and run `python app.py` again. This resets local database data.

## Important before deployment
This is a learning/demo project, not production-hardened. Set a strong random `SECRET_KEY` in the environment, turn off Flask debug mode, add CSRF protection and email validation, configure secure cookies/HTTPS, and review access controls before hosting it publicly. The lesson content and quizzes are starter sample content; replace them with your own material.
