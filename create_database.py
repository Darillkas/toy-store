import sqlite3
import os
import re
from datetime import datetime

DB_PATH = "store.db"

def create_database():
    """Создает базу данных и импортирует данные из файлов"""
    
    # Удаляем старую БД если есть
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    
    
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            full_name TEXT NOT NULL,
            login TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')
    
    # Таблица поставщиков
    cursor.execute('''
        CREATE TABLE suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')
    
    # Таблица категорий
    cursor.execute('''
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')
    
    # Таблица товаров
    cursor.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            unit TEXT DEFAULT 'шт.',
            price REAL NOT NULL CHECK (price >= 0),
            supplier TEXT,
            manufacturer TEXT,
            category TEXT,
            discount INTEGER DEFAULT 0 CHECK (discount >= 0 AND discount <= 100),
            stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
            description TEXT,
            photo_url TEXT,
            FOREIGN KEY (supplier) REFERENCES suppliers(name) ON DELETE SET NULL
        )
    ''')
    
    # Таблица пунктов выдачи
    cursor.execute('''
        CREATE TABLE pickup_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address TEXT NOT NULL UNIQUE
        )
    ''')
    
    # Таблица заказов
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
    
    # Таблица товаров в заказе
    cursor.execute('''
        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number INTEGER NOT NULL,
            product_article TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            FOREIGN KEY (order_number) REFERENCES orders(order_number) ON DELETE CASCADE,
            FOREIGN KEY (product_article) REFERENCES products(article) ON DELETE RESTRICT
        )
    ''')
    
    
    
    print("Импорт данных")
    
    #Импорт поставщиков
    suppliers_data = [
        'Pikeshop', 'Playbig', 'Knauf', 'CHILITOY', 'Vinylon'
    ]
    for sup in suppliers_data:
        cursor.execute("INSERT INTO suppliers (name) VALUES (?)", (sup,))
    print(f"Поставщики: {len(suppliers_data)}")
    
    #Импорт категорий
    categories_data = [
        'Игровой набор', 'Конструктор', 'Детский музыкальный инструмент', 'Машинка'
    ]
    for cat in categories_data:
        cursor.execute("INSERT INTO categories (name) VALUES (?)", (cat,))
    print(f"Категории: {len(categories_data)}")
    
    # Импорт товаров
    products_data = [
        ('PMEZMH', 'Детский игровой набор машинок Щенячий патруль / Dogs mini . 9 героев + 9 инерфионных машинок', 'шт.', 1414, 'Pikeshop', 'ABSпластик', 'Игровой набор', 22, 50, 'Детский набор машинок с героями мультсериала «Щенячий патруль» подойдет как для мальчиков, так и для девочек. В детский набор входит 9 фигурок щенков спасателей.', '1.jpg'),
        ('BPV4MM', 'Конструктор Гарри Поттер Сова Букля 630 деталей совместим с lego harry potter, лего совместимый)', 'шт.', 771, 'Playbig', 'ABSпластик', 'Конструктор', 15, 26, 'Коллекционная модель Букля состоит из множества потрясающих элементов, а также специального механизма внутри. С его помощью можно плавно поднимать-опускать крылья птицы.', '2.jpg'),
        ('JVL42J', 'Музыкальные инструменты для детей, ксилофон, барабаны, развивающие игрушки, игрушки для детей', 'шт.', 2750, 'Playbig', 'BambiniFelici', 'Детский музыкальный инструмент', 15, 0, 'Откройте мир музыки для вашего ребенка с этой уникальной игрушкой! Это многофункциональное музыкальное чудо объединяет в себе всё, что нужно для творческого развития.', '3.jpg'),
        ('F895RB', 'Машинка игрушка диско шар светящаяся музыкальная', 'шт.', 368, 'Knauf', 'ABSпластик', 'Машинка', 6, 7, 'Светящаяся музыкальная машина с диско шаром переливается разными цветами, играет ритмичные мелодии, объезжает препятствия и крутится, поэтому с ней точно не будет скучно.', '4.jpg'),
        ('3XBOTN', 'Игровой набор Hot Wheels Action Loop Cyclone Challenge Track, с машинкой и удобным хранением, HTK16', 'шт.', 3426, 'Knauf', 'BambiniFelici', 'Игровой набор', 10, 21, 'Игровой набор Hot Wheels Action Loop Cyclone Challenge Track - это уникальная игра, которая позволит вам испытать себя и своих друзей в скорости и ловкости.', '5.jpg'),
        ('3L7RCZ', 'Игровой набор с деревянными машинками Стройплощадка Кран-Паркс, Junion', 'шт.', 7400, 'Knauf', 'Junion', 'Игровой набор', 15, 0, 'Игровой набор «Стройплощадка Кран-Паркс Junion» — это большая игрушечная парковка с деревянными машинками и настоящим подъёмным краном.', '6.jpg'),
        ('S72AM3', 'Синтезатор детский с микрофоном 61 клавиша', 'шт.', 1749, 'CHILITOY', 'Junion', 'Детский музыкальный инструмент', 10, 35, 'Откройте для ребенка дверь в мир музыки с детским синтезатором! Этот компактный инструмент с микрофоном станет верным другом для юных музыкантов.', '7.jpg'),
        ('2G3280', 'Деревянный игровой набор JUNION Стройплощадка "Кран-Паркс" с подъёмным, строительным краном и машинками, 18 предметов, подвижные элементы', 'шт.', 1624, 'Vinylon', 'Junion', 'Игровой набор', 9, 20, 'Игровой набор «Стройплощадка Кран-Паркс Junion» — это большая игрушечная парковка с деревянными машинками и настоящим подъёмным краном.', '8.jpg'),
        ('MIO8YV', 'Музыкальная игрушка интерактивная Пульт, детский прорезыватель для малышей', 'шт.', 305, 'Vinylon', 'BambiniFelici', 'Детский музыкальный инструмент', 9, 31, 'Музыкальная игрушка интерактивная Пульт, детский прорезыватель для малышей', '9.jpg'),
        ('UER2QD', 'Большой набор опытов и экспериментов для детей 14 в 1', 'шт.', 2506, 'Vinylon', 'BambiniFelici', 'Игровой набор', 8, 27, 'Большой набор опытов и экспериментов для детей 14 в 1', '10.jpg'),
    ]
    for prod in products_data:
        cursor.execute('''
            INSERT INTO products 
            (article, name, unit, price, supplier, manufacturer, category, discount, stock_quantity, description, photo_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', prod)
    print(f"Товары: {len(products_data)}")
    
    #Импорт пользователей
    users_data = [
        ('Администратор', 'Ворсин Петр Евгеньевич', '94d5ous@gmail.com', 'uzWC67'),
        ('Администратор', 'Старикова Елена Павловна', 'uth4iz@mail.com', '2L6KZG'),
        ('Администратор', 'Одинцов Серафим Артёмович', 'yzls62@outlook.com', 'JlFRCZ'),
        ('Менеджер', 'Михайлюк Анна Вячеславовна', '1diph5e@tutanota.com', '8ntwUp'),
        ('Менеджер', 'Ситдикова Елена Анатольевна', 'tjde7c@yahoo.com', 'YOyhfR'),
        ('Менеджер', 'Никифорова Весения Николаевна', 'wpmrc3do@tutanota.com', 'RSbvHv'),
        ('Авторизированный клиент', 'Степанов Михаил Артёмович', '5d4zbu@tutanota.com', 'rwVDh9'),
        ('Авторизированный клиент', 'Ворсин Петр Евгеньевич', 'ptec8ym@yahoo.com', 'LdNyos'),
        ('Авторизированный клиент', 'Старикова Елена Павловна', '1qz4kw@mail.com', 'gynQMT'),
        ('Авторизированный клиент', 'Сазонов Руслан Германович', '4np6se@mail.com', 'AtnDjr'),
    ]
    for user in users_data:
        cursor.execute("INSERT INTO users (role, full_name, login, password) VALUES (?, ?, ?, ?)", user)
    print(f"Пользователи: {len(users_data)}")
    
    # Импорт пунктов выдачи 
    pickup_points_data = [
        '420151, г. Лесной, ул. Вишневая, 32',
        '125061, г. Лесной, ул. Подгорная, 8',
        '630370, г. Лесной, ул. Шоссейная, 24',
        '400562, г. Лесной, ул. Зеленая, 32',
        '614510, г. Лесной, ул. Маяковского, 47',
        '410542, г. Лесной, ул. Светлая, 46',
        '620839, г. Лесной, ул. Цветочная, 8',
        '443890, г. Лесной, ул. Коммунистическая, 1',
        '603379, г. Лесной, ул. Спортивная, 46',
        '603721, г. Лесной, ул. Гоголя, 41',
        '410172, г. Лесной, ул. Северная, 13',
        '614611, г. Лесной, ул. Молодежная, 50',
        '454311, г.Лесной, ул. Новая, 19',
        '660007, г.Лесной, ул. Октябрьская, 19',
        '603036, г. Лесной, ул. Садовая, 4',
        '394060, г.Лесной, ул. Фрунзе, 43',
        '410661, г. Лесной, ул. Школьная, 50',
        '625590, г. Лесной, ул. Коммунистическая, 20',
        '625683, г. Лесной, ул. 8 Марта',
        '450983, г.Лесной, ул. Комсомольская, 26',
    ]
    for point in pickup_points_data:
        cursor.execute("INSERT INTO pickup_points (address) VALUES (?)", (point,))
    print(f"Пункты выдачи: {len(pickup_points_data)}")
    
    # Импорт заказов
   
    cursor.execute("SELECT id, address FROM pickup_points")
    points = {row[1]: row[0] for row in cursor.fetchall()}
    
    orders_data = [
        (1, '2025-02-27', '2025-04-20', '420151, г. Лесной, ул. Вишневая, 32', 'Степанов Михаил Артёмович', '901', 'Завершен'),
        (2, '2024-09-28', '2025-04-21', '410172, г. Лесной, ул. Северная, 13', 'Ворсин Петр Евгеньевич', '902', 'Завершен'),
        (3, '2025-03-21', '2025-04-22', '125061, г. Лесной, ул. Подгорная, 8', 'Старикова Елена Павловна', '903', 'Завершен'),
        (4, '2025-02-20', '2025-04-23', '410172, г. Лесной, ул. Северная, 13', 'Сазонов Руслан Германович', '904', 'Завершен'),
        (5, '2025-03-17', '2025-04-24', '125061, г. Лесной, ул. Подгорная, 8', 'Степанов Михаил Артёмович', '905', 'Завершен'),
        (6, '2025-03-01', '2025-04-25', '603721, г. Лесной, ул. Гоголя, 41', 'Ворсин Петр Евгеньевич', '906', 'Завершен'),
        (7, '2025-02-28', '2025-04-26', '630370, г. Лесной, ул. Шоссейная, 24', 'Старикова Елена Павловна', '907', 'Завершен'),
        (8, '2025-03-31', '2025-04-27', '625683, г. Лесной, ул. 8 Марта', 'Сазонов Руслан Германович', '908', 'Новый'),
        (9, '2025-04-02', '2025-04-28', '400562, г. Лесной, ул. Зеленая, 32', 'Старикова Елена Павловна', '909', 'Новый'),
        (10, '2025-04-03', '2025-04-29', '625683, г. Лесной, ул. 8 Марта', 'Сазонов Руслан Германович', '910', 'Новый'),
    ]
    
    for order in orders_data:
        point_id = points.get(order[3], 1)
        cursor.execute('''
            INSERT INTO orders 
            (order_number, order_date, delivery_date, pickup_point_id, customer_full_name, pickup_code, order_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (order[0], order[1], order[2], point_id, order[4], order[5], order[6]))
    print(f"Заказы: {len(orders_data)}")
    
    # Импорт товаров в заказе
    order_items_data = [
        (1, 'PMEZMH', 2),
        (1, 'BPV4MM', 2),
        (2, 'JVL42J', 1),
        (2, 'F895RB', 1),
        (3, '3XBOTN', 10),
        (3, '3L7RCZ', 10),
        (4, 'S72AM3', 5),
        (4, '2G3280', 4),
        (5, 'MIO8YV', 2),
        (5, 'UER2QD', 2),
        (6, 'PMEZMH', 2),
        (6, 'BPV4MM', 2),
        (7, 'JVL42J', 1),
        (7, 'F895RB', 1),
        (8, '3XBOTN', 10),
        (8, '3L7RCZ', 10),
        (9, 'S72AM3', 5),
        (9, '2G3280', 4),
        (10, 'MIO8YV', 2),
        (10, 'UER2QD', 2),
    ]
    
    for item in order_items_data:
        cursor.execute('''
            INSERT INTO order_items (order_number, product_article, quantity)
            VALUES (?, ?, ?)
        ''', item)
    print(f"Товаров в заказах: {len(order_items_data)}")
    
    
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*50)
    print("БАЗА ДАННЫХ УСПЕШНО СОЗДАНА!")
    print("="*50)
    print(f"Файл: {DB_PATH}")
    print("\nСтатистика:")
    print(f"   • Пользователей: {len(users_data)}")
    print(f"   • Товаров: {len(products_data)}")
    print(f"   • Заказов: {len(orders_data)}")
    print(f"   • Пунктов выдачи: {len(pickup_points_data)}")
    print("="*50)



def add_default_admin():
    """Добавляет стандартного администратора для входа"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Проверяем, есть ли admin
    cursor.execute("SELECT * FROM users WHERE login='admin'")
    if not cursor.fetchone():
        cursor.execute('''
            INSERT INTO users (role, full_name, login, password)
            VALUES ('Администратор', 'Администратор системы', 'admin', 'admin123')
        ''')
        conn.commit()
        print("Добавлен стандартный администратор: admin/admin123")
    
    conn.close()

# Запускаем создание БД
if __name__ == "__main__":
    create_database()
    add_default_admin()
    print("\nТеперь можно запускать приложение:")
    