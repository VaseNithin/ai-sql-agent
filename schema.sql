-- Sample schema for the AI SQL Agent demo.
-- MySQL:      run inside MySQL Workbench or the mysql CLI.
-- PostgreSQL: replace AUTO_INCREMENT with SERIAL as noted below.

CREATE DATABASE ai_agent_db;

USE ai_agent_db;  -- (PostgreSQL: connect with \c ai_agent_db instead)

CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,  -- PostgreSQL: id SERIAL PRIMARY KEY
    name VARCHAR(100),
    email VARCHAR(100),
    password VARCHAR(100),
    city VARCHAR(100),
    aadhaar VARCHAR(12)
);

INSERT INTO users (name, email, password, city, aadhaar) VALUES
('nithin', 'nithin@gmail.com', 'demo123', 'hyderabad', '123412341234'),
('ram',    'ram@gmail.com',    'demo456', 'banglore',  '567856785678'),
('hari',   'man@gmail.com',    'demo789', 'anantapur', '901290129012'),
('rahul',  'rahul@gmail.com',  'demo321', 'delhi',     '345634563456'),
('arjun',  'arjun@gmail.com',  'demo654', 'mysore',    '789078907890');