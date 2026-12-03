from .utils import (
    db,
    get_sql,
)


def recommend():
    with db() as cursor:
        cursor.execute(get_sql('recommend'))


if __name__ == '__main__':
    recommend()
