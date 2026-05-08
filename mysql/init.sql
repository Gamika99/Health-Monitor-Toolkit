-- Create tables for ride sharing application
USE ride_sharing;

CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rides (
    ride_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    driver_name VARCHAR(100),
    pickup_location VARCHAR(255),
    dropoff_location VARCHAR(255),
    distance_km DECIMAL(5,2),
    fare DECIMAL(10,2),
    status ENUM('requested', 'in_progress', 'completed', 'cancelled'),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    ride_id INT,
    amount DECIMAL(10,2),
    payment_method ENUM('cash', 'card', 'wallet'),
    payment_status ENUM('pending', 'completed', 'failed'),
    transaction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ride_id (ride_id),
    INDEX idx_payment_status (payment_status),
    FOREIGN KEY (ride_id) REFERENCES rides(ride_id)
);

-- Insert sample data
INSERT INTO users (username, email) VALUES 
('john_doe', 'john@example.com'),
('jane_smith', 'jane@example.com'),
('bob_wilson', 'bob@example.com');

INSERT INTO rides (user_id, driver_name, pickup_location, dropoff_location, distance_km, fare, status) VALUES
(1, 'Driver A', 'Colombo 1', 'Colombo 5', 5.5, 350.00, 'completed'),
(1, 'Driver B', 'Colombo 3', 'Colombo 7', 8.2, 520.00, 'in_progress'),
(2, 'Driver C', 'Colombo 2', 'Colombo 8', 12.0, 750.00, 'completed'),
(3, 'Driver A', 'Colombo 4', 'Colombo 1', 6.8, 430.00, 'requested');

INSERT INTO payments (ride_id, amount, payment_method, payment_status) VALUES
(1, 350.00, 'card', 'completed'),
(2, 520.00, 'wallet', 'pending'),
(3, 750.00, 'cash', 'completed');
EOF