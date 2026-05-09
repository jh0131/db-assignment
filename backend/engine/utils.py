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
    original_max_length = max(len(s), len(t))
    if not len(s):
        return 1
    if not len(t):
        return 1

    start = 0
    while start < len(s) and start < len(t) and s[start] == t[start]:
        start += 1
    s = s[start:]
    t = t[start:]

    while s and t and s[-1] == t[-1]:
        s = s[:-1]
        t = t[:-1]

    n, m = len(s), len(t)
    if not n:
        return m / original_max_length
    if not m:
        return n / original_max_length
    if m > n:
        s, t = t, s
        n, m = m, n

    previous = list(range(m + 1))
    for i, sc in enumerate(s, start=1):
        current = [i] + [0] * m
        for j, tc in enumerate(t, start=1):
            insert_cost = current[j - 1] + 1
            delete_cost = previous[j] + 1
            replace_cost = previous[j - 1] + int(sc != tc)
            current[j] = min(insert_cost, delete_cost, replace_cost)
        previous = current

    distance = previous[m]
    return distance / original_max_length
