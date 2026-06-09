from dotenv import load_dotenv

from search import search_prompt

load_dotenv()

EXIT_KEYWORDS = {"quit", "exit", "sair", "fechar"}


def main():
    print("Chat iniciado. Digite sua pergunta ou 'sair' para encerrar.")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in EXIT_KEYWORDS:
            print("Encerrando o chat. Até logo!")
            break
        answer = search_prompt(user_input)
        print(f"Bot: {answer}\n")


if __name__ == "__main__":
    main()
