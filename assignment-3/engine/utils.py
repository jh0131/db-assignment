import os

import psycopg2

from contextlib import contextmanager

from .constants import BASE_DIR


@contextmanager
def db():
    connection = psycopg2.connect(
        host=os.environ['DB_HOST'],
        port=os.environ['DB_PORT'],
        dbname=os.environ['DB_NAME'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASSWORD'],
    )
    cursor = connection.cursor()
    try:
        yield cursor
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def get_sql(name):
    with open(BASE_DIR / 'sql' / f'{name}.sql', 'r') as stream:
        sql = stream.read().strip()
    return sql


def mean(values):
    try:
        return sum(values) / len(values)
    except ZeroDivisionError:
        return 0.0
