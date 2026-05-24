from flask import Flask, render_template, request, redirect, session, url_for, abort, flash
from utils.supabase_client import supabase
from models.factory import UserFactoryProducer
from controllers.auth_controller import AuthController
from controllers.admin_controller import AdminController
from controllers.client_controller import ClientController
import os
from dotenv import load_dotenv
import json
import logging

load_dotenv()

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='views/templates', static_folder='views/static')
app.secret_key = os.urandom(24)

auth = AuthController(supabase)
admin_ctrl = AdminController(supabase)
client_ctrl = ClientController(supabase)

@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]
    user_data = auth.login(email, password)
    if user_data:
        factory = UserFactoryProducer.get_factory(user_data["user_type"])
        user = factory.create_user(user_data)
        session["user"] = {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "user_type": user.user_type
        }
        return redirect(url_for("dashboard"))
    return render_template("login.html", error="Credenciales inválidas")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        result = auth.register(request.form)
        if result:
            return redirect(url_for("home"))
        return render_template("register.html", error="Error al registrar usuario")
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("home"))
    user = session["user"]
    if user["user_type"] == "admin":
        return render_template("admin_dashboard.html", user=user)
    else:
        return render_template("client_dashboard.html", user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ========== RUTAS DE ADMIN ==========
@app.route("/admin/books")
def admin_books():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    books = admin_ctrl.get_all_books()
    authors = admin_ctrl.get_all_authors()
    categories = admin_ctrl.get_all_categories()
    return render_template("manage_books.html", books=books, authors=authors, categories=categories)

@app.route("/admin/books/add", methods=["POST"])
def add_book():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    book_data = {
        "title": request.form["title"],
        "isbn": request.form["isbn"],
        "year": int(request.form["year"]),
        "available": request.form.get("available") == "on",
        "file_url": request.form.get("file_url", "")
    }
    author_ids = request.form.getlist("authors")
    category_ids = request.form.getlist("categories")
    admin_ctrl.add_book(book_data, author_ids, category_ids)
    return redirect(url_for("admin_books"))

@app.route("/admin/books/edit/<int:book_id>", methods=["POST"])
def edit_book(book_id):
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    book_data = {
        "title": request.form["title"],
        "isbn": request.form["isbn"],
        "year": int(request.form["year"]),
        "available": request.form.get("available") == "on",
        "file_url": request.form.get("file_url", "")
    }
    author_ids = request.form.getlist("authors")
    category_ids = request.form.getlist("categories")
    admin_ctrl.update_book(book_id, book_data, author_ids, category_ids)
    return redirect(url_for("admin_books"))

@app.route("/admin/books/delete/<int:book_id>")
def delete_book(book_id):
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    admin_ctrl.delete_book(book_id)
    return redirect(url_for("admin_books"))

@app.route("/admin/authors")
def admin_authors():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    authors = admin_ctrl.get_all_authors()
    return render_template("manage_authors.html", authors=authors)

@app.route("/admin/authors/add", methods=["POST"])
def add_author():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    admin_ctrl.add_author(request.form["name"])
    return redirect(url_for("admin_authors"))

@app.route("/admin/authors/edit/<int:author_id>", methods=["POST"])
def edit_author(author_id):
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    admin_ctrl.update_author(author_id, request.form["name"])
    return redirect(url_for("admin_authors"))

@app.route("/admin/authors/delete/<int:author_id>")
def delete_author(author_id):
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    admin_ctrl.delete_author(author_id)
    return redirect(url_for("admin_authors"))

@app.route("/admin/categories")
def admin_categories():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    categories = admin_ctrl.get_all_categories()
    return render_template("manage_categories.html", categories=categories)

@app.route("/admin/categories/add", methods=["POST"])
def add_category():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    admin_ctrl.add_category(request.form["name"])
    return redirect(url_for("admin_categories"))

@app.route("/admin/categories/edit/<int:category_id>", methods=["POST"])
def edit_category(category_id):
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    admin_ctrl.update_category(category_id, request.form["name"])
    return redirect(url_for("admin_categories"))

@app.route("/admin/categories/delete/<int:category_id>")
def delete_category(category_id):
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    admin_ctrl.delete_category(category_id)
    return redirect(url_for("admin_categories"))

# ========== RUTAS DE CLIENTE ==========
@app.route("/client/books")
def client_books():
    if session.get("user", {}).get("user_type") != "client":
        return redirect(url_for("home"))
    books = client_ctrl.get_available_books()
    return render_template("books_list.html", books=books)

@app.route("/client/search")
def client_search():
    if session.get("user", {}).get("user_type") != "client":
        return redirect(url_for("home"))
    query = request.args.get("q", "")
    search_type = request.args.get("type", "title")
    
    if search_type == "author":
        books = client_ctrl.search_by_author(query)
    elif search_type == "category":
        books = client_ctrl.search_by_category(query)
    else:
        books = client_ctrl.search_by_title(query)
    
    return render_template("books_list.html", books=books, search_query=query, search_type=search_type)

@app.route("/client/book/<int:book_id>")
def book_detail(book_id):
    if session.get("user", {}).get("user_type") != "client":
        return redirect(url_for("home"))
    book = client_ctrl.get_book_details(book_id)
    if not book:
        abort(404)
    return render_template("book_detail.html", book=book)

@app.route("/client/reserve/<int:book_id>", methods=["POST"])
def reserve_book(book_id):
    if session.get("user", {}).get("user_type") != "client":
        return redirect(url_for("home"))
    result = client_ctrl.reserve_book(book_id, session["user"]["id"])
    return result

@app.route("/client/my-reservations")
def my_reservations():
    if session.get("user", {}).get("user_type") != "client":
        return redirect(url_for("home"))
    
    user_id = session["user"]["id"]
    reservations = client_ctrl.get_my_reservations(user_id)
    return render_template("my_reservations.html", reservations=reservations, user=session["user"])

@app.route("/client/cancel-reservation/<int:reservation_id>", methods=["POST"])
def cancel_reservation(reservation_id):
    if session.get("user", {}).get("user_type") != "client":
        return {"success": False, "message": "No autorizado"}, 403
    
    user_id = session["user"]["id"]
    result = client_ctrl.cancel_reservation(reservation_id, user_id)
    return result

# ========== RUTA DE DESCARGA PARA CLIENTE (ÚNICA) ==========
@app.route("/client/download/<int:book_id>")
def client_download_book(book_id):
    if session.get("user", {}).get("user_type") != "client":
        return redirect(url_for("home"))
    
    user_id = session["user"]["id"]
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent')
    
    file_url = client_ctrl.download_book(book_id, user_id, ip_address, user_agent)
    if file_url:
        return redirect(file_url)
    return "Archivo no disponible", 404

# ========== RUTAS DE ADMIN PARA RESERVAS Y DESCARGAS ==========
@app.route("/admin/reservations")
def admin_reservations():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    
    reservations = admin_ctrl.get_all_reservations()
    summary = admin_ctrl.get_reservations_summary()
    return render_template("admin_reservations.html", reservations=reservations, summary=summary, user=session["user"])

@app.route("/admin/downloads")
def admin_downloads():
    if session.get("user", {}).get("user_type") != "admin":
        return redirect(url_for("home"))
    
    downloads = admin_ctrl.get_all_downloads()
    summary = admin_ctrl.get_downloads_summary()
    return render_template("admin_downloads.html", downloads=downloads, summary=summary, user=session["user"])

# ========== API Y UTILIDADES ==========
@app.route("/admin/stats")
def admin_stats():
    """API para obtener estadísticas del sistema"""
    if session.get("user", {}).get("user_type") != "admin":
        return {"error": "No autorizado"}, 403
    
    try:
        # Contar libros totales
        books_total = supabase.table("books").select("count", count="exact").execute()
        # Contar libros disponibles
        books_available = supabase.table("books").select("count", count="exact").eq("available", True).execute()
        # Contar autores
        authors_total = supabase.table("authors").select("count", count="exact").execute()
        # Contar categorías
        categories_total = supabase.table("categories").select("count", count="exact").execute()
        
        stats = {
            "total_books": books_total.count if hasattr(books_total, 'count') else 0,
            "available_books": books_available.count if hasattr(books_available, 'count') else 0,
            "total_authors": authors_total.count if hasattr(authors_total, 'count') else 0,
            "total_categories": categories_total.count if hasattr(categories_total, 'count') else 0
        }
        return stats
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        return {"error": str(e)}, 500

@app.template_filter('escapejs')
def escapejs_filter(s):
    """Escapa texto para usar en JavaScript"""
    if not s:
        return ''
    from markupsafe import Markup
    return Markup(json.dumps(str(s))[1:-1])

if __name__ == "__main__":
    app.run(debug=True)