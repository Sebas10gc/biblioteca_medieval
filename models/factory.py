from abc import ABC, abstractmethod
from models.user import Admin, Client

class UserFactory(ABC):
    @abstractmethod
    def create_user(self, user_data):
        pass

class AdminFactory(UserFactory):
    def create_user(self, user_data):
        return Admin(user_data)

class ClientFactory(UserFactory):
    def create_user(self, user_data):
        return Client(user_data)

class UserFactoryProducer:
    @staticmethod
    def get_factory(user_type):
        if user_type == "admin":
            return AdminFactory()
        elif user_type == "client":
            return ClientFactory()
        else:
            raise ValueError("Tipo de usuario no válido")