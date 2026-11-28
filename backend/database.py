
import mysql.connector
from mysql.connector import Error
from mysql.connector.pooling import MySQLConnectionPool
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create a reusable connection pool
try:
    connection_pool = MySQLConnectionPool(
        pool_name="order_api_pool",
        pool_size=5,
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=int(os.getenv("DB_PORT", 3306))
    )

    print("MySQL connection pool created successfully!")

except (Error, ValueError) as e:
    print("MySQL connection pool error:", e)
    connection_pool = None


# Get a connection from the pool
def get_db_connection():

    if connection_pool is None:
        print("Database connection pool is unavailable")
        return None

    try:
        connection = connection_pool.get_connection()
        return connection

    except Error as e:
        print("Unable to get database connection:", e)
        return None
