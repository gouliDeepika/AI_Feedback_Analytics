
USE feedback_analytics;

-- Admin Users
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- Customer Reviews
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100),
    rating INT,
    review_text TEXT,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analysis Results
CREATE TABLE analysis_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    review_id INT,
    sentiment VARCHAR(20),
    topic VARCHAR(100),
    complaint VARCHAR(100),

    FOREIGN KEY (review_id)
    REFERENCES reviews(id)
    ON DELETE CASCADE
);

INSERT INTO users(username,email,password)
VALUES(
'admin',
'admin@gmail.com',
'admin123'
);