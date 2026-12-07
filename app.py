# Step 1: Import necessary libraries and modules
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# Step 2: Import forms and models
from forms import RegisterForm, LoginForm
from models import db, User, Student

import os

# Step 3: Initialize Flask app
app = Flask(__name__, instance_relative_config=True)

# Step 4: Configuration settings
app.config['SECRET_KEY'] = 'my-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Step 5: Initialize database and login manager
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


# Step 6: User loader
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Step 7: Home route
@app.route('/')
def home():
    return render_template('home.html')


# About page
@app.route('/about')
def about():
    return render_template('about.html')


# Contact page
@app.route('/contact')
def contact():
    return render_template('contact.html')


# Step 8: Register new user
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(email=form.email.data).first()

        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(form.password.data)

        user = User(
            email=form.email.data,
            password=hashed_pw,
            role='viewer',
            display_name=form.email.data.split('@')[0]
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!")
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


# Step 9: Login existing user
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(email=form.email.data).first()

        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            return redirect(url_for('students'))

        else:
            flash("Invalid email or password.")

    return render_template('login.html', form=form)


# Logout user
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('home'))


# Step 10: Display students
@app.route('/students')
@login_required
def students():
    student_list = Student.query.order_by(Student.full_name).all()

    return render_template('students.html', students=student_list)


# Step 11: Add student - ADMIN ONLY
@app.route('/add-student', methods=['POST'])
@login_required
def add_student():

    if current_user.role != 'admin':
        flash("You do not have permission to add students.")
        return redirect(url_for('students'))

    name = request.form['name']
    email = request.form['email']

    student = Student(full_name=name, email=email)

    db.session.add(student)
    db.session.commit()

    flash("Student added successfully.")
    return redirect(url_for('students'))


# Step 12: Delete student - ADMIN ONLY
@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):

    if current_user.role != 'admin':
        flash("You do not have permission to delete students.")
        return redirect(url_for('students'))

    student = Student.query.get_or_404(id)

    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully.")
    return redirect(url_for('students'))


# Step 13: Profile Management with Image Upload
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():

    if request.method == 'POST':

        display_name = request.form.get('display_name', '').strip()
        image = request.files.get('profile_image')

        if not display_name:
            flash("Please enter your display name.")
            return redirect(url_for('profile'))

        saved_filename = None

        if image and image.filename:

            filename = secure_filename(image.filename)

            if '.' in filename:
                extension = filename.rsplit('.', 1)[1].lower()
            else:
                extension = ''

            allowed_extensions = ['jpg', 'jpeg', 'png']
            allowed_mime_types = ['image/jpeg', 'image/png']

            if extension not in allowed_extensions or image.mimetype not in allowed_mime_types:
                flash("Only JPG, JPEG, and PNG images are allowed.")
                return redirect(url_for('profile'))

            upload_folder = os.path.join(app.static_folder, 'uploads')
            os.makedirs(upload_folder, exist_ok=True)

            saved_filename = f"user_{current_user.id}_{filename}"

            image.save(os.path.join(upload_folder, saved_filename))

        current_user.display_name = display_name

        if saved_filename:
            current_user.image_filename = saved_filename

        db.session.commit()

        flash("Profile updated successfully.")
        return redirect(url_for('profile'))

    return render_template('profile.html', user=current_user)


# Step 14: Custom 404 error handler
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


# Step 15: Run the application and create database
if __name__ == '__main__':

    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        db.create_all()

    app.run(debug=True)