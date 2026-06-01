from complaints import detect_complaint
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

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Total Reviews
    cursor.execute("SELECT COUNT(*) AS total FROM reviews")
    total_reviews = cursor.fetchone()['total']

    # Positive Reviews
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM analysis_results
        WHERE sentiment='Positive'
    """)
    positive_reviews = cursor.fetchone()['total']

    # Negative Reviews
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM analysis_results
        WHERE sentiment='Negative'
    """)
    negative_reviews = cursor.fetchone()['total']

    # Neutral Reviews
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM analysis_results
        WHERE sentiment='Neutral'
    """)
    neutral_reviews = cursor.fetchone()['total']
# Complaint Statistics

    cursor.execute("""
    SELECT complaint, COUNT(*) AS count
    FROM analysis_results
    WHERE complaint IS NOT NULL
    GROUP BY complaint
    """)

    complaint_data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'dashboard.html',
        total_reviews=total_reviews,
        positive_reviews=positive_reviews,
        negative_reviews=negative_reviews,
        neutral_reviews=neutral_reviews,
        complaint_data=complaint_data
    )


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
        complaint = detect_complaint(review_text)
        # Save analysis result
        analysis_query = """
        INSERT INTO analysis_results
        (review_id, sentiment, complaint)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            analysis_query,
            (review_id, sentiment, complaint)
        )

        conn.commit()

        cursor.close()
        conn.close()

        return "Review Saved & Sentiment Analyzed Successfully"

    return render_template('add_review.html')

@app.route('/view-reviews')
def view_reviews():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT
        reviews.id,
        reviews.customer_name,
        reviews.rating,
        reviews.review_text,
        analysis_results.sentiment,
        analysis_results.complaint

    FROM reviews

    LEFT JOIN analysis_results
    ON reviews.id = analysis_results.review_id

    ORDER BY reviews.id DESC
    """

    cursor.execute(query)

    reviews = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'view_reviews.html',
        reviews=reviews
    )
# ==========================
# Run Application
# ==========================
if __name__ == '__main__':
    app.run(debug=True)