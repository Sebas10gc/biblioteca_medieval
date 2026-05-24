from typing import List, Dict, Any
from datetime import datetime

class Book:
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get("id")
        self.title = data.get("title", "")
        self.isbn = data.get("isbn", "")
        self.year = data.get("year", 0)
        self.available = data.get("available", True)
        self.file_url = data.get("file_url", "")
        self.created_at = data.get("created_at")
        self.authors = data.get("authors", [])
        self.categories = data.get("categories", [])
    
    def get_details(self) -> str:
        """Obtiene una representación en texto de los detalles del libro"""
        authors_str = ", ".join([author.get("name", "") for author in self.authors]) if self.authors else "Sin autor"
        categories_str = ", ".join([category.get("name", "") for category in self.categories]) if self.categories else "Sin categoría"
        
        return f"""
        Título: {self.title}
        ISBN: {self.isbn}
        Año: {self.year}
        Autores: {authors_str}
        Categorías: {categories_str}
        Disponible: {"Sí" if self.available else "No"}
        """
    
    def search_by_title(self, title: str) -> bool:
        """Busca si el título contiene el texto proporcionado"""
        return title.lower() in self.title.lower() if title else False
    
    def search_by_author(self, author_name: str) -> bool:
        """Busca si alguno de los autores coincide con el nombre proporcionado"""
        if not author_name:
            return False
        for author in self.authors:
            if author_name.lower() in author.get("name", "").lower():
                return True
        return False
    
    def search_by_category(self, category_name: str) -> bool:
        """Busca si alguna de las categorías coincide con el nombre proporcionado"""
        if not category_name:
            return False
        for category in self.categories:
            if category_name.lower() in category.get("name", "").lower():
                return True
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el libro a diccionario para JSON"""
        return {
            "id": self.id,
            "title": self.title,
            "isbn": self.isbn,
            "year": self.year,
            "available": self.available,
            "file_url": self.file_url,
            "authors": self.authors,
            "categories": self.categories
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Book':
        """Crea una instancia de Book desde un diccionario"""
        return cls(data)
    
    def is_available_for_reserve(self) -> bool:
        """Verifica si el libro está disponible para reserva"""
        return self.available
    
    def get_file_name(self) -> str:
        """Obtiene el nombre del archivo PDF"""
        if self.file_url:
            return self.file_url.split("/")[-1]
        return f"{self.title.replace(' ', '_')}.pdf"
    
    def __str__(self) -> str:
        return f"{self.title} ({self.year}) - ISBN: {self.isbn}"
    
    def __repr__(self) -> str:
        return f"<Book(id={self.id}, title='{self.title}', available={self.available})>"