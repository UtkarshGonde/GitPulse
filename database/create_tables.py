
from pathlib import Path

from database.connection import get_connection


def create_tables():

    connection = None

    try:
        connection = get_connection()

        schema_path = Path(__file__).with_name("schema.sql")

        with open(schema_path, "r", encoding="utf-8") as file:
            schema_sql = file.read()

        cursor = connection.cursor()

        cursor.execute(schema_sql)

        connection.commit()

        print("\nDatabase schema created successfully!")

        cursor.close()

        return True

    except Exception as error:

        if connection:
            connection.rollback()

        print(f"\nSchema creation failed: {error}")

        return False

    finally:

        if connection:
            connection.close()


if __name__ == "__main__":

    create_tables()
