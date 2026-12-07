from app import app
from models import db, User

with app.app_context():

    email = input("Enter the registered email of the admin: ")

    user = User.query.filter_by(email=email).first()

    if user:
        user.role = 'admin'
        db.session.commit()

        print("User role updated to admin.")

    else:
        print("User not found.")