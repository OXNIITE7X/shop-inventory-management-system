# Shop Inventory Management System

A Django-based Shop Inventory Management System designed to manage products, categories, stock movements, sales transactions, and business reports.

The application provides a web-based interface and a RESTful API, using MySQL for data storage. It implements role-based access control to distinguish between Managers and Cashiers, ensuring that users can only perform operations permitted by their roles.

---

## Table of Contents

1. Project Overview
2. Features
3. Technologies Used
4. Project Structure
5. Installation and Setup
6. Environment Configuration
7. Database Configuration
8. User Roles and Permissions
9. API Documentation
10. Authentication
11. Example API Requests
12. Running the Application
13. Running Tests
14. Postman Collection
15. Future Improvements

---

## 1. Project Overview

The Shop Inventory Management System provides a centralized platform for managing shop operations.

It allows authorized users to manage products, monitor inventory levels, record stock movements, process sales, and generate business reports.

The system also provides a REST API that allows external applications and API clients to interact with its functionality.

---

## 2. Features

### Authentication and User Management
- User login and logout.
- Role-based access control.
- Manager and Cashier user groups.
- JWT authentication for API access.
- Restricted access to management operations.

### Inventory Management
- Create and manage product categories.
- Add, view, and update products.
- Search and filter products.
- Monitor product quantities.
- Set product reorder levels.
- Identify low-stock products.
- Archive and restore products.
- Prevent deletion of products with existing sales or stock history.

### Stock Management
- Receive new stock.
- Adjust existing stock quantities.
- Record stock movements.
- Track stock changes and their reasons.
- Maintain stock history for accountability.

### Sales Management
- Record product sales.
- Automatically reduce stock after successful sales.
- Prevent sales that exceed available stock.
- Cancel completed sales.
- Restore stock after a sale is cancelled.
- Preserve historical sale prices.

### Reports and Dashboard
- Manager dashboard.
- Total sales and revenue.
- Daily sales and revenue.
- Weekly sales and revenue.
- Cancelled sales count.
- Best-selling product.
- Current inventory value.
- Low-stock product monitoring.

### REST API
- JWT authentication.
- Product management endpoints.
- Stock management endpoints.
- Stock movement history.
- Sales management endpoints.
- Sales cancellation.
- Business reports.
- Role-based API permissions.

---

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Django | Backend web framework |
| Django REST Framework | REST API development |
| MySQL | Relational database |
| Simple JWT | JWT authentication |
| HTML | Web page structure |
| CSS | Styling |
| Bootstrap | Frontend presentation |
| pytest | Automated testing |
| Postman | API testing |
| Git and GitHub | Version control |

---

## 4. Project Structure

```text
Shop_inventory/
│
├── accounts/
│   ├── migrations/
│   ├── management/
│   ├── templates/
│   ├── permissions.py
│   ├── roles.py
│   ├── mixins.py
│   ├── urls.py
│   └── views.py
│
├── inventory/
│   ├── migrations/
│   ├── api/
│   ├── templates/
│   ├── models.py
│   ├── services.py
│   ├── views.py
│   ├── forms.py
│   └── urls.py
│
├── sales/
│   ├── migrations/
│   ├── api/
│   ├── models.py
│   ├── services.py
│   ├── views.py
│   └── urls.py
│
├── reports/
│   ├── migrations/
│   ├── api/
│   ├── queries.py
│   ├── views.py
│   └── urls.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── templates/
│   └── base.html
│
├── postman/
│   └── shop_inventory.postman_collection.json
│
├── manage.py
├── requirements.txt
├── Pipfile
├── Pipfile.lock
├── .env.example
├── .gitignore
└── README.md
```

---

## 5. Installation and Setup

### Requirements

Before installing the project, ensure you have:

- Python 3.13 or a compatible supported version.
- MySQL 8.0 or later.
- Git.
- MySQL Workbench (optional).
- Postman (optional, for API testing).

### Step 1: Clone the Repository

```bash
git clone https://github.com/OXNIITE7X/shop-inventory-management-system.git
```

Navigate into the project directory:

```bash
cd Shop_inventory
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure the Database

Create the MySQL database:

```sql
CREATE DATABASE inventory CHARACTER SET utf8mb4;
```

Create a database user:

```sql
CREATE USER 'inventory_user'@'localhost'
IDENTIFIED BY 'your-password';
```

Grant the user access to the database:

```sql
GRANT ALL PRIVILEGES ON inventory.*
TO 'inventory_user'@'localhost';
```

If running automated tests with a separate test database, grant the required permissions:

```sql
GRANT ALL PRIVILEGES ON test_inventory.*
TO 'inventory_user'@'localhost';
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Example database configuration:

```env
DB_NAME=inventory
DB_USER=inventory_user
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306
```

Add any other environment variables required by the Django settings.

**Important:** Never upload your actual `.env` file, database password, or Django secret key to GitHub.

### Step 6: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 7: Set Up User Roles

```bash
python manage.py setup_roles
```

This creates the Manager and Cashier groups used for role-based access control.

### Step 8: Create an Administrator Account

```bash
python manage.py createsuperuser
```

### Step 9: Start the Development Server

```bash
python manage.py runserver
```

The application will be available at:

http://127.0.0.1:8000/

Django administration:

http://127.0.0.1:8000/admin/

---

## 6. Environment Configuration

The application uses environment variables to manage sensitive configuration.

The `.env.example` file provides a template for configuring the application.

Example:

```env
DB_NAME=inventory
DB_USER=inventory_user
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306
```

The actual `.env` file should remain private and must not be committed to version control.

---

## 7. User Roles and Permissions

The application supports two primary user roles.

### Manager

Managers have administrative access to the system.

They can:

- View and manage products.
- Create new products.
- Update product information.
- Receive and adjust stock.
- Archive and restore products.
- View stock movement history.
- Record sales.
- View sales records.
- Cancel sales.
- Access business reports.
- Manage system operations.

### Cashier

Cashiers have restricted access focused on sales operations.

They can:

- View products.
- View product details.
- View stock movement history.
- Record sales.
- View sales records.

They cannot:

- Create products.
- Update products.
- Receive or adjust stock.
- Archive or restore products.
- Delete products.
- Cancel sales.
- Access management reports.

---

## 8. API Documentation

The REST API is built using Django REST Framework.

### Base URL

```text
http://127.0.0.1:8000/api/
```

All API endpoints use trailing slashes.

### Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/token/` | Obtain JWT access and refresh tokens |
| POST | `/api/token/refresh/` | Refresh an expired access token |

### Product Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/products/` | List products | Manager, Cashier |
| POST | `/api/products/` | Create a product | Manager |
| GET | `/api/products/{id}/` | Retrieve product details | Manager, Cashier |
| PUT | `/api/products/{id}/` | Update a product | Manager |
| PATCH | `/api/products/{id}/` | Partially update a product | Manager |
| DELETE | `/api/products/{id}/` | Delete a product | Manager |
| POST | `/api/products/{id}/archive/` | Archive a product | Manager |
| POST | `/api/products/{id}/restore/` | Restore a product | Manager |
| POST | `/api/products/{id}/receive/` | Receive additional stock | Manager |
| POST | `/api/products/{id}/adjust/` | Adjust stock quantity | Manager |
| GET | `/api/products/{id}/movements/` | View product stock movements | Manager, Cashier |

### Sales Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/sales/` | List sales | Manager, Cashier |
| POST | `/api/sales/` | Record a sale | Manager, Cashier |
| GET | `/api/sales/{id}/` | Retrieve sale details | Manager, Cashier |
| POST | `/api/sales/{id}/cancel/` | Cancel a sale | Manager |

Sales listing supports filtering using:

- `status`
- `search`
- `date`

Example:

```text
/api/sales/?status=completed
/api/sales/?search=Rice
/api/sales/?date=2026-12-03
```

The exact status values depend on the choices defined in the Sale model.

### Reports Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/reports/summary/` | Retrieve business report summary | Manager |

The report summary includes:

- Stock value.
- Low-stock products.
- Today's sales count.
- Today's revenue.
- Total sales count.
- Total revenue.
- Cancelled sales count.
- Weekly sales count.
- Weekly revenue.
- Best-selling product.

---

## 9. Authentication

The API uses JSON Web Token (JWT) authentication through Django REST Framework Simple JWT.

### Obtain an Access Token

Send a POST request to:

```text
/api/token/
```

Example request body:

```json
{
    "username": "your-username",
    "password": "your-password"
}
```

A successful login returns an access token and a refresh token.

### Use the Access Token

For protected endpoints, include the access token in the request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### Refresh an Access Token

Send a POST request to:

```text
/api/token/refresh/
```

Example request body:

```json
{
    "refresh": "YOUR_REFRESH_TOKEN"
}
```

The endpoint returns a new access token.

---

## 10. Example API Requests

### Create a Product

```http
POST /api/products/
```

Example JSON:

```json
{
    "name": "Rice",
    "category": 1,
    "unit_price": "12.50",
    "quantity": 10,
    "reorder_level": 5
}
```

### Update Product Price

```http
PATCH /api/products/1/
```

Example JSON:

```json
{
    "unit_price": "13.00"
}
```

### Receive Stock

```http
POST /api/products/1/receive/
```

Example JSON:

```json
{
    "quantity": 5,
    "note": "New stock received"
}
```

### Adjust Stock

```http
POST /api/products/1/adjust/
```

Example JSON:

```json
{
    "new_quantity": 14,
    "reason": "Physical stock count",
    "note": "Monthly stock adjustment"
}
```

### Record a Sale

```http
POST /api/sales/
```

Example JSON:

```json
{
    "product": 1,
    "quantity": 2
}
```

### Cancel a Sale

```http
POST /api/sales/1/cancel/
```

### Retrieve Business Reports

```http
GET /api/reports/summary/
```

All protected requests must include a valid access token.

---

## 11. Running Tests

The project includes automated testing support using pytest.

Run the test suite with:

```bash
pytest
```

Alternatively, Django's test runner can be used:

```bash
python manage.py test
```

The tests should be run after configuring the required database settings and test database permissions.

---

## 12. Postman Collection

A Postman collection is included in the project for API testing.

Location:

```text
postman/shop_inventory.postman_collection.json
```

Import the collection into Postman to access the available API requests.

Configure the collection variables before making requests.

Important variables include:

- `baseUrl`
- `managerUsername`
- `managerPassword`
- `cashierUsername`
- `cashierPassword`
- `categoryId`
- `managerToken`
- `cashierToken`
- `productId`
- `saleId`

The collection supports testing authentication, inventory operations, sales, and reports.

Do not share real passwords or access tokens.