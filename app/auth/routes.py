from flask import Blueprint, render_template, redirect, request
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.utils import secure_filename
import os

from app.forms import (
    RegistrationForm,
    LoginForm,
    ProfileForm
)

from app.models import User, Post
from app import db

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():

    form = RegistrationForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_user:
            return "Email already registered"

        user = User(
            username=form.username.data,
            email=form.email.data,
            password=form.password.data
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template(
        "register.html",
        form=form
    )


@auth.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        if user and user.password == form.password.data:

            login_user(user)

            return redirect("/dashboard")

        return "Invalid email or password"

    return render_template(
        "login.html",
        form=form
    )


@auth.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        username=current_user.username
    )


@auth.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    form = ProfileForm()

    if form.validate_on_submit():

        current_user.bio = form.bio.data

        if form.profile_pic.data:

            picture = form.profile_pic.data

            filename = secure_filename(
                picture.filename
            )
            
            upload_folder = os.path.join(
                "app",
                "static",
                "profile_pics"
            )
            os.makedirs(upload_folder, exist_ok=True)
            picture.save(
                os.path.join(
                    upload_folder,
                    filename
                )
            )

            current_user.profile_pic = filename

        db.session.commit()

        return redirect("/profile")

    form.bio.data = current_user.bio

    return render_template(
        "profile.html",
        user=current_user,
        form=form
    )


@auth.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect("/")


@auth.route("/users")
@login_required
def users():

    users = User.query.all()

    return render_template(
        "users.html",
        users=users
    )


@auth.route("/user/<int:user_id>")
@login_required
def user_profile(user_id):

    user = User.query.get_or_404(user_id)

    posts = Post.query.filter_by(
        user_id=user.id
    ).all()

    return render_template(
        "user_profile.html",
        user=user,
        posts=posts
    )