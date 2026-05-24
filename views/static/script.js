// Funciones globales para la biblioteca digital

// Mostrar notificaciones
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        background: ${type === 'success' ? '#27ae60' : '#e74c3c'};
        color: white;
        border-radius: 5px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 3000);
}

// Reservar libro
function reserveBook(bookId) {
    if (!confirm('¿Estás seguro de que deseas reservar este libro?')) {
        return;
    }
    
    fetch(`/client/reserve/${bookId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(data.message, 'success');
            setTimeout(() => {
                location.reload();
            }, 1500);
        } else {
            showNotification(data.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error al reservar el libro', 'error');
    });
}

// Descargar libro
function downloadBook(bookId, title) {
    if (confirm(`¿Deseas descargar "${title}"?`)) {
        window.location.href = `/client/download/${bookId}`;
        showNotification(`Descargando "${title}"...`, 'success');
    }
}

// Buscar libros con AJAX
function searchBooksLive() {
    const searchInput = document.getElementById('search-input');
    const searchType = document.getElementById('search-type');
    const resultsDiv = document.getElementById('search-results');
    
    if (!searchInput || !searchType || !resultsDiv) return;
    
    const query = searchInput.value.trim();
    
    if (query.length < 2) {
        resultsDiv.innerHTML = '';
        return;
    }
    
    fetch(`/client/search?q=${encodeURIComponent(query)}&type=${searchType.value}`)
        .then(response => response.text())
        .then(html => {
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = html;
            const booksGrid = tempDiv.querySelector('.books-grid');
            if (booksGrid) {
                resultsDiv.innerHTML = booksGrid.innerHTML;
            } else {
                resultsDiv.innerHTML = '<p>No se encontraron resultados</p>';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            resultsDiv.innerHTML = '<p>Error al buscar</p>';
        });
}

// Validar formularios
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;
    
    const inputs = form.querySelectorAll('input[required], select[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.style.borderColor = '#e74c3c';
            isValid = false;
            
            // Mostrar mensaje de error
            const errorMsg = input.nextElementSibling;
            if (!errorMsg || !errorMsg.classList.contains('error-message')) {
                const msg = document.createElement('span');
                msg.className = 'error-message';
                msg.style.color = '#e74c3c';
                msg.style.fontSize = '0.8rem';
                msg.textContent = 'Este campo es requerido';
                input.parentNode.insertBefore(msg, input.nextSibling);
            }
        } else {
            input.style.borderColor = '#ddd';
            const errorMsg = input.nextElementSibling;
            if (errorMsg && errorMsg.classList.contains('error-message')) {
                errorMsg.remove();
            }
        }
    });
    
    return isValid;
}

// Confirmar eliminación
function confirmDelete(itemName, itemType = 'libro') {
    return confirm(`¿Estás seguro de que deseas eliminar este ${itemType} "${itemName}"? Esta acción no se puede deshacer.`);
}

// Filtrar lista de libros
// Filtrar libros con diferentes modos de búsqueda
function filterBooks() {
    const searchTerm = document.getElementById('searchBook').value.toLowerCase().trim();
    const searchMode = document.getElementById('searchMode')?.value || 'prefix';
    const availability = document.getElementById('filterAvailability').value;
    const rows = document.querySelectorAll('#booksTable .book-row');
    
    if (!rows.length) return;
    
    rows.forEach(row => {
        // Obtener el título desde el atributo data-title
        const title = row.getAttribute('data-title') || '';
        
        // Búsqueda según el modo seleccionado
        let matchesSearch = true;
        if (searchTerm !== '') {
            switch(searchMode) {
                case 'prefix':
                    // Modo 1: El título COMIENZA con el término
                    matchesSearch = title.startsWith(searchTerm);
                    break;
                    
                case 'word':
                    // Modo 2: Alguna palabra COMIENZA con el término
                    const words = title.split(/\s+/);
                    matchesSearch = words.some(word => word.startsWith(searchTerm));
                    break;
                    
                case 'contains':
                    // Modo 3: El título CONTIENE el término
                    matchesSearch = title.includes(searchTerm);
                    break;
                    
                default:
                    matchesSearch = title.includes(searchTerm);
            }
        }
        
        // Filtro por disponibilidad
        const available = row.getAttribute('data-available') === 'true';
        let matchesAvailability = true;
        if (availability === 'available') matchesAvailability = available;
        if (availability === 'unavailable') matchesAvailability = !available;
        
        // Mostrar u ocultar la fila
        if (matchesSearch && matchesAvailability) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

// Cargar estadísticas (para admin)
function loadStats() {
    fetch('/admin/stats')
        .then(response => response.json())
        .then(data => {
            const statsDiv = document.getElementById('stats-container');
            if (statsDiv && data) {
                statsDiv.innerHTML = `
                    <div class="stat-card">
                        <h4>Total Libros</h4>
                        <p>${data.total_books || 0}</p>
                    </div>
                    <div class="stat-card">
                        <h4>Libros Disponibles</h4>
                        <p>${data.available_books || 0}</p>
                    </div>
                    <div class="stat-card">
                        <h4>Total Autores</h4>
                        <p>${data.total_authors || 0}</p>
                    </div>
                    <div class="stat-card">
                        <h4>Total Categorías</h4>
                        <p>${data.total_categories || 0}</p>
                    </div>
                `;
            }
        })
        .catch(error => console.error('Error loading stats:', error));
}

// Alternar modo oscuro
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('darkMode', isDark);
    
    const icon = document.querySelector('#dark-mode-toggle i');
    if (icon) {
        icon.className = isDark ? 'fas fa-sun' : 'fas fa-moon';
    }
}

// Cargar modo oscuro guardado
function loadDarkMode() {
    const isDark = localStorage.getItem('darkMode') === 'true';
    if (isDark) {
        document.body.classList.add('dark-mode');
        const icon = document.querySelector('#dark-mode-toggle i');
        if (icon) icon.className = 'fas fa-sun';
    }
}

// Manejar selección múltiple
function handleMultiSelect(selectId) {
    const select = document.getElementById(selectId);
    if (!select) return;
    
    select.addEventListener('change', function() {
        const selectedOptions = Array.from(this.selectedOptions).map(opt => opt.text);
        const displayDiv = document.getElementById(`${selectId}-display`);
        if (displayDiv) {
            displayDiv.textContent = selectedOptions.join(', ');
        }
    });
}

// Animaciones al hacer scroll
function handleScrollAnimations() {
    const elements = document.querySelectorAll('.fade-in');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1 });
    
    elements.forEach(element => {
        observer.observe(element);
    });
}

// Inicializar tooltips
function initTooltips() {
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(element => {
        element.addEventListener('mouseenter', (e) => {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = element.dataset.tooltip;
            tooltip.style.cssText = `
                position: absolute;
                background: #333;
                color: white;
                padding: 5px 10px;
                border-radius: 5px;
                font-size: 12px;
                z-index: 1000;
                white-space: nowrap;
            `;
            document.body.appendChild(tooltip);
            
            const rect = element.getBoundingClientRect();
            tooltip.style.top = `${rect.top - tooltip.offsetHeight - 5}px`;
            tooltip.style.left = `${rect.left + (rect.width - tooltip.offsetWidth) / 2}px`;
            
            element.addEventListener('mouseleave', () => {
                tooltip.remove();
            }, { once: true });
        });
    });
}

// Validar ISBN en tiempo real
function validateISBN(input) {
    const isbn = input.value.replace(/[\s-]/g, '');
    const isValid = isbn.length === 10 || isbn.length === 13;
    
    if (isValid) {
        input.style.borderColor = '#27ae60';
        const checkIcon = input.nextElementSibling;
        if (checkIcon && checkIcon.classList.contains('isbn-check')) {
            checkIcon.innerHTML = '✓';
            checkIcon.style.color = '#27ae60';
        }
    } else {
        input.style.borderColor = '#e74c3c';
        const checkIcon = input.nextElementSibling;
        if (checkIcon && checkIcon.classList.contains('isbn-check')) {
            checkIcon.innerHTML = '✗';
            checkIcon.style.color = '#e74c3c';
        }
    }
    
    return isValid;
}

// Paginación dinámica
class Paginator {
    constructor(itemsPerPage = 10) {
        this.itemsPerPage = itemsPerPage;
        this.currentPage = 1;
        this.items = [];
    }
    
    setItems(items) {
        this.items = items;
        this.currentPage = 1;
        this.render();
    }
    
    render() {
        const start = (this.currentPage - 1) * this.itemsPerPage;
        const end = start + this.itemsPerPage;
        const pageItems = this.items.slice(start, end);
        
        const container = document.getElementById('paginated-content');
        if (container) {
            container.innerHTML = '';
            pageItems.forEach(item => {
                container.appendChild(item);
            });
        }
        
        this.renderPagination();
    }
    
    renderPagination() {
        const totalPages = Math.ceil(this.items.length / this.itemsPerPage);
        const paginationDiv = document.getElementById('pagination');
        if (!paginationDiv) return;
        
        paginationDiv.innerHTML = '';
        
        for (let i = 1; i <= totalPages; i++) {
            const button = document.createElement('button');
            button.textContent = i;
            button.className = i === this.currentPage ? 'active' : '';
            button.onclick = () => {
                this.currentPage = i;
                this.render();
            };
            paginationDiv.appendChild(button);
        }
    }
}

// Event listeners cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    // Cargar modo oscuro
    loadDarkMode();
    
    // Inicializar tooltips
    initTooltips();
    
    // Configurar validación de formularios
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(this.id)) {
                e.preventDefault();
            }
        });
    });
    
    // Configurar búsqueda en vivo
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', debounce(searchBooksLive, 300));
    }
    
    // Configurar filtro de libros
    const filterInput = document.getElementById('filter-books');
    if (filterInput) {
        filterInput.addEventListener('input', filterBooks);
    }
    
    // Configurar selectores múltiples
    handleMultiSelect('authors');
    handleMultiSelect('categories');
    
    // Animar elementos al hacer scroll
    handleScrollAnimations();
});

// Función debounce para optimizar búsquedas
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Filtrar libros POR PREFIJO (desde el inicio del título)


// Agregar estilos CSS para animaciones
const styleSheet = document.createElement("style");
styleSheet.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .fade-in {
        opacity: 0;
        transform: translateY(20px);
        transition: opacity 0.5s ease, transform 0.5s ease;
    }
    
    .fade-in.visible {
        opacity: 1;
        transform: translateY(0);
    }
    
    .dark-mode {
        background: #1a1a1a;
        color: #f0f0f0;
    }
    
    .dark-mode main {
        background: #2d2d2d;
        color: #f0f0f0;
    }
    
    .dark-mode .book-card,
    .dark-mode .menu-card,
    .dark-mode .detail-section,
    .dark-mode .add-form {
        background: #3d3d3d;
        color: #f0f0f0;
    }
    
    .stat-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    
    .dark-mode .stat-card {
        background: #4d4d4d;
    }
    
    .stat-card h4 {
        margin: 0 0 0.5rem 0;
        font-size: 0.9rem;
        color: #666;
    }
    
    .dark-mode .stat-card h4 {
        color: #ccc;
    }
    
    .stat-card p {
        margin: 0;
        font-size: 1.5rem;
        font-weight: bold;
        color: #3498db;
    }
    
    #pagination {
        display: flex;
        justify-content: center;
        gap: 0.5rem;
        margin-top: 2rem;
    }
    
    #pagination button {
        padding: 0.5rem 1rem;
        background: #f0f0f0;
        border: 1px solid #ddd;
        cursor: pointer;
    }
    
    #pagination button.active {
        background: #3498db;
        color: white;
        border-color: #3498db;
    }
    
    .tooltip {
        pointer-events: none;
    }
`;
document.head.appendChild(styleSheet);