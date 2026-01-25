from ui.console_io import ConsoleIO
from common.exceptions import AuthenticationError


class AuthController:
    def __init__(self, login_use_case):
        self.login_use_case = login_use_case

    def login(self):
        ConsoleIO.clear_screen()
        ConsoleIO.show_header("Login System")

        username = ConsoleIO.get_input("Username")
        password = ConsoleIO.get_input("Password")

        try:
            user = self.login_use_case.execute(username, password)
            ConsoleIO.show_message(f"Welcome, {user.full_name}!")
            return user
        except AuthenticationError as e:
            ConsoleIO.show_error(e)
            input("Press Enter to try again...")
            return None