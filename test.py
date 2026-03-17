import os

import psycopg2

from contextlib import contextmanager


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
    with open(f'sql/{name}.sql', 'r') as stream:
        sql = stream.read().strip()
    return sql


def test():
    with db() as cursor:
        cursor.execute(get_sql('test'))
        rows = cursor.fetchall()
        for row in rows:
            print(row)


if __name__ == '__main__':
    test()
