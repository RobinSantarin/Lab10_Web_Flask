from flask_wtf import FlaskForm
from flask_wtf.file import FileField
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import InputRequired, Email, Length


class RegisterForm(FlaskForm):
    email = StringField(
        "Email",
        description="Your school email address",
        validators=[InputRequired(), Email(), Length(max=50)],
    )
    password = PasswordField(
        "Password",
        validators=[InputRequired(), Length(min=4)],
    )
    role = SelectField("Role", choices=[("viewer", "Viewer"), ("admin", "Admin")])
    submit = SubmitField("Register")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[InputRequired(), Email()])
    password = PasswordField("Password", validators=[InputRequired()])
    submit = SubmitField("Login")


class ProfileForm(FlaskForm):
    display_name = StringField("Display Name", validators=[InputRequired(), Length(max=150)])
    image = FileField("Profile Picture")
    submit = SubmitField("Update Profile")
