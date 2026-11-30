
import os
import psycopg2

from dotenv import load_dotenv


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():

    if not DATABASE_URL:
        raise ValueError(
            "DATABASE_URL is missing from .env"
        )

    connection = psycopg2.connect(DATABASE_URL)

    return connection


def test_connection():

    try:

        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute("SELECT version();")

        result = cursor.fetchone()

        print("\nSupabase PostgreSQL Connected!")

        print(result[0])

        cursor.close()
        connection.close()

        return True

    except Exception as error:

        print("\nDatabase connection failed:", error)

        return False
