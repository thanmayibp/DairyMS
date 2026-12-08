-- =====================================
-- DAIRY PRODUCT MANAGEMENT SYSTEM
-- COMPLETE SQL FILE
-- =====================================

-- 1. CREATE DATABASE
CREATE DATABASE dairy_system;
USE dairy_system;

-- =====================================
-- 2. TABLES
-- =====================================

CREATE TABLE Supplier (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(15)
);

CREATE TABLE Batch (
    batch_id INT AUTO_INCREMENT PRIMARY KEY,
    collection_date DATE,
    total_quantity FLOAT
);

CREATE TABLE MilkCollection (
    collection_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_id INT,
    quantity FLOAT NOT NULL,
    date DATE,
    time TIME,
    batch_id INT,
    FOREIGN KEY (supplier_id) REFERENCES Supplier(supplier_id),
    FOREIGN KEY (batch_id) REFERENCES Batch(batch_id)
);

CREATE TABLE Product (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    price FLOAT NOT NULL
);

CREATE TABLE ProductBatch (
    product_batch_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    batch_id INT,
    manufacture_date DATE,
    expiry_date DATE,
    quantity FLOAT,
    FOREIGN KEY (product_id) REFERENCES Product(product_id),
    FOREIGN KEY (batch_id) REFERENCES Batch(batch_id)
);

CREATE TABLE Bill (
    bill_id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE,
    total_amount FLOAT
);

CREATE TABLE BillDetails (
    bill_detail_id INT AUTO_INCREMENT PRIMARY KEY,
    bill_id INT,
    product_id INT,
    quantity INT,
    price FLOAT,
    FOREIGN KEY (bill_id) REFERENCES Bill(bill_id),
    FOREIGN KEY (product_id) REFERENCES Product(product_id)
);

CREATE TABLE Sales (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    product_batch_id INT,
    quantity INT,
    total_price FLOAT,
    date DATE,
    FOREIGN KEY (product_batch_id) REFERENCES ProductBatch(product_batch_id)
);

-- =====================================
-- 3. DATA INSERTION
-- =====================================

-- Suppliers
INSERT INTO Supplier (name, phone) VALUES
('Ramesh', '9876543210'),
('Suresh', '9876501234'),
('Mahesh', '9123456780'),
('Lakshmi', '9988776655'),
('Anita', '9090909090');

-- Products (All Dairy Items)
INSERT INTO Product (product_name, price) VALUES
('Milk Packet', 50),
('Curd', 40),
('Butter', 120),
('Ghee', 600),
('Paneer', 350),
('Cheese', 450),
('Buttermilk', 20),
('Flavored Milk', 30),
('Cream', 200),
('Ice Cream', 60),
('Khoya', 300),
('Lassi', 25);

-- Batches
INSERT INTO Batch (collection_date, total_quantity) VALUES
('2026-05-15', 120),
('2026-05-16', 150),
('2026-05-17', 130),
('2026-05-18', 160);

-- Milk Collection
INSERT INTO MilkCollection (supplier_id, quantity, date, time, batch_id) VALUES
(1, 50, '2026-05-15', '08:00:00', 1),
(2, 40, '2026-05-15', '09:00:00', 1),
(3, 30, '2026-05-15', '10:00:00', 1),
(1, 60, '2026-05-16', '08:30:00', 2),
(4, 50, '2026-05-16', '09:30:00', 2),
(5, 40, '2026-05-16', '10:30:00', 2),
(2, 70, '2026-05-17', '08:00:00', 3),
(3, 60, '2026-05-17', '09:00:00', 3),
(4, 80, '2026-05-18', '08:00:00', 4),
(5, 70, '2026-05-18', '09:00:00', 4);

-- Product Batches
INSERT INTO ProductBatch (product_id, batch_id, manufacture_date, expiry_date, quantity) VALUES
(1, 1, '2026-05-15', '2026-05-17', 100),
(2, 1, '2026-05-15', '2026-05-20', 80),
(3, 2, '2026-05-16', '2026-05-25', 60),
(4, 2, '2026-05-16', '2026-06-10', 50),
(5, 3, '2026-05-17', '2026-05-22', 70),
(6, 3, '2026-05-17', '2026-06-01', 40),
(7, 4, '2026-05-18', '2026-05-19', 90),
(8, 4, '2026-05-18', '2026-05-25', 75);

-- Bills
INSERT INTO Bill (date, total_amount) VALUES
('2026-05-15', 500),
('2026-05-16', 750),
('2026-05-17', 620),
('2026-05-18', 900);

-- Bill Details
INSERT INTO BillDetails (bill_id, product_id, quantity, price) VALUES
(1, 1, 5, 250),
(1, 2, 5, 250),
(2, 3, 3, 360),
(2, 4, 1, 390),
(3, 5, 2, 300),
(3, 6, 1, 320),
(4, 7, 10, 200),
(4, 8, 5, 700);

-- Sales
INSERT INTO Sales (product_batch_id, quantity, total_price, date) VALUES
(1, 10, 500, '2026-05-15'),
(2, 8, 320, '2026-05-15'),
(3, 6, 720, '2026-05-16'),
(4, 5, 3000, '2026-05-16'),
(5, 7, 2450, '2026-05-17'),
(6, 4, 1800, '2026-05-17'),
(7, 9, 180, '2026-05-18'),
(8, 6, 360, '2026-05-18');

-- =====================================
-- 4. TEST QUERIES
-- =====================================

SHOW TABLES;

SELECT * FROM Supplier;
SELECT * FROM Product;
SELECT * FROM Sales;

-- Total Revenue
SELECT SUM(total_price) AS total_revenue FROM Sales;

-- Monthly Sales
SELECT MONTH(date) AS month, SUM(total_price) AS revenue
FROM Sales
GROUP BY MONTH(date);

-- Most Sold Product
SELECT product_id, SUM(quantity) AS total_sold
FROM BillDetails
GROUP BY product_id
ORDER BY total_sold DESC;