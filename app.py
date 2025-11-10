from flask import Flask, render_template, request, redirect, session, flash, url_for
import mysql.connector

app = Flask(__name__)
app.secret_key = "your_secret_key"

# -------------------- DATABASE CONNECTION --------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Nanhi",
    database="wifi"
)
cursor = db.cursor(dictionary=True)


# -------------------- HOME --------------------
@app.route('/')
def home():
    return redirect('/login')


# -------------------- STUDENT LOGIN --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email_or_roll = request.form['email']
        password = request.form['password']

        cursor.execute("""
            SELECT * FROM students
            WHERE (email = %s OR roll = %s) AND password = %s
        """, (email_or_roll, email_or_roll, password))
        user = cursor.fetchone()

        if user:
            session['student_id'] = user['student_id']
            session['name'] = user['name']
            flash("✅ Login Successful!")
            return redirect('/user')
        else:
            flash("❌ Invalid Email/Roll or Password!")
    return render_template('login.html')


# -------------------- STUDENT REGISTER --------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll']
        email = request.form['email']
        password = request.form['password']
        phone = request.form['phone']
        course = request.form['course']

        cursor.execute("""
            INSERT INTO students (name, roll, email, password, phone, course)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (name, roll, email, password, phone, course))
        db.commit()

        flash("✅ Registration Successful! Please Login.")
        return redirect('/login')

    return render_template('register.html')


# -------------------- STUDENT DASHBOARD --------------------
@app.route('/user', methods=['GET'])
def user_dashboard():
    if 'student_id' not in session:
        return redirect('/login')

    # Fetch student info
    cursor.execute("SELECT * FROM students WHERE student_id = %s", (session['student_id'],))
    student = cursor.fetchone()

    # Fetch Wi-Fi requests
    cursor.execute("""
        SELECT request_id, wifi_name, status
        FROM wifi_requests
        WHERE student_id = %s
        ORDER BY request_id DESC
    """, (session['student_id'],))
    requests = cursor.fetchall()

    return render_template('user.html', student=student, requests=requests)


# -------------------- STUDENT SUBMIT WIFI REQUEST --------------------
@app.route('/submit_request', methods=['POST'])
def submit_request():
    if 'student_id' not in session:
        return redirect('/login')

    wifi_name = request.form['wifi_name']

    cursor.execute("""
        INSERT INTO wifi_requests (student_id, wifi_name)
        VALUES (%s, %s)
    """, (session['student_id'], wifi_name))
    db.commit()

    flash("📡 Wi-Fi Request Sent Successfully!")
    return redirect('/user')


# -------------------- ADMIN LOGIN --------------------
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Hardcoded admin credentials
        if username == 'admin' and password == 'admin':
            session['admin'] = True
            flash("✅ Welcome, Admin!")
            return redirect('/admin')
        else:
            flash("❌ Invalid Admin Credentials!")

    return render_template('admin-login.html')


# -------------------- ADMIN DASHBOARD --------------------
@app.route('/admin')
def admin_dashboard():
    if 'admin' not in session:
        return redirect('/admin-login')

    cursor.execute("""
        SELECT w.request_id, s.name, s.roll, w.wifi_name, w.status
        FROM wifi_requests w
        JOIN students s ON w.student_id = s.student_id
        ORDER BY w.request_id DESC
    """)
    requests = cursor.fetchall()

    return render_template('admin.html', requests=requests)


# -------------------- ADMIN UPDATE REQUEST STATUS --------------------
@app.route('/update_request/<int:request_id>/<string:new_status>', methods=['GET'])
def update_request(request_id, new_status):
    if 'admin' not in session:
        return redirect('/admin-login')

    cursor.execute("""
        UPDATE wifi_requests
        SET status = %s
        WHERE request_id = %s
    """, (new_status, request_id))
    db.commit()

    flash(f"✅ Request #{request_id} updated to {new_status}")
    return redirect('/admin')


# -------------------- LOGOUT --------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("🚪 Logged out successfully.")
    return redirect('/login')


# -------------------- RUN APP --------------------
if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)
