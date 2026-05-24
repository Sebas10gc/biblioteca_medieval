from typing import List, Dict, Any

class Category:
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get("id")
        self.name = data.get("name", "")
        self.description = data.get("description", "")
        self.books = data.get("books", [])
    
    def get_name(self) -> str:
        """Retorna el nombre de la categoría"""
        return self.name
    
    def get_details(self) -> str:
        """Obtiene una representación en texto de los detalles de la categoría"""
        books_str = ", ".join([book.get("title", "") for book in self.books]) if self.books else "Sin libros registrados"
        
        return f"""
        Categoría: {self.name}
        Descripción: {self.description or "No disponible"}
        Libros: {books_str}
        """
    
    def search_by_name(self, name: str) -> bool:
        """Busca si el nombre de la categoría contiene el texto proporcionado"""
        return name.lower() in self.name.lower() if name else False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte la categoría a diccionario para JSON"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "books": self.books
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Category':
        """Crea una instancia de Category desde un diccionario"""
        return cls(data)
    
    def add_book(self, book: Dict[str, Any]) -> None:
        """Agrega un libro a la lista de la categoría"""
        if book not in self.books:
            self.books.append(book)
    
    def remove_book(self, book_id: int) -> bool:
        """Elimina un libro de la lista de la categoría por su ID"""
        for i, book in enumerate(self.books):
            if book.get("id") == book_id:
                self.books.pop(i)
                return True
        return False
    
    def get_book_count(self) -> int:
        """Obtiene la cantidad de libros en la categoría"""
        return len(self.books)
    
    def __str__(self) -> str:
        return f"{self.name} ({self.get_book_count()} libros)"
    
    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}', books={len(self.books)})>"