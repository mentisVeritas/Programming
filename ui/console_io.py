import os

class ConsoleIO:
    @staticmethod
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def get_input(prompt):
        return input(f"\n{prompt}: ").strip()

    @staticmethod
    def show_message(message):
        print(f"\n>>> {message}")

    @staticmethod
    def show_error(error):
        print(f"\n❌ ERROR: {error}")

    @staticmethod
    def show_header(title):
        print("="*30)
        print(f"  {title.upper()}")
        print("="*30)