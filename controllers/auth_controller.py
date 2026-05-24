from werkzeug.security import generate_password_hash, check_password_hash

class AuthController:
    def __init__(self, supabase_client):
        self.supabase = supabase_client
    
    def login(self, email, password):
        try:
            response = self.supabase.table("users").select("*").eq("email", email).execute()
            if response.data and len(response.data) > 0:
                user = response.data[0]
                if check_password_hash(user["password"], password):
                    return user
            return None
        except Exception as e:
            print(f"Error en login: {e}")
            return None
    
    def register(self, form_data):
        try:
            hashed_password = generate_password_hash(form_data["password"])
            new_user = {
                "email": form_data["email"],
                "password": hashed_password,
                "user_type": "client",  # El registro público siempre crea clientes
                "name": form_data["name"]
            }
            response = self.supabase.table("users").insert(new_user).execute()
            return response.data is not None
        except Exception as e:
            print(f"Error en registro: {e}")
            return False