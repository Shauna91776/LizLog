
from flask import Blueprint, render_template, request, flash, redirect, url_for,session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
import re

from .models import User
from . import db

auth = Blueprint("auth", __name__)


@auth.route("/sign-up", methods=["GET", "POST"])
def sign_up():
    if current_user.is_authenticated:
        return redirect(url_for("views.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not password or not confirm_password:
            flash("All fields are required.", "error")
        elif not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
            flash("Username must be 3-30 characters and contain only letters, numbers, and underscores.", "error")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        elif User.query.filter_by(username=username).first():
            flash("Username already exists.", "error")
        else:
            new_user = User(
                username=username,
                password=generate_password_hash(password),
                role="user"
            )

            db.session.add(new_user)
            db.session.commit()

            session.permanent =True
            login_user(new_user)
            flash("Account created successfully!", "success")
            return redirect(url_for("views.dashboard"))

    return render_template("sign_up.html", user=current_user)


@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("views.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()

        if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
            flash("Invalid username or password.", "error")
            return render_template("login.html", user=current_user)

        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session.permanent =True
            login_user(user)
            flash("Logged in successfully.", "success")
            return redirect(url_for("views.dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("login.html", user=current_user)


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))