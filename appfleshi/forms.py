from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FileField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
from appfleshi.models import User
from flask_wtf.file import FileAllowed


class PhotoForm(FlaskForm):
    # Qualquer coisa que tivesse na foto, seria aqui
    photo = FileField('Poste uma Foto', validators=[DataRequired()])
    submit = SubmitField('Postar')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Login')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if not user:
            raise ValidationError("Usuário não encontrado. Crie uma conta!")
        return None

class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    username = StringField('Nome de Usuário', validators=[DataRequired(), Length(min=2, max=20)])
    password = PasswordField('Senha', validators=[DataRequired(), Length(min=6, max=60)])
    confirm_password = PasswordField('Confirmar Senha', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Criar Conta')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("E-mail já cadastrado. Por favor, use outro e-mail ou faça login.")
        return None

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("Nome de usuário já cadastrado. Por favor, use outro nome ou faça login.")
        return None

class ProfilePhotoForm(FlaskForm):
    photo = FileField("Foto de Perfil", validators=[
        DataRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Apenas imagens são permitidas!')
    ])
    submit = SubmitField("Salvar Foto")

class DeletePhotoForm(FlaskForm):
    submit = SubmitField("Excluir")
