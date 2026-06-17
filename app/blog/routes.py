from flask import Blueprint, render_template, redirect
from flask_login import login_required, current_user

from werkzeug.utils import secure_filename
import os

from app.forms import (
    PostForm,
    MemoryForm,
    PhotoForm
)

from app.models import (
    Post,
    Memory,
    Photo
)

from app import db

blog = Blueprint("blog", __name__)


@blog.route("/")
def home():
    return render_template("home.html")


# ---------------- POSTS ---------------- #

@blog.route("/create-post", methods=["GET", "POST"])
@login_required
def create_post():

    form = PostForm()

    if form.validate_on_submit():

        post = Post(
            title=form.title.data,
            content=form.content.data,
            user_id=current_user.id
        )

        db.session.add(post)
        db.session.commit()

        return redirect("/posts")

    return render_template(
        "create_post.html",
        form=form
    )


@blog.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
@login_required
def edit_post(post_id):

    post = Post.query.get_or_404(post_id)

    if post.user_id != current_user.id:
        return "Unauthorized"

    form = PostForm()

    if form.validate_on_submit():

        post.title = form.title.data
        post.content = form.content.data

        db.session.commit()

        return redirect("/posts")

    form.title.data = post.title
    form.content.data = post.content

    return render_template(
        "create_post.html",
        form=form
    )


@blog.route("/delete-post/<int:post_id>")
@login_required
def delete_post(post_id):

    post = Post.query.get_or_404(post_id)

    if post.user_id != current_user.id:
        return "Unauthorized"

    db.session.delete(post)
    db.session.commit()

    return redirect("/posts")


@blog.route("/posts")
@login_required
def posts():

    posts = Post.query.filter_by(
        user_id=current_user.id
    ).all()

    return render_template(
        "posts.html",
        posts=posts
    )


# ---------------- PRIVATE NOTES ---------------- #

@blog.route("/create-memory", methods=["GET", "POST"])
@login_required
def create_memory():

    form = MemoryForm()

    if form.validate_on_submit():

        memory = Memory(
            content=form.content.data,
            user_id=current_user.id
        )

        db.session.add(memory)
        db.session.commit()

        return redirect("/memories")

    return render_template(
        "create_memory.html",
        form=form
    )


@blog.route("/memories")
@login_required
def memories():

    memories = Memory.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Memory.created_at.desc()
    ).all()

    return render_template(
        "memories.html",
        memories=memories
    )


@blog.route("/delete-memory/<int:memory_id>")
@login_required
def delete_memory(memory_id):

    memory = Memory.query.get_or_404(memory_id)

    if memory.user_id != current_user.id:
        return "Unauthorized"

    db.session.delete(memory)
    db.session.commit()

    return redirect("/memories")


# ---------------- PRIVATE GALLERY ---------------- #

@blog.route("/upload-photo", methods=["GET", "POST"])
@login_required
def upload_photo():

    form = PhotoForm()

    if form.validate_on_submit():

        picture = form.image.data

        filename = secure_filename(
            picture.filename
        )

        picture.save(
            os.path.join(
                "app/static/private_photos",
                filename
            )
        )

        photo = Photo(
            image=filename,
            user_id=current_user.id
        )

        db.session.add(photo)
        db.session.commit()

        return redirect("/gallery")

    return render_template(
        "upload_photo.html",
        form=form
    )


@blog.route("/gallery")
@login_required
def gallery():

    photos = Photo.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Photo.created_at.desc()
    ).all()

    return render_template(
        "gallery.html",
        photos=photos
    )


@blog.route("/delete-photo/<int:photo_id>")
@login_required
def delete_photo(photo_id):

    photo = Photo.query.get_or_404(photo_id)

    if photo.user_id != current_user.id:
        return "Unauthorized"

    db.session.delete(photo)
    db.session.commit()

    return redirect("/gallery")