import gzip

from .utils import (
    db,
    get_sql,
)
from .constants import DATA_ROOT


def load():
    with db() as cursor:
        cursor.execute(get_sql('table'))
        with gzip.open(DATA_ROOT / 'train.csv.gz', 'rt') as stream:
            cursor.copy_expert(get_sql('copy'), stream)
        cursor.execute(get_sql('index'))
        cursor.execute(get_sql('count'))
        print(f"interaction count: {cursor.fetchone()[0]}")


if __name__ == '__main__':
    load()
