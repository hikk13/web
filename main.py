import os
from flask import Flask, render_template, request, redirect
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from data import db_session
from data.users import User
from data.collections import Collection
from data.items import Item
from forms.user import RegisterForm, LoginForm, ProfileForm
from forms.collection import CollectionForm
from math import ceil
from PIL import Image

app = Flask(__name__)
app.config["SECRET_KEY"] = "yandexlyceum_secret_key"
app.config["UPLOAD_FOLDER"] = "static/uploads/avatars"
app.config["WTF_CSRF_ENABLED"] = False

login_manager = LoginManager()
login_manager.init_app(app)


# Регистрация и вход
@app.route("/")
@app.route("/main_page")
def main_page():
    if request.cookies.get("authorized") == "true":
        return redirect("/my_collections")
    return render_template("main_page.html", title="Ucollections")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if form.password.data != form.password_again.data:
            return render_template("register.html", title="Регистрация",
                                   form=form,
                                   message="Пароли не совпадают")
        db_sess = db_session.create_session()
        if db_sess.query(User).filter(User.email == form.email.data).first():
            return render_template("register.html", title="Регистрация",
                                   form=form,
                                   message="Такой пользователь уже есть")
        user = User(
            name=form.name.data,
            email=form.email.data,
        )
        user.set_password(form.password.data)
        db_sess.add(user)
        db_sess.commit()

        login_user(user, remember=form.remember_me.data)
        response = redirect("/my_collections")
        response.set_cookie("authorized", "true", max_age=60 * 60 * 24 * 7)
        return response
    return render_template("register.html", title="Регистрация", form=form)


@login_manager.user_loader
def load_user(user_id):
    db_sess = db_session.create_session()
    return db_sess.get(User,user_id)


@app.route("/login",  methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        db_sess = db_session.create_session()
        user = db_sess.query(User).filter(User.email == form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            response = redirect("/my_collections")
            response.set_cookie("authorized", "true", max_age=60 * 60 * 24 * 7)
            return response
        return render_template("login.html",
                               message="Неправильный логин или пароль",
                               form=form)
    return render_template("login.html", title="Авторизация", form=form)


# Просмотр своего и редактирование своего профиля
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm()

    if request.method == "GET":
        form.name.data = current_user.name
        form.email.data = current_user.email

    if form.validate_on_submit():
        current_user.name = form.name.data
        current_user.email = form.email.data

        if form.avatar.data:
            avatar_file = form.avatar.data
            extension = avatar_file.filename.rsplit('.', 1)[1].lower()
            filename = f"user_{current_user.id}_avatar.{extension}"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

            img = Image.open(avatar_file)
            size = min(img.size)
            left = (img.width - size) // 2
            top = (img.height - size) // 2
            img_cropped = img.crop((left, top, left + size, top + size))
            img_cropped = img_cropped.resize((200, 200), Image.Resampling.LANCZOS)
            img_cropped.save(filepath)

            current_user.avatar = filename

        db_sess = db_session.create_session()
        db_sess.merge(current_user)
        db_sess.commit()
        db_sess.close()

        return redirect("/profile")
    return render_template("profile.html", form=form, user=current_user)


# Работа со своими коллекциями
@app.route("/my_collections", methods=["GET", "POST"])
@login_required
def my_collections():
    page = request.args.get("page", 1, type=int)
    per_page = 10

    db_sess = db_session.create_session()
    query = (db_sess.query(Collection).filter(Collection.user_id == current_user.id)
             .order_by(Collection.created_date.desc()))

    amount_collections = query.count()
    pages = ceil(amount_collections / per_page)
    collections = query.limit(per_page).offset((page - 1) * per_page).all()

    db_sess.close()

    return render_template("my_collections.html", title="Ucollections", collections=collections,
                           page=page, pages=pages, total=amount_collections,)


@app.route("/create_collection",  methods=["GET", "POST"])
@login_required
def add_collection():
    form = CollectionForm()

    if request.method == "POST":
        if "add_item" in request.form:
            form.items.append_entry()
            return render_template("creating.html", form=form, title="Ucollections")

        for key in request.form:
            if key.startswith('remove_item_'):
                i = int(key.split('_')[-1])
                if 0 <= i < len(form.items.entries):
                    form.items.entries.pop(i)
                return render_template("creating.html", form=form, title="Ucollections")

        if form.validate_on_submit():
            db_sess = db_session.create_session()
            collection = Collection(
                name=form.name.data,
                description=form.description.data,
                category_id=form.category.data,
                is_private=form.is_private.data,
                user_id=current_user.id
            )
            db_sess.add(collection)
            db_sess.flush()

            for item_form in form.items.entries:
                if item_form.title.data:
                    item = Item(
                        title=item_form.title.data,
                        year=item_form.year.data,
                        rating=item_form.rating.data,
                        status_id=item_form.status.data,
                        notes=item_form.notes.data,
                        collection_id=collection.id
                    )
                    db_sess.add(item)

            db_sess.commit()
            return redirect("/my_collections")
        else:
            return render_template("creating.html", form=form, title="Ucollections")

    return render_template("creating.html", form=form, title="Ucollections")


@app.route("/collection/<int:collection_id>")
@login_required
def view_collection(collection_id):
    db_sess = db_session.create_session()
    collection = db_sess.query(Collection).filter(Collection.id == collection_id).first()
    items = collection.items
    db_sess.close()
    return render_template("view_collection.html", collection=collection, items=items, title=collection.name)


# Выход из аккаунта
@app.route("/logout")
@login_required
def logout():
    logout_user()
    response = redirect("/")
    response.delete_cookie("authorized")
    return response


if __name__ == "__main__":
    db_session.global_init("db/ucollections.db")
    app.register_blueprint(ucollections_api.blueprint)
    app.run(port=8080, host="127.0.0.1")
