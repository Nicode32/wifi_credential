from flask import Flask, render_template, request, redirect, session, flash, url_for
import mysql.connector

app = Flask(__name__)
app.secret_key = "your_secret_key"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Nanhi",
    database="wifi"
)
cursor = db.cursor(dictionary=True)


@app.route('/')
def home():
    return redirect('/login')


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
            return redirect('/user')
        else:
            flash("❌ Invalid Email/Roll or Password!")
    return render_template('login.html')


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


@app.route('/user', methods=['GET'])
def user_dashboard():
    if 'student_id' not in session:
        return redirect('/login')

    # Student details
    cursor.execute("SELECT * FROM students WHERE student_id = %s", (session['student_id'],))
    student = cursor.fetchone()

    # ✅ Wi-Fi requests ko refresh karke lana
    cursor.execute("""
        SELECT wifi_name, status 
        FROM wifi_requests
        WHERE student_id = %s
        ORDER BY request_id DESC
    """, (session['student_id'],))
    requests = cursor.fetchall()

    return render_template('user.html', student=student, requests=requests)

    return render_template('user.html', student=student, requests=requests)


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

    flash("✅ Request Sent!")
    return redirect('/user')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


if __name__ == '__main__':
    app.run(debug=True)
