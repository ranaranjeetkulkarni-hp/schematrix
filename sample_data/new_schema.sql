
CREATE TABLE departments (
    department_id INT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL
);

CREATE TABLE employees (
    employee_id INT PRIMARY KEY,
    employee_name VARCHAR(200) NOT NULL,
    salary DECIMAL(12,2),
    department_id INT,
    phone VARCHAR(20),
    FOREIGN KEY (department_id)
        REFERENCES departments(department_id)
);

CREATE TABLE projects (
    project_id INT PRIMARY KEY,
    project_name VARCHAR(150),
    employee_id INT REFERENCES employees(employee_id)
);

CREATE TABLE attendance (
    attendance_id INT PRIMARY KEY,
    employee_id INT REFERENCES employees(employee_id),
    attendance_date DATE
);

CREATE VIEW employee_directory AS
SELECT employee_id, employee_name, phone
FROM employees;

