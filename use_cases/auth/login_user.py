from common.decorators.log_action import log_action

class LoginUserUseCase:
    def __init__(self, auth_service):
        self.auth_service = auth_service
        self.current_user = None # Loglash dekoratori uchun

    @log_action(action_description="Tizimga kirish")
    def execute(self, username, password):
        user = self.auth_service.authenticate(username, password)
        self.current_user = user # Loglar uchun o'rnatamiz
        return user