class AdminController:
    def __init__(self, supabase_client):
        self.supabase = supabase_client
    
    # ============================================
    # GESTIÓN DE LIBROS
    # ============================================
    
    def get_all_books(self):
        try:
            response = self.supabase.table("books").select("*").execute()
            books = response.data
            
            for book in books:
                # Obtener autores
                authors_resp = self.supabase.table("book_authors").select("author_id").eq("book_id", book["id"]).execute()
                author_ids = [a["author_id"] for a in authors_resp.data]
                if author_ids:
                    authors = self.supabase.table("authors").select("*").in_("id", author_ids).execute()
                    book["authors"] = authors.data
                else:
                    book["authors"] = []
                
                # Obtener categorías
                cats_resp = self.supabase.table("book_categories").select("category_id").eq("book_id", book["id"]).execute()
                cat_ids = [c["category_id"] for c in cats_resp.data]
                if cat_ids:
                    categories = self.supabase.table("categories").select("*").in_("id", cat_ids).execute()
                    book["categories"] = categories.data
                else:
                    book["categories"] = []
            
            return books
        except Exception as e:
            print(f"Error obteniendo libros: {e}")
            return []
    
    def add_book(self, book_data, author_ids, category_ids):
        try:
            # Insertar libro
            response = self.supabase.table("books").insert(book_data).execute()
            if response.data:
                book_id = response.data[0]["id"]
                
                # Insertar relaciones con autores
                for author_id in author_ids:
                    self.supabase.table("book_authors").insert({
                        "book_id": book_id,
                        "author_id": int(author_id)
                    }).execute()
                
                # Insertar relaciones con categorías
                for category_id in category_ids:
                    self.supabase.table("book_categories").insert({
                        "book_id": book_id,
                        "category_id": int(category_id)
                    }).execute()
                
                return True
            return False
        except Exception as e:
            print(f"Error agregando libro: {e}")
            return False
    
    def update_book(self, book_id, book_data, author_ids, category_ids):
        try:
            # Actualizar libro
            self.supabase.table("books").update(book_data).eq("id", book_id).execute()
            
            # Actualizar autores (borrar y recrear)
            self.supabase.table("book_authors").delete().eq("book_id", book_id).execute()
            for author_id in author_ids:
                self.supabase.table("book_authors").insert({
                    "book_id": book_id,
                    "author_id": int(author_id)
                }).execute()
            
            # Actualizar categorías
            self.supabase.table("book_categories").delete().eq("book_id", book_id).execute()
            for category_id in category_ids:
                self.supabase.table("book_categories").insert({
                    "book_id": book_id,
                    "category_id": int(category_id)
                }).execute()
            
            return True
        except Exception as e:
            print(f"Error actualizando libro: {e}")
            return False
    
    def delete_book(self, book_id):
        try:
            # Eliminar relaciones primero
            self.supabase.table("book_authors").delete().eq("book_id", book_id).execute()
            self.supabase.table("book_categories").delete().eq("book_id", book_id).execute()
            # Eliminar libro
            self.supabase.table("books").delete().eq("id", book_id).execute()
            return True
        except Exception as e:
            print(f"Error eliminando libro: {e}")
            return False
    
    # ============================================
    # GESTIÓN DE AUTORES
    # ============================================
    
    def get_all_authors(self):
        try:
            response = self.supabase.table("authors").select("*").execute()
            return response.data
        except Exception as e:
            print(f"Error obteniendo autores: {e}")
            return []
    
    def add_author(self, name):
        try:
            self.supabase.table("authors").insert({"name": name}).execute()
            return True
        except Exception as e:
            print(f"Error agregando autor: {e}")
            return False
    
    def update_author(self, author_id, name):
        try:
            self.supabase.table("authors").update({"name": name}).eq("id", author_id).execute()
            return True
        except Exception as e:
            print(f"Error actualizando autor: {e}")
            return False
    
    def delete_author(self, author_id):
        try:
            self.supabase.table("authors").delete().eq("id", author_id).execute()
            return True
        except Exception as e:
            print(f"Error eliminando autor: {e}")
            return False
    
    # ============================================
    # GESTIÓN DE CATEGORÍAS
    # ============================================
    
    def get_all_categories(self):
        try:
            response = self.supabase.table("categories").select("*").execute()
            return response.data
        except Exception as e:
            print(f"Error obteniendo categorías: {e}")
            return []
    
    def add_category(self, name):
        try:
            self.supabase.table("categories").insert({"name": name}).execute()
            return True
        except Exception as e:
            print(f"Error agregando categoría: {e}")
            return False
    
    def update_category(self, category_id, name):
        try:
            self.supabase.table("categories").update({"name": name}).eq("id", category_id).execute()
            return True
        except Exception as e:
            print(f"Error actualizando categoría: {e}")
            return False
    
    def delete_category(self, category_id):
        try:
            self.supabase.table("categories").delete().eq("id", category_id).execute()
            return True
        except Exception as e:
            print(f"Error eliminando categoría: {e}")
            return False
    
    # ============================================
    # GESTIÓN DE RESERVAS
    # ============================================
    
    def get_all_reservations(self):
        try:
            response = self.supabase.table("reservations").select("""
                *,
                users:user_id (id, name, email),
                books:book_id (id, title, isbn, year)
            """).order("reservation_date", desc=True).execute()
            return response.data
        except Exception as e:
            print(f"Error obteniendo reservas: {e}")
            return []
    
    def get_reservations_summary(self):
        try:
            active = self.supabase.table("reservations").select("count", count="exact").eq("status", "active").execute()
            cancelled = self.supabase.table("reservations").select("count", count="exact").eq("status", "cancelled").execute()
            completed = self.supabase.table("reservations").select("count", count="exact").eq("status", "completed").execute()
            
            return {
                "active": active.count if hasattr(active, 'count') else 0,
                "cancelled": cancelled.count if hasattr(cancelled, 'count') else 0,
                "completed": completed.count if hasattr(completed, 'count') else 0,
                "total": (active.count if hasattr(active, 'count') else 0) + 
                         (cancelled.count if hasattr(cancelled, 'count') else 0) + 
                         (completed.count if hasattr(completed, 'count') else 0)
            }
        except Exception as e:
            print(f"Error obteniendo resumen de reservas: {e}")
            return {"active": 0, "cancelled": 0, "completed": 0, "total": 0}
    
    # ============================================
    # GESTIÓN DE DESCARGAS
    # ============================================
    
    def get_all_downloads(self):
        try:
            response = self.supabase.table("downloads").select("""
                *,
                users:user_id (id, name, email),
                books:book_id (id, title, isbn, year, file_url)
            """).order("download_date", desc=True).execute()
            return response.data
        except Exception as e:
            print(f"Error obteniendo descargas: {e}")
            return []
    
    def get_downloads_summary(self):
        try:
            total = self.supabase.table("downloads").select("count", count="exact").execute()
            
            return {
                "total": total.count if hasattr(total, 'count') else 0,
                "today": self._get_today_downloads(),
                "this_week": self._get_week_downloads()
            }
        except Exception as e:
            print(f"Error obteniendo resumen de descargas: {e}")
            return {"total": 0, "today": 0, "this_week": 0}
    
    def _get_today_downloads(self):
        try:
            today = self.supabase.table("downloads").select("count", count="exact").gte("download_date", "NOW()::DATE").execute()
            return today.count if hasattr(today, 'count') else 0
        except:
            return 0
    
    def _get_week_downloads(self):
        try:
            week = self.supabase.table("downloads").select("count", count="exact").gte("download_date", "NOW() - INTERVAL '7 days'").execute()
            return week.count if hasattr(week, 'count') else 0
        except:
            return 0