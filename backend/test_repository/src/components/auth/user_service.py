
class UserService:

    def __init__(self, username):
        self.username = username

    def login(self, password):
        if password:
            return True
        return False

    def logout(self):
        return "User logged out"

    def verify_token(self, token):
        if token:
            return True
        return False
