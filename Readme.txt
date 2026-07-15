Student Management System

What this project is:
A simple app to add, view, edit, delete, and search student records.
It has three parts working together:
1. The webpage the user sees (HTML, CSS, JavaScript)
2. The server that handles requests (Python + Flask)
3. The database that stores the data (MySQL)

Tools used:
Python, Flask, MySQL, HTML, CSS, JavaScript

Files in this project:
app.py           -> the server code, handles all the data requests
seed.py          -> adds 10 sample students to the database (optional)
requirements.txt -> list of Python packages needed
static folder    -> contains the webpage files (index.html, style.css, script.js)

How to set it up and run it:

Step 1: Get the code
Download or clone this project onto your computer.

Step 2: Set up the database
Open MySQL Workbench and run this code to create the database and table:

CREATE DATABASE student_management;
USE student_management;

CREATE TABLE students (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(100)  NOT NULL,
    email       VARCHAR(100)  NOT NULL UNIQUE,
    phone       VARCHAR(15)   NOT NULL,
    course      VARCHAR(50)   NOT NULL,
    enrolled_on DATE          NOT NULL DEFAULT (CURRENT_DATE)
);

Step 3: Add your MySQL password
Open app.py, find the part that says "password: yourpassword" and change it
to your real MySQL password. Do the same in seed.py.

Step 4: Install the required packages
Open a terminal in the project folder and run:
pip install -r requirements.txt

Step 5: Add sample data (optional)
Run this if you want some test students already in the table:
python seed.py

Step 6: Start the server
Run this command:
python app.py

Step 7: Open the app
Go to this address in your browser:
http://localhost:5000

What the app can do (API endpoints):
GET     /api/students            -> get the list of all students
POST    /api/students            -> add a new student
PUT     /api/students/<id>       -> update a student's details
DELETE  /api/students/<id>       -> delete a student
GET     /api/students/search?q=  -> search students by name or course

Important things which i learnt:
- The app checks that the data is valid before saving it, even if the
  webpage already checked it. This keeps bad data out of the database.
- The app is protected against SQL injection, a common way hackers try
  to attack databases.
- Nothing is saved in the browser. Every action goes straight to the
  server and the database.