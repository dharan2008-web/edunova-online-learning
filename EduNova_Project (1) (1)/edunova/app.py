from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3, os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'edunova.db')
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-secret-key-before-deployment')

COURSES = [
    ('Python Programming from Zero', 'Programming', 'Learn Python fundamentals, functions, files, and practical problem solving.', 'Beginner', '6 hours', '🧑‍💻', '#7567f8', 4.9),
    ('Data Analytics with Python', 'Data Science', 'Explore data cleaning, analysis, visualization, and useful insights.', 'Beginner', '8 hours', '📊', '#16b8a6', 4.8),
    ('Machine Learning Foundations', 'AI & ML', 'Understand core ML concepts and build your first prediction models.', 'Intermediate', '10 hours', '🤖', '#f59e0b', 4.9),
    ('UI/UX Design Essentials', 'Design', 'Create user-centered interfaces, wireframes, and polished prototypes.', 'Beginner', '5 hours', '🎨', '#ef718a', 4.7),
    ('Web Development Bootcamp', 'Web Development', 'Build responsive websites using HTML, CSS, JavaScript, and Flask.', 'Intermediate', '12 hours', '🌐', '#4b9cf5', 4.8),
    ('Generative AI & Prompt Craft', 'AI & ML', 'Learn prompt patterns, responsible AI use, and practical AI workflows.', 'Beginner', '4 hours', '✨', '#a855f7', 4.9),
]
LESSONS = {
  1: [('Welcome to Python', 'Understand what Python is and where it is used.'), ('Variables and Data Types', 'Store information using variables, strings, numbers, and booleans.'), ('Conditions and Loops', 'Control program flow with if statements and loops.'), ('Functions and Mini Project', 'Create reusable functions and build a small password generator.')],
  2: [('Introduction to Data Analytics', 'Understand the data analytics workflow.'), ('Data Cleaning', 'Prepare data by handling missing and duplicate values.'), ('Explore and Visualize', 'Summarize data and create clear visualizations.')],
  3: [('What is Machine Learning?', 'Learn supervised, unsupervised, and reinforcement learning.'), ('Training Data and Features', 'Understand features, labels, and data splitting.'), ('Build a Simple Model', 'Train, evaluate, and improve a basic prediction model.')],
  4: [('Design Thinking', 'Discover users and define their needs.'), ('Wireframes and Layout', 'Plan page structure and user journeys.'), ('Prototype and Test', 'Create a prototype and gather feedback.')],
  5: [('HTML Structure', 'Create semantic web page structure.'), ('CSS and Responsive Design', 'Style layouts for desktop and mobile.'), ('JavaScript Interactions', 'Add dynamic behavior and connect a Flask route.')],
  6: [('Generative AI Basics', 'Learn how generative AI systems work at a high level.'), ('Prompt Patterns', 'Use clear roles, context, constraints, and examples.'), ('Responsible AI', 'Check outputs, protect privacy, and reduce errors.')],
}
QUIZ = {
  1: ('Which keyword defines a function in Python?', ['func', 'def', 'function', 'make'], 1),
  2: ('Which library is commonly used for tabular data in Python?', ['Pandas', 'Flask', 'Turtle', 'Tkinter'], 0),
  3: ('What is a model trained to do?', ['Store only images', 'Learn patterns from data', 'Replace all data', 'Format HTML'], 1),
  4: ('A wireframe is mainly used to show:', ['Page structure', 'Final database', 'Server password', 'Model accuracy'], 0),
  5: ('Which language gives a webpage its structure?', ['CSS', 'Python only', 'HTML', 'SQL'], 2),
  6: ('A useful prompt should usually include:', ['Clear task and context', 'Only emojis', 'No details', 'Private passwords'], 0),
}

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con

def init_db():
    con = db()
    con.executescript('''
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS courses(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, category TEXT NOT NULL, description TEXT NOT NULL, level TEXT NOT NULL, duration TEXT NOT NULL, icon TEXT NOT NULL, accent TEXT NOT NULL, rating REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS lessons(id INTEGER PRIMARY KEY AUTOINCREMENT, course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE, title TEXT NOT NULL, content TEXT NOT NULL, lesson_order INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS enrollments(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE, enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, course_id));
    CREATE TABLE IF NOT EXISTS progress(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE, completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, lesson_id));
    CREATE TABLE IF NOT EXISTS quiz_scores(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE, score INTEGER NOT NULL, total INTEGER NOT NULL, taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    ''')
    if con.execute('SELECT COUNT(*) FROM courses').fetchone()[0] == 0:
        for c in COURSES:
            cur = con.execute('INSERT INTO courses(title,category,description,level,duration,icon,accent,rating) VALUES(?,?,?,?,?,?,?,?)', c)
            cid = cur.lastrowid
            for i, (title, content) in enumerate(LESSONS[cid], 1):
                con.execute('INSERT INTO lessons(course_id,title,content,lesson_order) VALUES(?,?,?,?)', (cid,title,content,i))
    con.commit(); con.close()

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please log in to continue.', 'info')
            return redirect(url_for('login', next=request.path))
        return fn(*args, **kwargs)
    return wrapped

def current_user():
    if not session.get('user_id'): return None
    con=db(); user=con.execute('SELECT id,name,email FROM users WHERE id=?',(session['user_id'],)).fetchone(); con.close(); return user

@app.context_processor
def inject_user(): return {'user': current_user()}

@app.route('/')
def home():
    con=db(); courses=con.execute('SELECT * FROM courses ORDER BY rating DESC LIMIT 3').fetchall(); con.close()
    return render_template('home.html', courses=courses)

@app.route('/courses')
def courses():
    search=request.args.get('q','').strip(); category=request.args.get('category','').strip()
    con=db(); sql='SELECT * FROM courses WHERE 1=1'; params=[]
    if search: sql+=' AND (title LIKE ? OR description LIKE ?)'; params += [f'%{search}%',f'%{search}%']
    if category: sql+=' AND category=?'; params.append(category)
    rows=con.execute(sql+' ORDER BY title',params).fetchall(); cats=con.execute('SELECT DISTINCT category FROM courses ORDER BY category').fetchall(); con.close()
    return render_template('courses.html', courses=rows, categories=cats, q=search, selected=category)

@app.route('/course/<int:course_id>')
def course_detail(course_id):
    con=db(); course=con.execute('SELECT * FROM courses WHERE id=?',(course_id,)).fetchone()
    if not course: con.close(); abort(404)
    lessons=con.execute('SELECT * FROM lessons WHERE course_id=? ORDER BY lesson_order',(course_id,)).fetchall()
    enrolled=False
    if session.get('user_id'): enrolled=bool(con.execute('SELECT 1 FROM enrollments WHERE user_id=? AND course_id=?',(session['user_id'],course_id)).fetchone())
    con.close(); return render_template('course_detail.html',course=course,lessons=lessons,enrolled=enrolled)

@app.route('/enroll/<int:course_id>', methods=['POST'])
@login_required
def enroll(course_id):
    con=db(); exists=con.execute('SELECT id FROM courses WHERE id=?',(course_id,)).fetchone()
    if not exists: con.close(); abort(404)
    con.execute('INSERT OR IGNORE INTO enrollments(user_id,course_id) VALUES(?,?)',(session['user_id'],course_id)); con.commit(); con.close()
    flash('You are enrolled! Your learning journey starts now.','success'); return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    con=db(); enrolled=con.execute('''SELECT c.*, e.enrolled_at, COUNT(DISTINCT l.id) total,
      COUNT(DISTINCT p.lesson_id) done FROM enrollments e JOIN courses c ON c.id=e.course_id
      LEFT JOIN lessons l ON l.course_id=c.id LEFT JOIN progress p ON p.lesson_id=l.id AND p.user_id=e.user_id
      WHERE e.user_id=? GROUP BY c.id ORDER BY e.enrolled_at DESC''',(session['user_id'],)).fetchall()
    completed=con.execute('SELECT COUNT(*) FROM progress WHERE user_id=?',(session['user_id'],)).fetchone()[0]
    scores=con.execute('SELECT score,total FROM quiz_scores WHERE user_id=? ORDER BY taken_at DESC LIMIT 5',(session['user_id'],)).fetchall()
    con.close(); return render_template('dashboard.html',courses=enrolled,completed=completed,scores=scores)

@app.route('/learn/<int:lesson_id>', methods=['GET','POST'])
@login_required
def learn(lesson_id):
    con=db(); lesson=con.execute('SELECT l.*,c.title course_title,c.id course_id,c.icon,c.accent FROM lessons l JOIN courses c ON c.id=l.course_id WHERE l.id=?',(lesson_id,)).fetchone()
    if not lesson: con.close(); abort(404)
    enrolled=con.execute('SELECT 1 FROM enrollments WHERE user_id=? AND course_id=?',(session['user_id'],lesson['course_id'])).fetchone()
    if not enrolled: con.close(); flash('Enroll in this course before opening lessons.','info'); return redirect(url_for('course_detail',course_id=lesson['course_id']))
    all_lessons=con.execute('SELECT * FROM lessons WHERE course_id=? ORDER BY lesson_order',(lesson['course_id'],)).fetchall()
    completed=bool(con.execute('SELECT 1 FROM progress WHERE user_id=? AND lesson_id=?',(session['user_id'],lesson_id)).fetchone())
    if request.method=='POST' and request.form.get('action')=='complete':
        con.execute('INSERT OR IGNORE INTO progress(user_id,lesson_id) VALUES(?,?)',(session['user_id'],lesson_id)); con.commit(); con.close()
        flash('Lesson completed. Keep your streak going!','success'); return redirect(url_for('learn',lesson_id=lesson_id))
    quiz=QUIZ.get(lesson['course_id']); quiz_result=None
    if request.method=='POST' and request.form.get('action')=='quiz':
        answer=request.form.get('answer','')
        score=1 if answer.isdigit() and int(answer)==quiz[2] else 0
        con.execute('INSERT INTO quiz_scores(user_id,course_id,score,total) VALUES(?,?,?,1)',(session['user_id'],lesson['course_id'],score)); con.commit(); quiz_result=score
    con.close(); return render_template('learn.html',lesson=lesson,lessons=all_lessons,completed=completed,quiz=quiz,quiz_result=quiz_result)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        if not name or not email or len(password)<6: flash('Enter your name, a valid email, and a password of at least 6 characters.','error')
        else:
            con=db()
            try:
                cur=con.execute('INSERT INTO users(name,email,password_hash) VALUES(?,?,?)',(name,email,generate_password_hash(password))); con.commit(); session['user_id']=cur.lastrowid
                flash('Welcome to EduNova! Your account is ready.','success'); con.close(); return redirect(url_for('dashboard'))
            except sqlite3.IntegrityError: con.close(); flash('An account with that email already exists.','error')
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        con=db(); account=con.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone(); con.close()
        if account and check_password_hash(account['password_hash'],password):
            session['user_id']=account['id']; flash('Welcome back!','success'); return redirect(request.args.get('next') or url_for('dashboard'))
        flash('Email or password is incorrect.','error')
    return render_template('login.html')

@app.route('/logout')
def logout(): session.clear(); flash('You have been logged out.','info'); return redirect(url_for('home'))

@app.errorhandler(404)
def not_found(error): return render_template('404.html'),404

if __name__=='__main__':
    init_db()
    app.run(debug=True)
