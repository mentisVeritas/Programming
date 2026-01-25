import os


class ConsoleIO:
    @staticmethod
    def clear_screen():
        # Если мы в среде, где TERM не задан, просто печатаем пустые строки
        if os.name != 'nt' and os.getenv('TERM') is None:
            print("\n" * 50)
            return

        try:
            os.system('cls' if os.name == 'nt' else 'clear')
        except Exception:
            # Если всё же произошла ошибка, просто пропускаем
            print("\n" * 50)

    @staticmethod
    def get_input(prompt):
        try:
            return input(f"\n{prompt}: ").strip()
        except EOFError:
            return "E"  # Если нажато Ctrl+D, выходим

    @staticmethod
    def show_message(message):
        print(f"\n>>> {message}")

    @staticmethod
    def show_error(error):
        print(f"\n❌ ERROR: {error}")

    @staticmethod
    def show_header(title):
        print("\n" + "=" * 30)
        print(f"  {title.upper()}")
        print("=" * 30)