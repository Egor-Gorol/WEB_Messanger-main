from flask import abort, flash, redirect, render_template, request, url_for, session
from flask_login import  current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash
from forms import LoginForm

from models import User
from settings import DatabaseConfig, Session

from flask import Blueprint

import sqlite3

bp = Blueprint("users", __name__)

# @bp.route("/account/admin/")
# @login_required
# def admin_panel():
#     # Перевіряти роль користувача перед відображенням сторінки
#     if not current_user.is_admin:
#         abort(403)
#     return "Ласкаво просимо до адмін-панелі!"


@bp.route("/account")
@login_required
def account():
    return render_template("account.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        email = request.form["email"]
        hashed = generate_password_hash(password)

        user = User.get_by_username(username)
        if user:
            flash("Користувач з таким ім'ям вже існує. Спробуйте інше ім'я.")
            return redirect(url_for("register"))
        else:
            new_user = User(username=username, password=hashed, email=email)

            with Session() as session_db:
                session_db.add(new_user)
                session_db.commit()

            flash("Реєстрація успішна, увійдіть у свій акаунт.")
            return redirect(url_for("login"))

    return render_template("auth/register.html", title="Реєстрація")


@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        user = User.get_by_username(username)

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Вхід успішний!")
            return redirect(url_for("index"))
        else:
            flash("Невірне ім'я користувача або пароль.")
            return redirect(url_for("login"))
    return render_template("auth/login.html", title="Вхід", form=form)


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))



# @bp.route('/my_friends', methods=['GET'])
# @login_required
# def my_friends():
#     user = User.get_by_id(current_user.id)
#     friends = user.friends if user else []
#     return render_template('my_friends.html', friends=friends)




@bp.route('/my_friends')
def my_friends():
    if 'user_id' not in session:
        return redirect(url_for('login'))

conn = sqlite3.connect('app.db')
c = conn.cursor()

# Таблица пользователей
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT,
    password TEXT
)
''')

# Таблица друзей
c.execute('''
CREATE TABLE IF NOT EXISTS friends (
    user_id INTEGER,
    friend_id INTEGER,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(friend_id) REFERENCES users(id),
    PRIMARY KEY (user_id, friend_id)
)
''')

    # user_id = session['user_id']
    # db = sqlite3.connect(DatabaseConfig)

    # friends = db.execute('''CREATE TABLE users (
    #     id INTEGER PRIMARY KEY AUTOINCREMENT,
    #     username TEXT NOT NULL UNIQUE,
    #     email TEXT,
    #     password TEXT NOT NULL
    # )''')

    # # Отримуємо всіх друзів користувача
    # friends = db.execute('''
    #     SELECT u.id, u.username, u.email
    #     FROM users u
    #     JOIN friends f ON f.friend_id = u.id
    #     WHERE f.user_id = ?
    # ''', (user_id,)).fetchall()

    # return render_template('my_friends.html', friends=friends)

