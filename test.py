from flask import Flask, render_template, request, redirect, url_for, session
from models import db, User
from models import db, Staff
from models import db, Courier
from models import db, Parcel
from models import db, Notification
from models import db, Feedback
from werkzeug.security import generate_password_hash
from datetime import datetime
from flask import flash
from flask import make_response
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from io import BytesIO




app = Flask(__name__)
app.secret_key = "your_secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///delivery_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Predefined admin credentials
valid_credentials = {
    'VISHAL': 'vishal123',
    'DINESH': 'dinesh123',
    'IZAAN': 'izaan123',
    'ARINI': 'arini123'
}

# User, staff, and courier database (in-memory for demonstration)
registered_users = {}
registered_staff = {}
registered_couriers = {}

@app.route('/')
def home():
    return render_template("home.html")

@app.route('/user')
def user():
    return render_template("user.html")


@app.route('/admin_dashboard')
def admin_dashboard():
    if "role" not in session or session["role"] != "Admin":
        flash("Access denied! Admins only.", "danger")
        return redirect(url_for("admin_login"))

    return render_template("admin_dashboard.html", username=session["username"])


@app.route('/staff_dashboard')
def staff_dashboard():
    if "role" not in session or session["role"] != "Staff":
        flash("Access denied! Staff only.", "danger")
        return redirect(url_for("staff_login"))

    return render_template("staff_dashboard.html", username=session["username"])


@app.route('/admin_login', methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username in valid_credentials and valid_credentials[username] == password:
            session["username"] = username
            session["role"] = "Admin"
            return redirect('/admin_dashboard')

        return render_template("admin_login.html", error="Invalid Admin credentials!")

    return render_template("admin_login.html")


@app.route('/user_register', methods=["GET", "POST"])
def user_register():
    if request.method == "POST":
        full_name = request.form["full_name"]
        dob = request.form["dob"]  # This will be in 'YYYY-MM-DD' format
        phone_number = request.form["phone_number"]
        email = request.form["email"]
        gender = request.form["gender"]
        ic_number = request.form["ic_number"]
        address = request.form["address"]
        username = request.form["username"]
        password = request.form["password"]

        # Check if username, email, or IC number already exists
        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email) |
            (User.ic_number == ic_number)
        ).first()
        if existing_user:
            return render_template("user_register.html", error="User with this username, email, or IC already exists!")

        # Convert dob to a datetime object
        try:
            dob = datetime.strptime(dob, '%Y-%m-%d')
        except ValueError:
            return render_template("user_register.html", error="Invalid Date of Birth format!")

        # Register the user in the database
        new_user = User(
            full_name=full_name,
            dob=dob,
            phone_number=phone_number,
            email=email,
            gender=gender,
            ic_number=ic_number,
            address=address,
            username=username,
            password=password,
        )
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("user_login"))

    return render_template("user_register.html")

from werkzeug.security import check_password_hash  # Import if using hashed passwords

@app.route('/user_login', methods=["GET", "POST"])
def user_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user and user.password == password:  # Replace with password hashing logic if applicable
            session["username"] = user.username
            session["role"] = "User"
            session["student_id"] = user.ic_number  # Ensure `ic_number` is the unique identifier for users
            print("Session Data after Login:", session)
            return redirect('/student_dashboard')

        return render_template("user_login.html", error="Invalid credentials!")

    return render_template("user_login.html")




@app.route('/staff_register', methods=["GET", "POST"])
def staff_register():
    if request.method == "POST":
        staff_email = request.form["staff_email"]
        staff_id = request.form["staff_id"]
        staff_password = request.form["staff_password"]
        staff_name = request.form["staff_name"]
        staff_contact = request.form["staff_contact"]

        # Check if staff_id, email, or contact already exists
        existing_staff = Staff.query.filter(
            (Staff.staff_id == staff_id) |
            (Staff.staff_email == staff_email) |
            (Staff.staff_contact == staff_contact)
        ).first()
        if existing_staff:
            return render_template("staff_register.html", error="Staff with this ID, email, or contact already exists!")

        # Add the new staff to the database
        new_staff = Staff(
            staff_email=staff_email,
            staff_id=staff_id,
            staff_password=staff_password,  # Use hashed password if applicable
            staff_name=staff_name,
            staff_contact=staff_contact
        )
        db.session.add(new_staff)
        db.session.commit()
        return redirect(url_for("staff_login"))

    return render_template("staff_register.html")



@app.route('/staff_login', methods=["GET", "POST"])
def staff_login():
    if request.method == "POST":
        staff_id = request.form["staff_id"]
        staff_password = request.form["staff_password"]

        # Query the Staff table for the given staff_id
        staff = Staff.query.filter_by(staff_id=staff_id).first()

        if staff:
            # Check the password
            if staff.staff_password == staff_password:  # Replace with password hashing logic if needed
                session["username"] = staff.staff_name
                session["role"] = "Staff"
                return redirect('/staff_dashboard')
            else:
                return render_template("staff_login.html", error="Invalid password!")
        else:
            return render_template("staff_login.html", error="Staff ID not found!")

    return render_template("staff_login.html")

@app.route('/courier')
def courier():
    if "courier_id" not in session:
        flash("Please log in to access this page.", "danger")
        return redirect('/courier_login')

    courier = Courier.query.get(session['courier_id'])
    parcels = Parcel.query.filter_by(courier_id=courier.id).all()  # Correct variable name: parcels
    return render_template('courier.html', courier=courier, parcels=parcels)  # ✅ Pass "parcels"


@app.route('/courier_register', methods=['GET', 'POST'])
def courier_register():
    if request.method == 'POST':
        courier_name = request.form.get('courier_name')
        courier_username = request.form.get('courier_username')
        courier_password = request.form.get('courier_password')
        courier_contact = request.form.get('courier_contact')
        courier_address = request.form.get('courier_address')

        # Check if the username or contact already exists
        existing_courier = Courier.query.filter(
            (Courier.courier_username == courier_username) |
            (Courier.courier_contact == courier_contact)
        ).first()

        if existing_courier:
            flash('Username or contact already exists.', 'danger')
            return redirect('/courier_register')

        # Hash the password and save the courier
        hashed_password = generate_password_hash(courier_password, method='pbkdf2:sha256')
        new_courier = Courier(
            courier_name=courier_name,
            courier_username=courier_username,
            courier_password=hashed_password,
            courier_contact=courier_contact,
            courier_address=courier_address
        )
        db.session.add(new_courier)
        db.session.commit()
        flash('Courier registered successfully!', 'success')
        return redirect('/courier_login')

    return render_template('courier_register.html')

@app.route('/courier_login', methods=['GET', 'POST'])
def courier_login():
    if request.method == 'POST':
        courier_username = request.form.get('courier_username')
        courier_password = request.form.get('courier_password')

        courier = Courier.query.filter_by(courier_username=courier_username).first()

        if courier and check_password_hash(courier.courier_password, courier_password):
            session['courier_id'] = courier.id
            session['role'] = "Courier"  # Add this line
            session['username'] = courier.courier_name  # Optional: for consistency
            flash('Login successful!', 'success')
            return redirect('/courier')
        
        flash('Invalid username or password.', 'danger')
    return render_template('courier_login.html')


@app.route('/add_parcel', methods=['GET', 'POST'])
def add_parcel():
    if "courier_id" not in session:
        flash("Please log in to access this page.", "danger")
        return redirect('/courier_login')

    if request.method == 'POST':
        parcel_id = request.form.get('parcel_id')
        student_id = request.form.get('student_id')
        username = request.form.get('username')  # Changed from student_name to username
        student_contact = request.form.get('student_contact')

        # Check if the parcel ID already exists
        existing_parcel = Parcel.query.filter_by(parcel_id=parcel_id).first()
        if existing_parcel:
            flash("Parcel ID already exists!", "danger")
            return redirect(url_for("add_parcel"))

        # Add the parcel with the corrected field
        new_parcel = Parcel(
            parcel_id=parcel_id,
            student_id=student_id,
            username=username,  # Make sure this matches your Parcel model
            student_contact=student_contact,
            courier_id=session['courier_id']
        )
        db.session.add(new_parcel)
        db.session.commit()
        flash("Parcel details added successfully!", "success")
        return redirect('/courier')

    return render_template('add_parcel.html')






@app.route('/view_admin_database')
def view_admin_database():
    if "role" not in session or session["role"] != "Admin":
        flash("Access denied! Admins only.", "danger")
        return redirect('/admin_login')

    parcels = []
    try:
        with open('admin_database.txt', 'r') as file:
            for line in file:
                # Splitting and verifying the number of columns
                fields = line.strip().split(', ')
                if len(fields) == 4:  # Ensure all fields are present
                    parcel_id, user_id, username, user_contact = fields
                    parcels.append({
                        'parcel_id': parcel_id,
                        'user_id': user_id,
                        'username': username,
                        'user_contact': user_contact
                    })
                else:
                    print(f"Invalid line format: {line}")
    except FileNotFoundError:
        parcels = []

    return render_template('view_admin_database.html', parcels=parcels)


@app.route('/add_to_system/<int:parcel_id>', methods=['POST'])
def add_to_system(parcel_id):
    if "role" not in session or session["role"] != "Admin":
        flash("Access denied! Admins only.", "danger")
        return redirect('/admin_login')

    parcel = Parcel.query.get(parcel_id)
    if parcel:
        with open('admin_database.txt', 'a') as file:
            # Write parcel data without the status field
            file.write(f"{parcel.parcel_id}, {parcel.student_id}, {parcel.username}, {parcel.student_contact}\n")
        flash('Parcel added to the admin database!', 'success')
    else:
        flash('Parcel not found!', 'danger')
    return redirect('/admin_parcels')

@app.route('/mark_collected/<int:parcel_id>', methods=['POST'])
def mark_collected(parcel_id):
    if "username" not in session or session["role"] != "User":
        flash("Access denied! Students only.", "danger")
        return redirect(url_for('student_login'))

    # Find the parcel by its ID
    parcel = Parcel.query.get_or_404(parcel_id)

    # Check if the parcel belongs to the logged-in student
    if parcel.username == session['username']:
        parcel.collected = True  # Mark the parcel as collected
        db.session.commit()
        flash('Parcel marked as collected!', 'success')
    else:
        flash('You are not authorized to mark this parcel as collected.', 'danger')

    return redirect(url_for('collection_page'))



@app.route('/admin_parcels')
def admin_parcels():
    if "role" not in session or session["role"] != "Admin":
        flash("Access denied! Admins only.", "danger")
        return redirect('/admin_login')

    parcels = Parcel.query.all()
    return render_template('admin_parcels.html', parcels=parcels, role="Admin")


@app.route('/staff_parcels')
def staff_parcels():
    if "role" not in session or session["role"] != "Staff":
        flash("Access denied! Staff only.", "danger")
        return redirect('/staff_login')

    parcels = Parcel.query.all()
    return render_template('view_parcels.html', parcels=parcels, role="Staff")


@app.route('/send_notification/<int:parcel_id>', methods=['POST'])
def send_notification(parcel_id):
    parcel = Parcel.query.get_or_404(parcel_id)
    
    # Sending notification using the username field
    new_notification = Notification(
        username=parcel.username,  
        message="Your parcel is ready for pickup!"
    )
    db.session.add(new_notification)
    db.session.commit()
    flash(f"Notification sent to {parcel.username}!", "success")
    
    # Redirecting back to the dashboard where the parcels are listed
    return redirect(url_for('staff_dashboard'))




# Assuming 'username' is captured from a form
def send_notification():
    username = request.form.get('username')
    message = request.form.get('message')

    user = User.query.filter_by(username=username).first()
    if user:
        new_notification = Notification(username=username, message=message)
        db.session.add(new_notification)
        db.session.commit()
        flash('Notification sent successfully!')
    else:
        flash('User not found!')
    return redirect(url_for('staff_dashboard'))




@app.route('/student_dashboard')
def student_dashboard():
    if "username" not in session:
        flash("Please log in to access this page.", "danger")
        return redirect(url_for('student_login'))
    
    # Fetch parcels for the logged-in student
    parcels = Parcel.query.filter_by(username=session['username']).all()

    # Check if the student has any notifications
    has_notification = Notification.query.filter_by(username=session['username']).count() > 0

    return render_template('user_dashboard.html', parcels=parcels, has_notification=has_notification)

    
@app.route('/view_notifications')
def view_notifications():
    if "username" not in session:
        flash("Please log in to access this page.", "danger")
        return redirect(url_for('student_login'))
    
    # Fetch all notifications for the student
    notifications = Notification.query.filter_by(username=session['username']).all()
    return render_template('view_notifications.html', notifications=notifications)




@app.route('/collection')
def collection_page():
    if "username" not in session or session["role"] != "User":
        flash("Access denied! Students only.", "danger")
        return redirect(url_for('student_login'))

    # Fetch parcels for the logged-in student
    parcels = Parcel.query.filter_by(username=session['username']).all()

    return render_template('collection.html', parcels=parcels)

@app.route('/view_collection')
def view_collection():
    if "role" not in session or session["role"] != "Admin":
        flash("Access denied! Admins only.", "danger")
        return redirect(url_for('admin_login'))

    # Fetch all parcels and group them by username and collection status
    parcels = Parcel.query.all()
    collection_data = []

    for parcel in parcels:
        collection_data.append({
            'username': parcel.username,
            'collected': 'Yes' if parcel.collected else 'No'
        })

    return render_template('view_collection.html', collection_data=collection_data)

@app.route('/generate_pdf_report')
def generate_pdf_report():
    if "role" not in session or session["role"] != "Admin":
        flash("Access denied! Admins only.", "danger")
        return redirect('/admin_login')

    # Fetch data from the file
    parcels = []
    try:
        with open('admin_database.txt', 'r') as file:
            for line in file:
                fields = line.strip().split(', ')
                if len(fields) == 4:
                    parcel_id, user_id, username, user_contact = fields
                    parcels.append([parcel_id, user_id, username, user_contact])
    except FileNotFoundError:
        parcels = []

    # Create a PDF
    response = make_response(generate_pdf(parcels))
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=parcel_report.pdf'
    return response

def generate_pdf(data):
    # Create a PDF document
    buffer = BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()

    # Add a title
    title = Paragraph("Parcel Report", styles['Title'])

    # Create a table
    table_data = [["Parcel ID", "User ID", "Username", "User Contact"]]
    table_data.extend(data)

    table = Table(table_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    # Build the PDF
    elements = [title, table]
    pdf.build(elements)

    # Get the PDF content
    pdf_content = buffer.getvalue()
    buffer.close()
    return pdf_content

    # User feedback submission
@app.route('/submit_feedback', methods=['GET', 'POST'])
def submit_feedback():
    if "username" not in session or session["role"] != "User":
        flash("Please log in as user to submit feedback.", "danger")
        return redirect(url_for('user_login'))

    if request.method == 'POST':
        phone_number = request.form.get('phone_number')
        message = request.form.get('message')
        
        new_feedback = Feedback(
            username=session['username'],
            phone_number=phone_number,
            message=message
        )
        db.session.add(new_feedback)
        db.session.commit()
        flash('Feedback submitted successfully!', 'success')
        return redirect(url_for('student_dashboard'))

    return render_template('feedback_form.html')

# View feedback for staff/courier
@app.route('/view_feedback')
def view_feedback():
    if "role" not in session or session["role"] not in ["Staff", "Courier"]:
        flash("Access denied! Staff or Courier only.", "danger")
        return redirect(url_for('home'))

    feedbacks = Feedback.query.order_by(Feedback.timestamp.desc()).all()
    return render_template('view_feedback.html', feedbacks=feedbacks)

@app.route('/update_parcel/<int:id>', methods=['GET', 'POST'])
def update_parcel(id):
    if 'courier_id' not in session:
        flash('Please login as courier.', 'danger')
        return redirect(url_for('courier_login'))
    
    parcel = Parcel.query.get_or_404(id)
    
    # Verify parcel belongs to logged-in courier
    if parcel.courier_id != session['courier_id']:
        flash('Unauthorized action!', 'danger')
        return redirect(url_for('courier'))

    if request.method == 'POST':
        # Check if new parcel ID exists (excluding current parcel)
        new_parcel_id = request.form['parcel_id']
        if Parcel.query.filter(Parcel.parcel_id == new_parcel_id, Parcel.id != id).first():
            flash('Parcel ID already exists!', 'danger')
            return redirect(url_for('update_parcel', id=id))

        # Update parcel details
        parcel.parcel_id = new_parcel_id
        parcel.student_id = request.form['student_id']
        parcel.username = request.form['username']
        parcel.student_contact = request.form['student_contact']
        
        db.session.commit()
        flash('Parcel updated successfully!', 'success')
        return redirect(url_for('courier'))

    return render_template('edit_parcel.html', parcel=parcel)

@app.route('/delete_parcel/<int:id>', methods=['POST'])
def delete_parcel(id):
    if 'courier_id' not in session:
        flash('Please login as courier.', 'danger')
        return redirect(url_for('courier_login'))
    
    parcel = Parcel.query.get_or_404(id)
    
    if parcel.courier_id != session['courier_id']:
        flash('Unauthorized action!', 'danger')
        return redirect(url_for('courier'))
    
    db.session.delete(parcel)
    db.session.commit()
    flash('Parcel deleted successfully!', 'success')
    return redirect(url_for('courier'))

@app.route('/dashboard')
def dashboard():
    if "username" in session:
        return render_template("dashboard.html", username=session["username"], role=session["role"])
    return redirect(url_for("home"))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)