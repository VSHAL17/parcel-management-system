from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import func

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # e.g., "Male", "Female"
    ic_number = db.Column(db.String(20), unique=True, nullable=False)  # Identification number
    address = db.Column(db.String(200), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="User")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Staff(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    staff_email = db.Column(db.String(100), unique=True, nullable=False)
    staff_id = db.Column(db.String(50), unique=True, nullable=False)
    staff_password = db.Column(db.String(255), nullable=False)  # Store hashed passwords here
    staff_name = db.Column(db.String(100), nullable=False)
    staff_contact = db.Column(db.String(15), unique=True, nullable=False)



class Courier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    courier_name = db.Column(db.String(100), nullable=False)
    courier_username = db.Column(db.String(50), unique=True, nullable=False)
    courier_password = db.Column(db.String(255), nullable=False)  # Store hashed passwords here
    courier_contact = db.Column(db.String(15), unique=True, nullable=False)
    courier_address = db.Column(db.String(255), nullable=False)

class Parcel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    parcel_id = db.Column(db.String(100), unique=True, nullable=False)
    student_id = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(100), db.ForeignKey('user.username'), nullable=False)  # Changed this
    student_contact = db.Column(db.String(15), nullable=False)
    courier_id = db.Column(db.Integer, db.ForeignKey('courier.id'), nullable=False)
    collected = db.Column(db.Boolean, default=False, nullable=False)  # New field
    courier = db.relationship('Courier', backref='parcels')
    user = db.relationship('User', backref='parcels')  # Added this for relationship


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)



class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)  # Ensure this exists
    message = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


    def __repr__(self):
        return f"<Notification {self.id}>"

