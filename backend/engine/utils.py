import os
import csv

import psycopg2

from .constants import (
    BASE_DIR,
    NIS_PATH,
)


def get_sql(name):
    return open(BASE_DIR / 'sql' / f'{name}.sql', 'r').read().strip()


def get_connection():
    return psycopg2.connect(
        host=os.getenv('POSTGRES_HOST'),
        port=os.getenv('POSTGRES_PORT'),
        dbname=os.getenv('POSTGRES_DB'),
        user=os.getenv('POSTGRES_USER'),
        password=os.getenv('POSTGRES_PASSWORD'),
    )


def load_nis():
    nis = set()
    with open(NIS_PATH, 'rt') as fp:
        reader = csv.reader(fp)
        for row in reader:
            term = row[0]
            nis.add(term)
    return nis


def calc_levenshtein(s, t):
    n, m = len(s), len(t)
    if not n:
        return 1
    if not m:
        return 1
    d = [[0] * (m + 1) for _ in range(n + 1)]
    p = [[0] * m for _ in range(n)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = [
                d[i - 1][j] + 1,
                d[i][j - 1] + 1,
                d[i - 1][j - 1] + 1 - int(s[i - 1] == t[j - 1])
            ]
            k = min(range(len(c)), key=c.__getitem__)
            d[i][j] = c[k]
            p[i - 1][j - 1] = k
    distance = int(d[n][m])
    return distance / max(n, m)
