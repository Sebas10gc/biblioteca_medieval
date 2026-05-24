class User:
    def __init__(self, data):
        self.id = data.get("id")
        self.name = data.get("name")
        self.email = data.get("email")
        self.user_type = data.get("user_type")

    def can_manage_books(self):
        return False
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "user_type": self.user_type
        }

class Admin(User):
    def can_manage_books(self):
        return True

class Client(User):
    def can_manage_books(self):
        return False