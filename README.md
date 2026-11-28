# Order Management REST API

A RESTful Order Management API built using **Python, Flask, and MySQL**, with interactive API documentation using **Swagger/OpenAPI**.

This project demonstrates backend API development, database integration, CRUD operations, input validation, error handling, database connection pooling, and API documentation.

## Project Overview

The Order Management REST API allows users to create, retrieve, update, partially update, and delete customer orders through HTTP requests.

Order information is stored persistently in a MySQL database.

## Technologies Used

- **Python** – Backend programming
- **Flask** – REST API development
- **MySQL 8.4** – Relational database
- **MySQL Connector/Python** – Database connectivity
- **Swagger/OpenAPI 3.0** – API documentation
- **python-dotenv** – Environment variable management
- **Git and GitHub** – Version control

## Features

- Create new orders
- Retrieve all orders
- Retrieve an individual order
- Update an existing order
- Partially update an order
- Delete an order
- MySQL database integration
- Connection pooling
- Input validation
- Centralized API error handling
- Environment-based database configuration
- Interactive Swagger documentation

## Project Structure

```text
api-management-lab/
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── requirements.txt
│   └── test_connection.py
├── swagger/
│   ├── index.html
│   └── openapi.yaml
├── docs/
├── postman/
└── .gitignore
```

## API Endpoints

Base URL: `http://127.0.0.1:5002`

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/orders` | Retrieve all orders |
| GET | `/orders/{order_id}` | Retrieve an individual order |
| POST | `/orders` | Create a new order |
| PUT | `/orders/{order_id}` | Replace an existing order |
| PATCH | `/orders/{order_id}` | Partially update an order |
| DELETE | `/orders/{order_id}` | Delete an order |

## Order Data Example

```json
{
  "customer": "John Smith",
  "product": "Laptop",
  "amount": 75000,
  "status": "Created"
}
```

## Database Design

The project uses a MySQL database named `order_management`.

The `orders` table contains:

| Column | Data Type | Description |
|---|---|---|
| order_id | INT | Auto-increment primary key |
| customer | VARCHAR(100) | Customer name |
| product | VARCHAR(100) | Product name |
| amount | DECIMAL(10,2) | Order amount |
| status | VARCHAR(30) | Order status |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Bisonstorm/order-management-rest-api.git
cd order-management-rest-api
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure environment variables

Create a `.env` file inside the `backend` directory.

Add your own MySQL configuration:

```env
DB_HOST=localhost
DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_NAME=order_management
DB_PORT=3306
```

Do not upload your `.env` file or database credentials to GitHub.

### 5. Start the Flask application

```bash
cd backend
python3 app.py
```

The API should be available at:

`http://127.0.0.1:5002`

## API Documentation

The project includes an OpenAPI specification and a Swagger UI interface.

To view the interactive documentation, run the Swagger static server from the project root:

```bash
python3 -m http.server 8000 --directory swagger
```

Open:

`http://127.0.0.1:8000`

## Error Handling

The API handles common HTTP errors, including:

- `400 Bad Request` – Invalid input or missing required fields
- `404 Not Found` – Requested order does not exist
- `500 Internal Server Error` – Unexpected server-side error

## Future Improvements

- Postman collection for automated API testing
- Authentication and authorization
- Automated unit and integration tests
- API deployment to a cloud platform
- API gateway integration

## Author

**Abhishek Chakravorty**

GitHub: [Bisonstorm](https://github.com/Bisonstorm)

---

*This project was developed as a hands-on backend API development and integration learning project.*