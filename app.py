from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename 
import os

# --- APP CONFIGURATION ---
app = Flask(__name__)
# Configure secret key for session management and flashing messages
app.config['SECRET_KEY'] = 'your_strong_secret_key_here' 
# Configure SQLite database file
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///digital_card.db' 
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Add a configuration for allowed file extensions and photo folder
UPLOAD_FOLDER = 'static/photos'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- DATABASE MODEL ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    unique_url = db.Column(db.String(80), unique=True, nullable=False) 
    
    # Profile Data
    name = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    linkedin = db.Column(db.String(200))
    photo_filename = db.Column(db.String(200))
    
    # Login Credentials
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.unique_url}>'

# --- HELPER FUNCTION ---
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- APPLICATION ROUTES ---

@app.route('/')
def index():
    """Temporary index page."""
    return redirect(url_for('onboarding'))

@app.route('/onboarding', methods=['GET', 'POST'])
def onboarding():
    if request.method == 'POST':
        # 1. Get data from the form
        unique_url = request.form.get('unique_url')
        name = request.form.get('name')
        title = request.form.get('title')
        phone = request.form.get('phone')
        email = request.form.get('email')
        linkedin = request.form.get('linkedin')
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(unique_url=unique_url).first():
            flash('This unique URL has already been claimed. Please check your card.', 'danger')
            return redirect(url_for('onboarding'))

        # 3. Handle Photo Upload
        photo_filename = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{unique_url}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                photo_filename = filename
            elif file.filename != '':
                flash('Invalid file type for photo.', 'danger')
                return redirect(url_for('onboarding'))

        # 4. Create and Save the New User
        new_user = User(
            unique_url=unique_url,
            name=name,
            title=title,
            phone=phone,
            email=email,
            linkedin=linkedin,
            photo_filename=photo_filename,
            username=username,
        )
        new_user.set_password(password)

        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Profile successfully created! You can now view your digital card.', 'success')
            return redirect(url_for('profile_view', unique_url=unique_url))
        except Exception as e:
            db.session.rollback()
            print(f"Database error: {e}") 
            flash('An error occurred during profile creation.', 'danger')
            return redirect(url_for('onboarding'))

    return render_template('onboarding.html')

@app.route('/<unique_url>')
def profile_view(unique_url):
    """Route for public profile viewing."""
    # This will be implemented in Step 4
    # The current code will look up the user, but the template is missing.
    user = User.query.filter_by(unique_url=unique_url).first_or_404()
    return "Profile view template is missing. Proceed to Step 4!"


# --- RUN THE APP ---
if __name__ == '__main__':
    # Initialize the database and ensure folders exist when running the app
    with app.app_context():
        db.create_all()
        
    if not os.path.exists('static/photos'):
        os.makedirs('static/photos')
        
    app.run(host='0.0.0.0', port=5000, debug=True)