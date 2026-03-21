import random

from tqdm import tqdm

from .chat import Chat
from .utils import (
    get_connection,
    calc_levenshtein,
)


def mean(values):
    return sum(values) / len(values)


def median(values):
    values = sorted(values)
    half = len(values) // 2
    if len(values) % 2 == 0:
        return (values[half - 1] + values[half]) / 2
    else:
        return values[half]


def run_benchmark():

    # 테스트 케이스 (실제 채점때는 다른 케이스를 사용)
    queries = [
        "안녕 하우하우. 반가워. 나는 제이미.",
        "안녕하세요.",
        "프랭키는 어디에 있어?",
        "내일 날씨 어때?",
        "재밌는 얘기를 해줘.",
        "너는 로봇이야.",
        "범블비를 닮았어.",
        "자전거 타고 싶다.",
        "피겨 스케이팅 타러가고 싶다.",
        "피아노 잘 치고 싶다.",
        "새는 지저귀고",
        "너같은 아이는",
        "Hello?",
        "How have you been?",
        "안녕 의사. 내일 약속 잡아줘."
    ]

    # DB 연결
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("CREATE EXTENSION IF NOT EXISTS pg_stat_statements;")
    connection.commit()

    # 채팅 준비
    chat = Chat(
        posting_limit=256,
        answer_limit=32,
    )

    # 점수 측정
    similarities = []
    latencies = []
    for query in tqdm(queries, desc="benchmarking"):

        # 측정 준비
        distances = []
        delays = []

        # 5번 측정
        for seed in range(5):
            random.seed(seed)

            # 검색 정확도 측정
            _ = chat.reply(query)
            invalid = False
            _distances = []
            query_terms = chat._debug_query_terms
            for detail in chat._debug_details:
                _, _, question, _ = detail
                if not (set(question.split()) & set(query_terms)):
                    invalid = True
                    break
                _distance = calc_levenshtein(question, ' '.join(query_terms))
                _distances.append(_distance)
            if invalid or len(_distances) < 256:  # 꼼수 방지
                distances.append(1.0)
            else:
                distances.append(mean(_distances))

            # 검색 속도 측정
            cursor.execute("SELECT pg_stat_statements_reset();")
            connection.commit()
            _ = chat.reply(query)  # warm-up은 위에서 했던것으로
            cursor.execute("""
                SELECT sum(total_exec_time)
                FROM pg_stat_statements
                WHERE query LIKE 'SELECT%';
            """)
            delay = cursor.fetchone()[0]
            delays.append(delay)

        # 점수 계산
        similarities.append(1.0 - mean(distances))
        latencies.append(median(delays))

    print(f"유사도: {mean(similarities):.2f}")
    print(f"지연시간: {mean(latencies):.2f}")


if __name__ == '__main__':
    run_benchmark()
