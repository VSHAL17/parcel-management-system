from parcel import app
from models import db
from models import Staff
from models import db, User
from models import db, Courier
from models import db, Parcel
from models import db, Notification
from models import db, Feedback

from parcel import app
from database import db
from sqlalchemy import text



with app.app_context():
    db.session.query(Feedback).delete()  # Deletes all rows in feedback table
    db.session.commit()  # Save changes
    print("All data deleted from feedback table!")


with app.app_context():

    
    
    db.create_all()
    print("Database initialized!")