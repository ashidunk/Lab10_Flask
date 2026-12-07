from app import app
from models import db
from sqlalchemy import inspect, text

with app.app_context():

    # Check existing database columns
    inspector = inspect(db.engine)
    columns = [column['name'] for column in inspector.get_columns('users')]

    with db.engine.begin() as connection:

        # Add role column
        if 'role' not in columns:
            connection.execute(text(
                "ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'viewer'"
            ))
            print("Role column added.")

        # Add display_name column
        if 'display_name' not in columns:
            connection.execute(text(
                "ALTER TABLE users ADD COLUMN display_name VARCHAR(150)"
            ))
            print("Display name column added.")

        # Add image_filename column
        if 'image_filename' not in columns:
            connection.execute(text(
                "ALTER TABLE users ADD COLUMN image_filename VARCHAR(255)"
            ))
            print("Image filename column added.")

        # Give existing users a default display name
        connection.execute(text(
            "UPDATE users SET display_name = substr(email, 1, instr(email, '@') - 1) WHERE display_name IS NULL"
        ))

    print("Database migration completed successfully!")