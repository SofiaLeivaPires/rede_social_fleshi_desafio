from flask import render_template, url_for, redirect
from flask_login import login_required, login_user, logout_user, current_user
from appfleshi import app, database, bcrypt
from appfleshi.forms import LoginForm, RegisterForm, PhotoForm, ProfilePhotoForm
from appfleshi.models import User, Photo
import os
from werkzeug.utils import secure_filename
from flask import abort
from appfleshi.forms import DeletePhotoForm



@app.route('/', methods=['GET', 'POST'])
def homepage():
    login_form = LoginForm()
    if login_form.validate_on_submit():
        user = User.query.filter_by(email=login_form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, login_form.password.data):
            login_user(user)
            return redirect(url_for('feed'))
    return render_template('homepage.html', form=login_form)

@app.route("/createaccount", methods=['GET', 'POST'])
def createaccount():
    register_form = RegisterForm()
    if register_form.validate_on_submit():
        password = bcrypt.generate_password_hash(register_form.password.data)
        user = User(username=register_form.username.data, email=register_form.email.data, password=password)
        database.session.add(user)
        database.session.commit()
        login_user(user, remember=True)
        return redirect(url_for('profile', user_id=user.id))
    return render_template('createaccount.html', form=register_form)

@app.route("/profile/<user_id>", methods=['GET', 'POST'])
@login_required
def profile(user_id):
    delete_form = DeletePhotoForm()  # instância do formulário de exclusão

    if int(user_id) == int(current_user.id):
        photo_form = PhotoForm()
        if photo_form.validate_on_submit():
            file = photo_form.photo.data
            secure_name = secure_filename(file.filename)
            path = os.path.join(os.path.abspath(os.path.dirname(__file__)), app.config['UPLOAD_FOLDER'], secure_name)
            file.save(path)
            photo = Photo(file_name=secure_name, user_id=current_user.id)
            database.session.add(photo)
            database.session.commit()
        return render_template('profile.html', user=current_user, form=photo_form, delete_form=delete_form)
    else:
        user = User.query.get(int(user_id))
        return render_template('profile.html', user=user, form=None, delete_form=None)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('homepage'))


@app.route("/feed")
@login_required
def feed():
    photos = Photo.query.order_by(Photo.upload_date.desc()).all()
    return render_template("feed.html", photos=photos)


@app.route("/choosephoto/<int:user_id>", methods=["GET", "POST"])
@login_required
def choosephoto(user_id):
    user = User.query.get_or_404(user_id)

    if user.id != current_user.id:
        abort(403)

    form = ProfilePhotoForm()

    if form.validate_on_submit():
        file = form.photo.data
        filename = secure_filename(file.filename)

        # pasta de perfis
        save_path = os.path.join(app.static_folder, "profile_photos", filename)
        file.save(save_path)

        # salvar no banco
        user.profile_photo = f"profile_photos/{filename}"
        database.session.commit()

        return redirect(url_for("profile", user_id=user.id))

    return render_template("profile.html", user=user, form=form)


@app.route("/delete_photo/<int:photo_id>", methods=["POST"])
@login_required
def delete_photo(photo_id):
    photo = Photo.query.get_or_404(photo_id)

    # verifica se a foto pertence ao usuário logado
    if photo.user_id != current_user.id:
        abort(403)

    # caminho do arquivo
    photo_path = os.path.join(app.static_folder, "posts_photos", photo.file_name)
    if os.path.exists(photo_path):
        os.remove(photo_path)

    # remove do banco
    database.session.delete(photo)
    database.session.commit()

    return redirect(url_for("profile", user_id=current_user.id))

