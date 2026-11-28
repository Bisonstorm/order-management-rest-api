
from flask import Flask, jsonify, request
from flask_cors import CORS
from database import get_db_connection

app = Flask(__name__)

# Standard API error response
def error_response(message, status_code):
    return jsonify({
        "success": False,
        "error": message
    }), status_code


# Standard API success response
def success_response(data, status_code=200):
    return jsonify({
        "success": True,
        "data": data
    }),

CORS(app, resources={
    r"/*": {
        "origins": [
            "http://127.0.0.1:8000",
            "http://localhost:8000"
        ]
    }
})

# 3. GLOBAL ERROR HANDLER — ADD YOUR NEW CODE HERE
@app.errorhandler(500)
def handle_internal_server_error(error):
    app.logger.exception("Internal server error")

    return jsonify({
        "success": False,
        "error": "An unexpected server error occurred"
    }), 500

# Validate incoming order data
def validate_order(data):

    if not data:
        return "Request body is required"

    required_fields = ["customer", "product", "amount"]

    for field in required_fields:
        if field not in data:
            return f"Missing required field: {field}"

    if not isinstance(data["customer"], str) or not data["customer"].strip():
        return "Customer name cannot be empty"

    if not isinstance(data["product"], str) or not data["product"].strip():
        return "Product name cannot be empty"

    if (
        isinstance(data["amount"], bool)
        or not isinstance(data["amount"], (int, float))
        or data["amount"] <= 0
    ):
        return "Amount must be a positive number"

    return None


# Convert database records into our API response format
def format_order(order):

    if order is None:
        return None

    return {
        "orderId": str(order["orderId"]),
        "customer": order["customer"],
        "product": order["product"],
        "amount": float(order["amount"]),
        "status": order["status"]
    }


# Find one order in MySQL
def find_order(cursor, order_id):

    try:
        order_id = int(order_id)
    except (ValueError, TypeError):
        return None

    cursor.execute("""
        SELECT
            order_id AS orderId,
            customer,
            product,
            amount,
            status
        FROM orders
        WHERE order_id = %s
    """, (order_id,))

    return cursor.fetchone()


# API 1: Get all orders
@app.route("/orders", methods=["GET"])
def get_orders():

    connection = get_db_connection()

    if connection is None:
        return error_response("Database connection failed", 500)

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                order_id AS orderId,
                customer,
                product,
                amount,
                status
            FROM orders
            ORDER BY order_id
        """)

        orders = cursor.fetchall()

        return jsonify([format_order(order) for order in orders]), 200

    except Exception:
        app.logger.exception("Error retrieving orders")
        return jsonify({"error": "Unable to retrieve orders"}), 500

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


# API 2: Get one specific order
@app.route("/orders/<order_id>", methods=["GET"])
def get_order(order_id):

    connection = get_db_connection()

    if connection is None:
        return error_response("Database connection failed", 500)

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        order = find_order(cursor, order_id)

        if order is None:
            return error_response("Order not found", 404)

        return jsonify(format_order(order)), 200

    except Exception:
        app.logger.exception("Error retrieving order")
        return jsonify({"error": "Unable to retrieve order"}), 500

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


# API 3: Create a new order
@app.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json(silent=True)

    error = validate_order(data)

    if error:
        return error_response(error, 400)

    connection = get_db_connection()

    if connection is None:
        return error_response("Database connection failed", 500)

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            INSERT INTO orders (customer, product, amount, status)
            VALUES (%s, %s, %s, %s)
        """, (
            data["customer"].strip(),
            data["product"].strip(),
            data["amount"],
            "Created"
        ))

        connection.commit()

        new_order_id = cursor.lastrowid
        new_order = find_order(cursor, new_order_id)

        return jsonify(format_order(new_order)), 201

    except Exception:
        connection.rollback()
        app.logger.exception("Error creating order")
        return jsonify({"error": "Unable to create order"}), 500

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


# API 4: Replace an existing order (PUT)
@app.route("/orders/<order_id>", methods=["PUT"])
def update_order(order_id):

    data = request.get_json(silent=True)

    error = validate_order(data)

    if error:
        return jsonify({"error": error}), 400

    connection = get_db_connection()

    if connection is None:
        return error_response("Database connection failed", 500)

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        existing_order = find_order(cursor, order_id)

        if existing_order is None:
            return error_response("Order not found", 404)

        try:
            numeric_order_id = int(order_id)
        except (ValueError, TypeError):
            return error_response("Order not found", 404)

        updated_status = data.get("status", "Updated")

        if not isinstance(updated_status, str) or not updated_status.strip():
            return jsonify({"error": "Status cannot be empty"}), 400

        cursor.execute("""
            UPDATE orders
            SET customer = %s,
                product = %s,
                amount = %s,
                status = %s
            WHERE order_id = %s
        """, (
            data["customer"].strip(),
            data["product"].strip(),
            data["amount"],
            updated_status.strip(),
            numeric_order_id
        ))

        connection.commit()

        updated_order = find_order(cursor, numeric_order_id)

        return jsonify(format_order(updated_order)), 200

    except Exception:
        connection.rollback()
        app.logger.exception("Error updating order")
        return jsonify({"error": "Unable to update order"}), 500

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


# API 5: Partially update an order (PATCH)
@app.route("/orders/<order_id>", methods=["PATCH"])
def patch_order(order_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return error_response("Valid JSON request body is required", 400)

    allowed_fields = ["customer", "product", "amount", "status"]

    for field in data:
        if field not in allowed_fields:
            return error_response(f"Invalid field: {field}", 400)

    if "customer" in data and (
        not isinstance(data["customer"], str)
        or not data["customer"].strip()
    ):
        return jsonify({"error": "Customer name cannot be empty"}), 400

    if "product" in data and (
        not isinstance(data["product"], str)
        or not data["product"].strip()
    ):
        return jsonify({"error": "Product name cannot be empty"}), 400

    if "amount" in data and (
        isinstance(data["amount"], bool)
        or not isinstance(data["amount"], (int, float))
        or data["amount"] <= 0
    ):
        return jsonify({
            "error": "Amount must be a positive number"
        }), 400

    if "status" in data and (
        not isinstance(data["status"], str)
        or not data["status"].strip()
    ):
        return jsonify({"error": "Status cannot be empty"}), 400

    connection = get_db_connection()

    if connection is None:
        return error_response("Database connection failed", 500)

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        existing_order = find_order(cursor, order_id)

        if existing_order is None:
            return error_response("Order not found", 404)

        try:
            numeric_order_id = int(order_id)
        except (ValueError, TypeError):
            return error_response("Order not found", 404)

        update_fields = []
        values = []

        for field in data:
            update_fields.append(f"{field} = %s")

            value = data[field]

            if isinstance(value, str):
                value = value.strip()

            values.append(value)

        values.append(numeric_order_id)

        query = f"""
            UPDATE orders
            SET {", ".join(update_fields)}
            WHERE order_id = %s
        """

        cursor.execute(query, tuple(values))

        connection.commit()

        updated_order = find_order(cursor, numeric_order_id)

        return jsonify(format_order(updated_order)), 200

    except Exception:
        connection.rollback()
        app.logger.exception("Error partially updating order")
        return jsonify({"error": "Unable to update order"}), 500

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


# API 6: Delete an order
@app.route("/orders/<order_id>", methods=["DELETE"])
def delete_order(order_id):

    connection = get_db_connection()

    if connection is None:
        return error_response("Database connection failed", 500)

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        existing_order = find_order(cursor, order_id)

        if existing_order is None:
            return error_response("Order not found", 404)

        deleted_order = format_order(existing_order)

        cursor.execute(
            "DELETE FROM orders WHERE order_id = %s",
            (int(order_id),)
        )

        connection.commit()

        return jsonify({
            "message": "Order deleted successfully",
            "deletedOrder": deleted_order
        }), 200

    except Exception:
        connection.rollback()
        app.logger.exception("Error deleting order")
        return jsonify({"error": "Unable to delete order"}), 500

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


# Start the server
if __name__ == "__main__":
    app.run(port=5002, debug=True)
