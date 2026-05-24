from typing import List, Dict, Any
from datetime import datetime

class Author:
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get("id")
        self.name = data.get("name", "")
        self.created_at = data.get("created_at")
        self.biography = data.get("biography", "")
        self.birth_year = data.get("birth_year")
        self.nationality = data.get("nationality", "")
        self.books = data.get("books", [])
    
    def get_details(self) -> str:
        """Obtiene una representación en texto de los detalles del autor"""
        books_str = ", ".join([book.get("title", "") for book in self.books]) if self.books else "Sin libros registrados"
        
        return f"""
        Nombre: {self.name}
        Nacionalidad: {self.nationality or "No especificada"}
        Año de nacimiento: {self.birth_year or "No especificado"}
        Biografía: {self.biography or "No disponible"}
        Libros: {books_str}
        """
    
    def search_by_name(self, name: str) -> bool:
        """Busca si el nombre del autor contiene el texto proporcionado"""
        return name.lower() in self.name.lower() if name else False
    
    def search_in_books(self, book_title: str) -> bool:
        """Busca si el autor ha escrito un libro con el título proporcionado"""
        if not book_title:
            return False
        for book in self.books:
            if book_title.lower() in book.get("title", "").lower():
                return True
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el autor a diccionario para JSON"""
        return {
            "id": self.id,
            "name": self.name,
            "biography": self.biography,
            "birth_year": self.birth_year,
            "nationality": self.nationality,
            "books": self.books
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Author':
        """Crea una instancia de Author desde un diccionario"""
        return cls(data)
    
    def add_book(self, book: Dict[str, Any]) -> None:
        """Agrega un libro a la lista del autor"""
        if book not in self.books:
            self.books.append(book)
    
    def remove_book(self, book_id: int) -> bool:
        """Elimina un libro de la lista del autor por su ID"""
        for i, book in enumerate(self.books):
            if book.get("id") == book_id:
                self.books.pop(i)
                return True
        return False
    
    def get_book_count(self) -> int:
        """Obtiene la cantidad de libros del autor"""
        return len(self.books)
    
    def __str__(self) -> str:
        return f"{self.name} ({self.get_book_count()} libros)"
    
    def __repr__(self) -> str:
        return f"<Author(id={self.id}, name='{self.name}', books={len(self.books)})>"