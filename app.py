from flask import Flask, render_template, request, redirect, url_for
from db import get_db_connection
from sentiment import analyze_sentiment

app = Flask(__name__)

# ==========================
# Login Page
# ==========================
@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
        SELECT * FROM users
        WHERE email=%s AND password=%s
        """

        cursor.execute(query, (email, password))

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            return redirect(url_for('dashboard'))
        else:
            return "Invalid Email or Password"

    return render_template('login.html')


# ==========================
# Dashboard
# ==========================
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


# ==========================
# Add Review
# ==========================
@app.route('/add-review', methods=['GET', 'POST'])
def add_review():

    if request.method == 'POST':

        customer_name = request.form['customer_name']
        rating = request.form['rating']
        review_text = request.form['review_text']

        conn = get_db_connection()
        cursor = conn.cursor()

        # Save review
        review_query = """
        INSERT INTO reviews
        (customer_name, rating, review_text)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            review_query,
            (customer_name, rating, review_text)
        )

        conn.commit()

        # Get inserted review id
        review_id = cursor.lastrowid

        # Perform sentiment analysis
        sentiment = analyze_sentiment(review_text)

        # Save analysis result
        analysis_query = """
        INSERT INTO analysis_results
        (review_id, sentiment)
        VALUES (%s, %s)
        """

        cursor.execute(
            analysis_query,
            (review_id, sentiment)
        )

        conn.commit()

        cursor.close()
        conn.close()

        return "Review Saved & Sentiment Analyzed Successfully"

    return render_template('add_review.html')


# ==========================
# Run Application
# ==========================
if __name__ == '__main__':
    app.run(debug=True)