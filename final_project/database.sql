CREATE DATABASE IF NOT EXISTS clothing_store;
USE clothing_store;

CREATE TABLE IF NOT EXISTS users (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50) UNIQUE NOT NULL,
    password    VARCHAR(255) NOT NULL,
    full_name   VARCHAR(100) NOT NULL,
    phone       VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS products (
    product_id   INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    size         VARCHAR(10),
    price        DECIMAL(10,2) NOT NULL,
    stock        INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS orders (
    order_id     INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    product_id   INT NOT NULL,
    quantity     INT NOT NULL,
    order_date   DATETIME DEFAULT CURRENT_TIMESTAMP,
    status       ENUM('PLACED','CANCELLED') DEFAULT 'PLACED',
    FOREIGN KEY (user_id)    REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

INSERT INTO products (name, size, price, stock) VALUES
('Classic White T-Shirt', 'M', 19.99, 50),
('Denim Jacket',         'L', 79.99, 20),
('Black Hoodie',         'M', 49.99, 30),
('Slim Fit Jeans',       '32', 59.99, 25),
('Summer Dress',         'S', 39.99, 15);

INSERT INTO users (username, password, full_name, phone) VALUES
('demo', '123', 'demo user', '914-533-1234');