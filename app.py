from flask import Flask, render_template, request, redirect, url_for
import psycopg2

app = Flask(__name__)

# Database connection
conn = psycopg2.connect(
    host="localhost",
    database="pythonflask",
    user="postgres",
    password="0346",
    port="5432"
)

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    cur = conn.cursor()

    query = "SELECT * FROM users WHERE username=%s AND password=%s"
    cur.execute(query, (username, password))

    user = cur.fetchone()

    if user:
        return "Login Successful ✅"
    else:
        return "Invalid Username or Password ❌"

if __name__ == '__main__':
    app.run(debug=True)