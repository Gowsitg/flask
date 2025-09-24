from flask import Blueprint, request, render_template, redirect, url_for, session
from flask_jwt_extended import create_access_token
from models import User, ToDo
from extensions import db

bp = Blueprint("routes", __name__)

# ---------- AUTH ROUTES ----------
@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        role = request.form.get("role", "user")

        if User.query.filter_by(username=username).first():
            return "User already exists!"

        user = User(username=username, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("routes.login"))

    return render_template("register.html", title="Register")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            return "Invalid credentials"

        claims = {"role": user.role}
        token = create_access_token(identity=user.id, additional_claims=claims)

        session["token"] = token
        session["user_id"] = user.id
        return redirect(url_for("routes.dashboard"))

    return render_template("login.html", title="Login")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("routes.login"))


# ---------- DASHBOARD ----------
@bp.route("/dashboard")
def dashboard():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("routes.login"))
    user = User.query.get(user_id)
    return render_template("dashboard.html", title="Dashboard", user=user)


# ---------- TO-DO CRUD ----------
@bp.route("/todos")
def todos():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("routes.login"))

    user = User.query.get(user_id)
    if user.role == "admin":
        todo_list = ToDo.query.all()
    else:
        todo_list = ToDo.query.filter_by(user_id=user.id).all()

    return render_template("todos.html", title="To-Do List", todos=todo_list, user=user)


@bp.route("/todos/add", methods=["POST"])
def add_todo():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("routes.login"))

    task = request.form.get("task")
    if task:
        todo = ToDo(task=task, user_id=user_id)
        db.session.add(todo)
        db.session.commit()
    return redirect(url_for("routes.todos"))


@bp.route("/todos/update/<int:todo_id>")
def update_todo(todo_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("routes.login"))

    todo = ToDo.query.get_or_404(todo_id)
    user = User.query.get(user_id)
    if todo.user_id != user_id and user.role != "admin":
        return "Not allowed", 403

    todo.done = not todo.done
    db.session.commit()
    return redirect(url_for("routes.todos"))


@bp.route("/todos/delete/<int:todo_id>")
def delete_todo(todo_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("routes.login"))

    todo = ToDo.query.get_or_404(todo_id)
    user = User.query.get(user_id)
    if todo.user_id != user_id and user.role != "admin":
        return "Not allowed", 403

    db.session.delete(todo)
    db.session.commit()
    return redirect(url_for("routes.todos"))
