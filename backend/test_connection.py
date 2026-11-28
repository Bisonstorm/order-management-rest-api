
from database import get_db_connection

for i in range(1, 4):
    print(f"\nConnection test {i}")

    connection = get_db_connection()

    if connection and connection.is_connected():
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")

        result = cursor.fetchone()

        print("Connected database:", result[0])

        cursor.close()
        connection.close()

        print("Connection returned to pool successfully!")

    else:
        print("Connection failed!")
