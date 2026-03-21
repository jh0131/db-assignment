from .chat import Chat


def run_debug():
    chat = Chat(
        candidate_limit=32,
        posting_limit=8,
        answer_limit=4,
    )

    query = "이제 다시는 멋대로 밖에 나가면 안 된다?"
    _ = chat.reply(query)

    print(f"query: {' '.join(chat._debug_query_terms)}")
    print()

    for index, detail in enumerate(chat._debug_details, start=1):
        distance, commons, question, answer = detail
        print(f"[candidate {index}]")
        print(f"  distance: {distance:.4f}")
        print(f"  matching: {len(commons)}")
        print(f"  commons: {', '.join(commons)}")
        print(f"  question: {question}")
        print(f"  answer: {answer}")
        print()


if __name__ == '__main__':
    run_debug()
