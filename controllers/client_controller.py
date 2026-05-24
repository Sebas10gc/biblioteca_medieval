class ClientController:
    def __init__(self, supabase_client):
        self.supabase = supabase_client
    
    def get_available_books(self):
        try:
            response = self.supabase.table("books").select("*").eq("available", True).execute()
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
            print(f"Error obteniendo libros disponibles: {e}")
            return []
    
    def search_by_title(self, title):
        try:
            response = self.supabase.table("books").select("*").ilike("title", f"%{title}%").eq("available", True).execute()
            return self._enrich_books(response.data)
        except Exception as e:
            print(f"Error buscando por título: {e}")
            return []
    
    def search_by_author(self, author_name):
        try:
            # Buscar autores que coincidan
            authors = self.supabase.table("authors").select("*").ilike("name", f"%{author_name}%").execute()
            if not authors.data:
                return []
            
            author_ids = [a["id"] for a in authors.data]
            # Buscar libros de esos autores
            book_authors = self.supabase.table("book_authors").select("book_id").in_("author_id", author_ids).execute()
            book_ids = list(set([ba["book_id"] for ba in book_authors.data]))
            
            if not book_ids:
                return []
            
            books = self.supabase.table("books").select("*").in_("id", book_ids).eq("available", True).execute()
            return self._enrich_books(books.data)
        except Exception as e:
            print(f"Error buscando por autor: {e}")
            return []
    
    def search_by_category(self, category_name):
        try:
            # Buscar categorías que coincidan
            categories = self.supabase.table("categories").select("*").ilike("name", f"%{category_name}%").execute()
            if not categories.data:
                return []
            
            category_ids = [c["id"] for c in categories.data]
            # Buscar libros de esas categorías
            book_cats = self.supabase.table("book_categories").select("book_id").in_("category_id", category_ids).execute()
            book_ids = list(set([bc["book_id"] for bc in book_cats.data]))
            
            if not book_ids:
                return []
            
            books = self.supabase.table("books").select("*").in_("id", book_ids).eq("available", True).execute()
            return self._enrich_books(books.data)
        except Exception as e:
            print(f"Error buscando por categoría: {e}")
            return []
    
    def get_book_details(self, book_id):
        try:
            response = self.supabase.table("books").select("*").eq("id", book_id).execute()
            if not response.data:
                return None
            
            book = response.data[0]
            
            # Obtener autores
            authors_resp = self.supabase.table("book_authors").select("author_id").eq("book_id", book_id).execute()
            author_ids = [a["author_id"] for a in authors_resp.data]
            if author_ids:
                authors = self.supabase.table("authors").select("*").in_("id", author_ids).execute()
                book["authors"] = authors.data
            else:
                book["authors"] = []
            
            # Obtener categorías
            cats_resp = self.supabase.table("book_categories").select("category_id").eq("book_id", book_id).execute()
            cat_ids = [c["category_id"] for c in cats_resp.data]
            if cat_ids:
                categories = self.supabase.table("categories").select("*").in_("id", cat_ids).execute()
                book["categories"] = categories.data
            else:
                book["categories"] = []
            
            return book
        except Exception as e:
            print(f"Error obteniendo detalles del libro: {e}")
            return None
    
    def reserve_book(self, book_id, user_id):
        """Reservar un libro (crea registro en tabla reservations)"""
        try:
            # Verificar si el libro está disponible
            book = self.supabase.table("books").select("*").eq("id", book_id).eq("available", True).execute()
            if not book.data:
                return {"success": False, "message": "El libro no está disponible"}
            
            # Verificar si el usuario ya tiene reservado este libro
            existing = self.supabase.table("reservations").select("*").eq("user_id", user_id).eq("book_id", book_id).eq("status", "active").execute()
            if existing.data:
                return {"success": False, "message": "Ya tienes este libro reservado"}
            
            # Crear reserva
            reservation = {
                "user_id": user_id,
                "book_id": book_id,
                "status": "active"
            }
            
            result = self.supabase.table("reservations").insert(reservation).execute()
            
            if result.data:
                # Marcar libro como no disponible
                self.supabase.table("books").update({"available": False}).eq("id", book_id).execute()
                return {
                    "success": True, 
                    "message": "Libro reservado exitosamente",
                    "reservation": result.data[0]
                }
            
            return {"success": False, "message": "Error al crear la reserva"}
        except Exception as e:
            print(f"Error reservando libro: {e}")
            return {"success": False, "message": str(e)}
    
    def get_my_reservations(self, user_id):
        """Obtener todas las reservas activas del cliente"""
        try:
            # Obtener reservas activas del usuario
            reservations = self.supabase.table("reservations").select("*").eq("user_id", user_id).eq("status", "active").order("reservation_date", desc=True).execute()
            
            # Enriquecer con datos del libro
            for reservation in reservations.data:
                book = self.supabase.table("books").select("*").eq("id", reservation["book_id"]).execute()
                if book.data:
                    reservation["book"] = book.data[0]
                    
                    # Obtener autores del libro
                    authors_resp = self.supabase.table("book_authors").select("author_id").eq("book_id", reservation["book_id"]).execute()
                    author_ids = [a["author_id"] for a in authors_resp.data]
                    if author_ids:
                        authors = self.supabase.table("authors").select("*").in_("id", author_ids).execute()
                        reservation["book"]["authors"] = authors.data
                    else:
                        reservation["book"]["authors"] = []
                    
                    # Obtener categorías del libro
                    cats_resp = self.supabase.table("book_categories").select("category_id").eq("book_id", reservation["book_id"]).execute()
                    cat_ids = [c["category_id"] for c in cats_resp.data]
                    if cat_ids:
                        categories = self.supabase.table("categories").select("*").in_("id", cat_ids).execute()
                        reservation["book"]["categories"] = categories.data
                    else:
                        reservation["book"]["categories"] = []
            
            return reservations.data
        except Exception as e:
            print(f"Error obteniendo reservas: {e}")
            return []
    
    def get_all_reservations_history(self, user_id):
        """Obtener historial completo de reservas (activas y canceladas)"""
        try:
            reservations = self.supabase.table("reservations").select("*").eq("user_id", user_id).order("reservation_date", desc=True).execute()
            
            # Enriquecer con datos del libro
            for reservation in reservations.data:
                book = self.supabase.table("books").select("*").eq("id", reservation["book_id"]).execute()
                if book.data:
                    reservation["book"] = book.data[0]
            
            return reservations.data
        except Exception as e:
            print(f"Error obteniendo historial de reservas: {e}")
            return []
    
    def cancel_reservation(self, reservation_id, user_id):
        """Cancelar una reserva"""
        try:
            # Obtener la reserva
            reservation = self.supabase.table("reservations").select("*").eq("id", reservation_id).eq("user_id", user_id).execute()
            if not reservation.data:
                return {"success": False, "message": "Reserva no encontrada"}
            
            # Actualizar estado de la reserva
            self.supabase.table("reservations").update({"status": "cancelled"}).eq("id", reservation_id).execute()
            
            # Liberar el libro (marcar como disponible)
            book_id = reservation.data[0]["book_id"]
            self.supabase.table("books").update({"available": True}).eq("id", book_id).execute()
            
            return {"success": True, "message": "Reserva cancelada exitosamente"}
        except Exception as e:
            print(f"Error cancelando reserva: {e}")
            return {"success": False, "message": str(e)}
    
    def get_book_file_url(self, book_id):
        try:
            response = self.supabase.table("books").select("file_url").eq("id", book_id).execute()
            if response.data and response.data[0].get("file_url"):
                return response.data[0]["file_url"]
            return None
        except Exception as e:
            print(f"Error obteniendo URL del archivo: {e}")
            return None
    
    # ============================================
    # NUEVOS MÉTODOS AGREGADOS
    # ============================================
    
    def download_book(self, book_id, user_id, ip_address=None, user_agent=None):
        """
        Registrar la descarga de un libro y retornar la URL
        """
        try:
            # Verificar si el libro existe
            book = self.supabase.table("books").select("*").eq("id", book_id).execute()
            if not book.data:
                return None
            
            # Verificar si tiene URL de descarga
            file_url = book.data[0].get("file_url")
            if not file_url:
                return None
            
            # Registrar la descarga en la tabla downloads
            download_data = {
                "user_id": user_id,
                "book_id": book_id,
                "ip_address": ip_address,
                "user_agent": user_agent
            }
            self.supabase.table("downloads").insert(download_data).execute()
            
            return file_url
        except Exception as e:
            print(f"Error registrando descarga: {e}")
            return None
    
    def get_my_downloads(self, user_id):
        """
        Obtener el historial de descargas del cliente
        """
        try:
            response = self.supabase.table("downloads").select("""
                *,
                books:book_id (id, title, isbn, year, file_url)
            """).eq("user_id", user_id).order("download_date", desc=True).execute()
            
            # Enriquecer con autores de cada libro
            for download in response.data:
                if download.get("books"):
                    book_id = download["books"]["id"]
                    # Obtener autores del libro
                    authors_resp = self.supabase.table("book_authors").select("author_id").eq("book_id", book_id).execute()
                    author_ids = [a["author_id"] for a in authors_resp.data]
                    if author_ids:
                        authors = self.supabase.table("authors").select("*").in_("id", author_ids).execute()
                        download["books"]["authors"] = authors.data
                    else:
                        download["books"]["authors"] = []
            
            return response.data
        except Exception as e:
            print(f"Error obteniendo historial de descargas: {e}")
            return []
    
    def get_downloads_count(self, user_id):
        """
        Obtener la cantidad de descargas realizadas por el cliente
        """
        try:
            response = self.supabase.table("downloads").select("count", count="exact").eq("user_id", user_id).execute()
            return response.count if hasattr(response, 'count') else 0
        except Exception as e:
            print(f"Error obteniendo conteo de descargas: {e}")
            return 0
    
    def _enrich_books(self, books):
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

    