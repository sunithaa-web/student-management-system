"""
Student Management System - Main Flask Application
A modern, full-featured student management portal
"""
import os
import csv
import io
from datetime import datetime
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, jsonify, send_file, abort, session)
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Admin, Student

# ─── App Configuration ────────────────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = 'sms-secret-key-change-in-production-2024'

# Use absolute path for SQLite so the database dir is always found
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_DB_DIR = os.path.join(_BASE_DIR, 'database')
os.makedirs(_DB_DIR, exist_ok=True)  # ensure dir exists before SQLAlchemy connects
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(_DB_DIR, "students.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'images', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB max upload
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# ─── Extensions ───────────────────────────────────────────────────────────────
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access the portal.'
login_manager.login_message_category = 'warning'

# ─── Helpers ──────────────────────────────────────────────────────────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_photo(file):
    """Save uploaded photo and return filename"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Prepend timestamp to avoid collisions
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S%f')
        filename = f"{timestamp}_{filename}"
        upload_dir = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
        os.makedirs(upload_dir, exist_ok=True)
        file.save(os.path.join(upload_dir, filename))
        return filename
    return None


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


# ─── Context Processor ────────────────────────────────────────────────────────
@app.context_processor
def inject_stats():
    """Inject global stats into all templates"""
    if current_user.is_authenticated:
        total = Student.query.count()
        male = Student.query.filter_by(gender='Male').count()
        female = Student.query.filter_by(gender='Female').count()
        departments = db.session.query(Student.department).distinct().count()
        return dict(
            g_total=total,
            g_male=male,
            g_female=female,
            g_departments=departments
        )
    return dict(g_total=0, g_male=0, g_female=0, g_departments=0)


# ─── Auth Routes ──────────────────────────────────────────────────────────────
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))
        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            login_user(admin, remember=remember)
            flash(f'Welcome back, {admin.username}! 👋', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        flash('Invalid username or password. Please try again.', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))


# ─── Dashboard ────────────────────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    total_students = Student.query.count()
    male_students = Student.query.filter_by(gender='Male').count()
    female_students = Student.query.filter_by(gender='Female').count()
    departments = db.session.query(Student.department).distinct().count()
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    active_students = Student.query.filter_by(status='Active').count()
    # Department breakdown
    dept_data = db.session.query(
        Student.department,
        db.func.count(Student.id).label('count')
    ).group_by(Student.department).all()
    return render_template(
        'dashboard.html',
        total_students=total_students,
        male_students=male_students,
        female_students=female_students,
        departments=departments,
        recent_students=recent_students,
        active_students=active_students,
        dept_data=dept_data
    )


# ─── Students List ────────────────────────────────────────────────────────────
@app.route('/students')
@login_required
def students():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    sort_by = request.args.get('sort', 'name')
    order = request.args.get('order', 'asc')
    dept_filter = request.args.get('dept', '')
    year_filter = request.args.get('year', '')

    query = Student.query

    if dept_filter:
        query = query.filter_by(department=dept_filter)
    if year_filter:
        query = query.filter_by(year=year_filter)

    sort_col = getattr(Student, sort_by, Student.name)
    if order == 'desc':
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    all_departments = db.session.query(Student.department).distinct().all()
    all_years = db.session.query(Student.year).distinct().all()

    return render_template(
        'students.html',
        students=pagination.items,
        pagination=pagination,
        sort_by=sort_by,
        order=order,
        dept_filter=dept_filter,
        year_filter=year_filter,
        all_departments=[d[0] for d in all_departments],
        all_years=[y[0] for y in all_years]
    )


# ─── Add Student ──────────────────────────────────────────────────────────────
@app.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        # Duplicate check
        roll = request.form.get('roll_number', '').strip()
        reg = request.form.get('registration_number', '').strip()
        email = request.form.get('email', '').strip()

        if Student.query.filter_by(roll_number=roll).first():
            flash(f'Roll number {roll} already exists!', 'danger')
            return render_template('add_student.html', form_data=request.form)
        if Student.query.filter_by(registration_number=reg).first():
            flash(f'Registration number {reg} already exists!', 'danger')
            return render_template('add_student.html', form_data=request.form)
        if Student.query.filter_by(email=email).first():
            flash(f'Email {email} already registered!', 'danger')
            return render_template('add_student.html', form_data=request.form)

        # Handle photo upload
        photo_filename = None
        if 'photo' in request.files:
            photo_filename = save_photo(request.files['photo'])

        # Parse DOB
        dob_str = request.form.get('dob', '')
        dob = None
        if dob_str:
            try:
                dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid Date of Birth format.', 'danger')
                return render_template('add_student.html', form_data=request.form)

        student = Student(
            name=request.form.get('name', '').strip(),
            roll_number=roll,
            registration_number=reg,
            gender=request.form.get('gender'),
            dob=dob,
            age=request.form.get('age', type=int),
            department=request.form.get('department', '').strip(),
            year=request.form.get('year'),
            semester=request.form.get('semester'),
            email=email,
            phone=request.form.get('phone', '').strip(),
            address=request.form.get('address', '').strip(),
            guardian_name=request.form.get('guardian_name', '').strip(),
            guardian_phone=request.form.get('guardian_phone', '').strip(),
            blood_group=request.form.get('blood_group'),
            photo=photo_filename,
            status=request.form.get('status', 'Active')
        )
        try:
            db.session.add(student)
            db.session.commit()
            flash(f'Student {student.name} added successfully! 🎉', 'success')
            return redirect(url_for('students'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding student: {str(e)}', 'danger')

    return render_template('add_student.html', form_data={})


# ─── Student Details ──────────────────────────────────────────────────────────
@app.route('/students/<int:student_id>')
@login_required
def student_details(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template('student_details.html', student=student)


# ─── Edit Student ─────────────────────────────────────────────────────────────
@app.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        roll = request.form.get('roll_number', '').strip()
        reg = request.form.get('registration_number', '').strip()
        email = request.form.get('email', '').strip()

        # Check duplicates excluding current student
        if Student.query.filter(Student.roll_number == roll, Student.id != student_id).first():
            flash(f'Roll number {roll} already taken!', 'danger')
            return render_template('edit_student.html', student=student)
        if Student.query.filter(Student.registration_number == reg, Student.id != student_id).first():
            flash(f'Registration number {reg} already taken!', 'danger')
            return render_template('edit_student.html', student=student)
        if Student.query.filter(Student.email == email, Student.id != student_id).first():
            flash(f'Email {email} already in use!', 'danger')
            return render_template('edit_student.html', student=student)

        # Handle photo
        if 'photo' in request.files and request.files['photo'].filename:
            new_photo = save_photo(request.files['photo'])
            if new_photo:
                student.photo = new_photo

        dob_str = request.form.get('dob', '')
        dob = None
        if dob_str:
            try:
                dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid Date of Birth format.', 'danger')
                return render_template('edit_student.html', student=student)

        student.name = request.form.get('name', '').strip()
        student.roll_number = roll
        student.registration_number = reg
        student.gender = request.form.get('gender')
        student.dob = dob
        student.age = request.form.get('age', type=int)
        student.department = request.form.get('department', '').strip()
        student.year = request.form.get('year')
        student.semester = request.form.get('semester')
        student.email = email
        student.phone = request.form.get('phone', '').strip()
        student.address = request.form.get('address', '').strip()
        student.guardian_name = request.form.get('guardian_name', '').strip()
        student.guardian_phone = request.form.get('guardian_phone', '').strip()
        student.blood_group = request.form.get('blood_group')
        student.status = request.form.get('status', 'Active')
        student.updated_at = datetime.utcnow()

        try:
            db.session.commit()
            flash(f'Student {student.name} updated successfully! ✅', 'success')
            return redirect(url_for('student_details', student_id=student.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating student: {str(e)}', 'danger')

    return render_template('edit_student.html', student=student)


# ─── Delete Student ───────────────────────────────────────────────────────────
@app.route('/students/<int:student_id>/delete', methods=['POST'])
@login_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    name = student.name
    try:
        db.session.delete(student)
        db.session.commit()
        flash(f'Student {name} deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting student: {str(e)}', 'danger')
    return redirect(url_for('students'))


# ─── Search ───────────────────────────────────────────────────────────────────
@app.route('/search')
@login_required
def search():
    q = request.args.get('q', '').strip()
    results = []
    if q:
        like = f'%{q}%'
        results = Student.query.filter(
            db.or_(
                Student.name.ilike(like),
                Student.roll_number.ilike(like),
                Student.department.ilike(like),
                Student.semester.ilike(like),
                Student.phone.ilike(like),
                Student.email.ilike(like)
            )
        ).all()
    return render_template('search.html', results=results, query=q)


@app.route('/api/search')
@login_required
def api_search():
    """JSON endpoint for live search suggestions"""
    q = request.args.get('q', '').strip()
    if not q or len(q) < 2:
        return jsonify([])
    like = f'%{q}%'
    students = Student.query.filter(
        db.or_(
            Student.name.ilike(like),
            Student.roll_number.ilike(like),
            Student.department.ilike(like)
        )
    ).limit(8).all()
    return jsonify([{'id': s.id, 'name': s.name, 'roll': s.roll_number, 'dept': s.department} for s in students])


# ─── Export CSV ───────────────────────────────────────────────────────────────
@app.route('/export/csv')
@login_required
def export_csv():
    students = Student.query.order_by(Student.name).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'ID', 'Name', 'Roll Number', 'Registration No', 'Gender', 'DOB', 'Age',
        'Department', 'Year', 'Semester', 'Email', 'Phone', 'Address',
        'Guardian Name', 'Guardian Phone', 'Blood Group', 'Status', 'Created At'
    ])
    for s in students:
        writer.writerow([
            s.id, s.name, s.roll_number, s.registration_number, s.gender,
            s.dob, s.age, s.department, s.year, s.semester, s.email, s.phone,
            s.address, s.guardian_name, s.guardian_phone, s.blood_group,
            s.status, s.created_at
        ])
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'students_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )


# ─── API: Toggle Status ───────────────────────────────────────────────────────
@app.route('/api/students/<int:student_id>/toggle-status', methods=['POST'])
@login_required
def toggle_status(student_id):
    student = Student.query.get_or_404(student_id)
    student.status = 'Inactive' if student.status == 'Active' else 'Active'
    db.session.commit()
    return jsonify({'status': student.status})


# ─── 404 Handler ──────────────────────────────────────────────────────────────
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    db.session.rollback()
    return render_template('404.html', error_code=500, message='Internal Server Error'), 500


# ─── App Initialization ───────────────────────────────────────────────────────
def init_db():
    """Initialize the database and create default admin"""
    # Ensure upload folder exists
    upload_dir = os.path.join(_BASE_DIR, 'static', 'images', 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    with app.app_context():
        db.create_all()
        # Create default admin if none exists
        if not Admin.query.first():
            admin = Admin(username='admin', email='admin@sms.edu')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('[OK] Default admin created: username=admin, password=admin123')


if __name__ == '__main__':
    init_db()
    print('[*] Student Management System running at http://127.0.0.1:5000')
    app.run(debug=True, host='0.0.0.0', port=5000)
