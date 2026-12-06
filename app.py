import os
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from forms import RegisterForm, LoginForm, ProfileForm
from models import db, User, Student

app = Flask(__name__, instance_relative_config=True)
app.config["SECRET_KEY"] = "my-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.static_folder, "uploads")
app.config["ALLOWED_EXTENSIONS"] = {"jpg", "jpeg", "png"}

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]


@app.route("/")
def home():
    return render_template(
        "home.html",
        name="SANTARIN",
        section="TUPM-26-1865",
        display_name="SANTARIN",
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data.lower()).first()
        if existing_user:
            flash("Email already registered.")
            return redirect(url_for("register"))
        user = User(
            email=form.email.data.lower(),
            password=generate_password_hash(form.password.data),
            role=form.role.data,
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful!")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            return redirect(url_for("students"))
        flash("Invalid email or password.")
    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("home"))


@app.route("/students")
@login_required
def students():
    student_list = Student.query.order_by(Student.full_name).all()
    return render_template("students.html", students=student_list)


@app.route("/add-student", methods=["POST"])
@login_required
def add_student():
    if current_user.role != "admin":
        flash("Permission denied: admin access is required.")
        return redirect(url_for("students"))
    name = request.form["name"].strip()
    email = request.form["email"].strip().lower()
    if not name or not email:
        flash("Name and email are required.")
        return redirect(url_for("students"))
    if Student.query.filter_by(email=email).first():
        flash("Student email already exists.")
        return redirect(url_for("students"))
    db.session.add(Student(full_name=name, email=email))
    db.session.commit()
    flash("Student added successfully.")
    return redirect(url_for("students"))


@app.route("/delete-student/<int:id>")
@login_required
def delete_student(id):
    if current_user.role != "admin":
        flash("Permission denied: admin access is required.")
        return redirect(url_for("students"))
    student = db.session.get(Student, id)
    if student is None:
        flash("Student not found.")
        return redirect(url_for("students"))
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted successfully.")
    return redirect(url_for("students"))


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm()
    if form.validate_on_submit():
        current_user.display_name = form.display_name.data.strip()
        file = form.image.data
        if file and allowed_file(file.filename):
            os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            current_user.image_filename = filename
        elif file:
            flash("Only JPG, JPEG, and PNG files are allowed.")
            return render_template("profile.html", form=form)
        db.session.commit()
        flash("Profile updated successfully.")
        return redirect(url_for("profile"))
    return render_template("profile.html", form=form)


@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


with app.app_context():
    db.create_all()
    if not User.query.filter_by(email="admin@tup.edu.ph").first():
        db.session.add(User(
            email="admin@tup.edu.ph",
            password=generate_password_hash("admin123"),
            role="admin",
            display_name="SANTARIN",
        ))
    if not User.query.filter_by(email="viewer@tup.edu.ph").first():
        db.session.add(User(
            email="viewer@tup.edu.ph",
            password=generate_password_hash("viewer123"),
            role="viewer",
            display_name="Viewer",
        ))
    if Student.query.count() == 0:
        db.session.add_all([
            Student(full_name="Maria Santos", email="maria@example.com"),
            Student(full_name="Juan Dela Cruz", email="juan@example.com"),
            Student(full_name="Ana Reyes", email="ana@example.com"),
        ])
    db.session.commit()


if __name__ == "__main__":
    app.run(debug=True)
