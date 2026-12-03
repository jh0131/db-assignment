from .chat import Chat


def run_interactive():
    chat = Chat()
    while True:
        query = input("당신: ")
        query = query.encode("utf-8", errors="ignore").decode("utf-8")
        answer = chat.reply(query)
        print(f"하우하우: {answer}")


if __name__ == '__main__':
    run_interactive()
