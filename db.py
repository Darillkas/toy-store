import sqlite3
import os

DB_PATH = "store.db"

def init_database():
    """Автоматически создает базу данных при первом запуске"""
    if os.path.exists(DB_PATH):
        print("База данных уже существует")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    #Таблица пользователей
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            full_name TEXT NOT NULL,
            login TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')
    
    #Табица товаров
    cursor.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT,
            description TEXT,
            manufacturer TEXT,
            supplier TEXT,
            price REAL NOT NULL CHECK (price >= 0),
            unit TEXT DEFAULT 'шт.',
            stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
            discount INTEGER DEFAULT 0 CHECK (discount >= 0 AND discount <= 100)
        )
    ''')
    
    #Таблица поставщиков
    cursor.execute('''
        CREATE TABLE suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Таблица категорий
    cursor.execute('''
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Пункты выдачи
    cursor.execute('''
        CREATE TABLE pickup_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address TEXT NOT NULL UNIQUE
        )
    ''')
    
    # Заказы
    cursor.execute('''
        CREATE TABLE orders (
            order_number INTEGER PRIMARY KEY AUTOINCREMENT,
            order_date DATE NOT NULL,
            delivery_date DATE,
            pickup_point_id INTEGER NOT NULL,
            customer_full_name TEXT NOT NULL,
            pickup_code TEXT UNIQUE,
            order_status TEXT NOT NULL,
            FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id)
        )
    ''')
    
    # Товары в заказе
    cursor.execute('''
        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number INTEGER NOT NULL,
            product_article TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            FOREIGN KEY (order_number) REFERENCES orders(order_number),
            FOREIGN KEY (product_article) REFERENCES products(article)
        )
    ''')
    
    #Данные
    
    # Пользователи
    users = [
        ('Администратор', 'Иванов Иван Иванович', 'admin', 'admin123'),
        ('Менеджер', 'Петрова Анна Сергеевна', 'manager', 'manager123'),
        ('Клиент', 'Сидоров Петр Алексеевич', 'client', 'client123'),
        ('Гость', 'Гостевой доступ', 'guest', '')
    ]
    for user in users:
        cursor.execute("INSERT INTO users (role, full_name, login, password) VALUES (?, ?, ?, ?)", user)
    
    # Категории
    categories = ['Конструкторы', 'Мягкие игрушки', 'Настольные игры', 'Развивающие', 'Машинки', 'Куклы']
    for cat in categories:
        cursor.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (cat,))
    
    # Поставщики
    suppliers = ['ООО "Детский мир"', 'ИП "Игрушки+"', 'ООО "Тойс"', 'ЗАО "Детство"', 'ООО "Мир игр"']
    for sup in suppliers:
        cursor.execute("INSERT OR IGNORE INTO suppliers (name) VALUES (?)", (sup,))
    
    # Пункты выдачи
    points = [
        'г. Москва, ул. Тверская, д. 15',
        'г. Санкт-Петербург, Невский пр-т, д. 28',
        'г. Новосибирск, Красный пр-т, д. 50'
    ]
    for point in points:
        cursor.execute("INSERT OR IGNORE INTO pickup_points (address) VALUES (?)", (point,))
    
    # Товары
    products = [
        ('TOY001', 'Конструктор LEGO City', 'Конструкторы', 'Большой набор для строительства города', 'LEGO', 'ООО "Детский мир"', 4999.99, 'шт.', 15, 10),
        ('TOY002', 'Мишка Тедди', 'Мягкие игрушки', 'Плюшевый мишка 50 см', 'Teddy Co', 'ИП "Игрушки+"', 2500.00, 'шт.', 8, 5),
        ('TOY003', 'Монополия', 'Настольные игры', 'Классическая экономическая игра', 'Hasbro', 'ООО "Тойс"', 1800.00, 'шт.', 12, 20),
        ('TOY004', 'Развивающий планшет', 'Развивающие', 'Обучающий планшет для детей', 'BabySmart', 'ЗАО "Детство"', 3500.00, 'шт.', 0, 0),
        ('TOY005', 'Машинка на радиоуправлении', 'Машинки', 'Спортивный автомобиль', 'RC Cars', 'ООО "Мир игр"', 3200.00, 'шт.', 20, 15),
        ('TOY006', 'Кукла Барби', 'Куклы', 'Кукла с аксессуарами', 'Mattel', 'ООО "Детский мир"', 2200.00, 'шт.', 10, 8),
        ('TOY007', 'Конструктор металлический', 'Конструкторы', 'Для уроков труда', 'Юный техник', 'ИП "Игрушки+"', 850.00, 'шт.', 30, 0),
        ('TOY008', 'Пазл 1000 деталей', 'Настольные игры', 'Пазл с видом города', 'Step Puzzle', 'ЗАО "Детство"', 450.00, 'шт.', 25, 0),
        ('TOY009', 'Робот трансформер', 'Развивающие', 'Робот который превращается в машинку', 'Transformers', 'ООО "Мир игр"', 5200.00, 'шт.', 7, 25),
        ('TOY010', 'Набор для песочницы', 'Развивающие', 'Ведро, лопатка, формочки', 'Полесье', 'ООО "Детский мир"', 350.00, 'набор', 50, 0),
    ]
    for prod in products:
        cursor.execute('''
            INSERT OR IGNORE INTO products 
            (article, name, category, description, manufacturer, supplier, price, unit, stock_quantity, discount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', prod)
    
    # Добавляем пример заказа
    cursor.execute('''
        INSERT INTO orders (order_date, pickup_point_id, customer_full_name, pickup_code, order_status)
        VALUES (date('now'), 1, 'Иванов Петр Сидорович', 'ABC123', 'В обработке')
    ''')
    
    # Добавляем товар в заказ 
    cursor.execute('''
        INSERT INTO order_items (order_number, product_article, quantity)
        VALUES (1, 'TOY001', 2)
    ''')
    
    conn.commit()
    conn.close()
    print("База данных создана!")

# Инициализируем БД
init_database()

def get_conn():
    """Получает соединение с базой данных"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Авторизайия

def auth_user(login, password):
    """Проверка логина и пароля пользователя"""
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT id, role, full_name FROM users WHERE login=? AND password=?",
            (login, password)
        )
        return cur.fetchone()

# Получение данных

def get_suppliers():
    """Получает список всех поставщиков"""
    with get_conn() as conn:
        return [r[0] for r in conn.execute("SELECT name FROM suppliers ORDER BY name")]

def get_categories():
    """Получает список всех категорий"""
    with get_conn() as conn:
        return [r[0] for r in conn.execute("SELECT name FROM categories ORDER BY name")]

def get_products(search="", supplier="", sort_by="", sort_order="asc"):
    """
    Получает список товаров с фильтрацией и сортировкой
    
    Параметры:
    - search: текст для поиска
    - supplier: фильтр по поставщику
    - sort_by: поле для сортировки ('stock_quantity' или 'price')
    - sort_order: порядок ('asc' или 'desc')
    """
    with get_conn() as conn:
        sql = "SELECT * FROM products WHERE 1=1"
        params = []
        
        
        if search:
            sql += " AND (name LIKE ? OR article LIKE ? OR description LIKE ? OR category LIKE ? OR manufacturer LIKE ? OR supplier LIKE ?)"
            search_param = f"%{search}%"
            params += [search_param] * 6
        
        
        if supplier and supplier != "Все поставщики":
            sql += " AND supplier = ?"
            params.append(supplier)
        
        
        if sort_by:
            if sort_by == "stock_quantity":
                sql += f" ORDER BY stock_quantity {sort_order}"
            elif sort_by == "price":
                sql += f" ORDER BY price {sort_order}"
            else:
                sql += " ORDER BY name"
        else:
            sql += " ORDER BY name"
        
        return [dict(row) for row in conn.execute(sql, params)]

def get_product_by_article(article):
    """Получает товар по артикулу"""
    with get_conn() as conn:
        return conn.execute("SELECT * FROM products WHERE article = ?", (article,)).fetchone()

def product_in_orders(article):
    """Проверяет, есть ли товар в заказах"""
    with get_conn() as conn:
        return conn.execute("SELECT 1 FROM order_items WHERE product_article=? LIMIT 1", (article,)).fetchone() is not None



def add_product(data):
    """
    Добавляет новый товар
    Возвращает (успех, сообщение)
    """
    try:
        with get_conn() as conn:
            # Проверка уникальности артикула
            existing = conn.execute("SELECT 1 FROM products WHERE article=?", (data['article'],)).fetchone()
            if existing:
                return False, "Товар с таким артикулом уже существует"
            
            conn.execute("""
                INSERT INTO products 
                (article, name, category, description, manufacturer, supplier, 
                 price, unit, stock_quantity, discount)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['article'], data['name'], data['category'], data['description'],
                data['manufacturer'], data['supplier'], data['price'], data['unit'],
                data['stock_quantity'], data['discount']
            ))
            conn.commit()
            return True, "Товар успешно добавлен"
    except Exception as e:
        return False, f"Ошибка: {str(e)}"

# Обновление

def update_product(article, data):
    """Обновляет данные товара"""
    try:
        with get_conn() as conn:
            conn.execute("""
                UPDATE products 
                SET name=?, category=?, description=?, manufacturer=?, supplier=?,
                    price=?, unit=?, stock_quantity=?, discount=?
                WHERE article=?
            """, (
                data['name'], data['category'], data['description'],
                data['manufacturer'], data['supplier'], data['price'], data['unit'],
                data['stock_quantity'], data['discount'], article
            ))
            conn.commit()
            return True, "Товар успешно обновлен"
    except Exception as e:
        return False, f"Ошибка: {str(e)}"

# Удаление

def delete_product(article):
    """
    Удаляет товар (если нет в заказах)
    Возвращает (успех, сообщение)
    """
    with get_conn() as conn:
        
        if product_in_orders(article):
            return False, "Нельзя удалить товар, который присутствует в заказах!"
        
        # Удаление товара
        conn.execute("DELETE FROM products WHERE article=?", (article,))
        conn.commit()
        return True, "Товар успешно удален"


def get_photo_url(article):
    """Возвращает путь к фото или заглушку"""
    # Словарь соответствия артикул -> номер файла
    photo_map = {
        'PMEZMH': '1.jpg',
        'BPV4MM': '2.jpg',
        'JVL42J': '3.jpg',
        'F895RB': '4.jpg',
        '3XBOTN': '5.jpg',
        '3L7RCZ': '6.jpg',
        'S72AM3': '7.jpg',
        '2G3280': '8.jpg',
        'MIO8YV': '9.jpg',
        'UER2QD': '10.jpg',
    }
    
    # Получаем имя файла по артикулу
    filename = photo_map.get(article)
    if filename:
        
        static_dir = os.path.join(os.path.dirname(__file__), "static")
        photo_path = os.path.join(static_dir, filename)
        
        
        if os.path.exists(photo_path):
            return photo_path
    
    # Если нет фото - возвращаем заглушку
    placeholder_path = os.path.join(os.path.dirname(__file__), "static", "placeholder.png")
    if os.path.exists(placeholder_path):
        return placeholder_path
    
    
    return None