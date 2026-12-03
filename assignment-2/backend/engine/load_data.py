import io
import csv
import time
import gzip

from argparse import ArgumentParser
from collections import Counter

from tqdm import tqdm

from .utils import (
    get_sql,
    get_connection,
)
from .constants import (
    DATA_ROOT,
    NIS_PATH,
)


def parse_args():
    parser = ArgumentParser()
    parser.add_argument(
        'data',
        choices=('dev', 'full'),
        default='dev',
        nargs='?',
        help="data name",
    )
    parser.add_argument(
        '--ni-dfr-threshold',
        type=float,
        default=0.01,
        help="NI DF ratio threshold",
    )
    parser.add_argument(
        '--flush-every',
        type=int,
        default=32768,
        help="flush buffer every",
    )
    args = parser.parse_args()
    args.data_path = DATA_ROOT / f'{args.data}.csv.gz'
    return args


def flush_buffer(cursor, sql, buffer):
    buffer.seek(0)
    cursor.copy_expert(sql, buffer)
    buffer.seek(0)
    buffer.truncate(0)


def load_data(args):

    # DB 연결
    connection = get_connection()
    cursor = connection.cursor()

    # document 테이블 초기화
    cursor.execute(get_sql('drop-table-document'))
    cursor.execute(get_sql('1-create-table-document'))

    # term 테이블 초기화
    cursor.execute(get_sql('drop-table-term'))
    cursor.execute(get_sql('2-create-table-term'))

    # posting 테이블 초기화
    cursor.execute(get_sql('drop-table-posting'))
    cursor.execute(get_sql('3-create-table-posting'))

    # 버퍼 초기화
    document_buffer = io.StringIO()
    document_writer = csv.writer(
        document_buffer,
        delimiter='\t',
        lineterminator='\n',
        quoting=csv.QUOTE_MINIMAL,
    )
    term_buffer = io.StringIO()
    term_writer = csv.writer(
        term_buffer,
        delimiter='\t',
        lineterminator='\n',
        quoting=csv.QUOTE_MINIMAL,
    )
    posting_buffer = io.StringIO()
    posting_writer = csv.writer(
        posting_buffer,
        delimiter='\t',
        lineterminator='\n',
        quoting=csv.QUOTE_MINIMAL,
    )

    # 데이터 준비
    with gzip.open(args.data_path, 'rt') as fp:
        reader = csv.reader(fp)
        rows = [row for row in reader]

    # NI 계산
    term2df = {}
    for question, answer in tqdm(rows, desc="calculating NI"):
        terms = question.split()
        for term in set(terms):
            term2df[term] = term2df.get(term, 0) + 1
    nis = set()
    for term, df in term2df.items():
        dfr = df / len(rows)
        if dfr > args.ni_dfr_threshold:
            nis.add(term)
    with open(NIS_PATH, 'wt') as fp:
        writer = csv.writer(fp)
        for term in nis:
            writer.writerow([term])

    # 로드 준비
    did = 0
    document_buffer_size = 0
    document_copy_sql = get_sql('copy-document')
    term2tid = {}
    term_buffer_size = 0
    term_copy_sql = get_sql('copy-term')
    posting_buffer_size = 0
    posting_copy_sql = get_sql('copy-posting')

    # 데이터 로드
    for question, answer in tqdm(rows, desc=f"loading {args.data} data"):

        # document 삽입
        did += 1
        document_writer.writerow((did, question, answer))
        document_buffer_size += 1
        if document_buffer_size >= args.flush_every:
            flush_buffer(cursor, document_copy_sql, document_buffer)
            document_buffer_size = 0

        # term 삽입
        terms = question.split()
        terms = [term for term in terms if term not in nis]
        tids = []
        for term in terms:
            if term not in term2tid:
                tid = len(term2tid) + 1
                term2tid[term] = tid
                df = term2df[term]
                term_writer.writerow((tid, term, df))
                term_buffer_size += 1
                if term_buffer_size >= args.flush_every:
                    flush_buffer(cursor, term_copy_sql, term_buffer)
                    term_buffer_size = 0
            tids.append(term2tid[term])

        # posting 삽입
        counter = Counter(tids)
        for tid, tf in counter.items():
            posting_writer.writerow((did, tid, tf))
            posting_buffer_size += 1
            if posting_buffer_size >= args.flush_every:
                flush_buffer(cursor, posting_copy_sql, posting_buffer)
                posting_buffer_size = 0

    # 마지막 버퍼 플러시
    if document_buffer_size:
        flush_buffer(cursor, document_copy_sql, document_buffer)
    if term_buffer_size:
        flush_buffer(cursor, term_copy_sql, term_buffer)
    if posting_buffer_size:
        flush_buffer(cursor, posting_copy_sql, posting_buffer)

    # 인덱스 생성
    print("creating index...")
    stamp_start = time.perf_counter()
    sql = get_sql('create-index-document')
    if sql.strip(';'):
        cursor.execute(sql)
    sql = get_sql('create-index-term')
    if sql.strip(';'):
        cursor.execute(sql)
    sql = get_sql('create-index-posting')
    if sql.strip(';'):
        cursor.execute(sql)
    stamp_end = time.perf_counter()
    elapsed = stamp_end - stamp_start
    print(f"index created in {elapsed:.2f}s")

    # 데이터 확인
    cursor.execute(get_sql('select-count-document'))
    count = cursor.fetchone()[0]
    print(f"document count: {count}")
    cursor.execute(get_sql('select-count-term'))
    count = cursor.fetchone()[0]
    print(f"term count: {count}")
    cursor.execute(get_sql('select-count-posting'))
    count = cursor.fetchone()[0]
    print(f"posting count: {count}")

    # 커밋
    connection.commit()
    cursor.close()
    connection.close()


if __name__ == '__main__':
    args = parse_args()
    load_data(args)
