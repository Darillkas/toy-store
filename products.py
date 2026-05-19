
import streamlit as st
import os
from db import get_products, get_suppliers, product_in_orders, delete_product, get_photo_url


if "sort_settings" not in st.session_state:
    st.session_state.sort_settings = {"sort_by": "", "sort_order": ""}

def page_products():
    """Страница со списком товаров"""
    user = st.session_state.get("user")
    
    # Если пользователь не авторизован, отправляем на вход
    if not user:
        st.session_state.page = "login"
        st.rerun()
        return
    
    st.set_page_config(
        page_title="Товары - Магазин игрушек",
        page_icon="static/icon.ico",
        layout="wide"
    )
    
    # Верхняя панель
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        st.image("static/icon.png", width=350)
    with col2:
        st.title("Каталог товаров")
    with col3:
        st.markdown(f"### {user['full_name']}")
        if st.button("Выход", use_container_width=True):
            st.session_state.clear()
            st.session_state.sort_settings = {"sort_by": "", "sort_order": ""}
            st.session_state.page = "login"
            st.rerun()
    
    st.markdown("---")
    
    # Фильтры для админа и менеджера
    search = ""
    supplier = ""
    
    
    sort_by = st.session_state.sort_settings.get("sort_by", "")
    sort_order = st.session_state.sort_settings.get("sort_order", "asc")
    
    if user["role"] in ("Менеджер", "Администратор"):
        st.subheader("Поиск и фильтры")
        
        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
        with col1:
            search = st.text_input("Поиск", placeholder="Название, артикул, описание...")
        with col2:
            suppliers = ["Все поставщики"] + get_suppliers()
            supplier = st.selectbox("Поставщик", suppliers)
        with col3:
            sort_options = {
                "—": ("", ""),
                "Количество (по возрастанию)": ("stock_quantity", "asc"),
                "Количество (по убыванию)": ("stock_quantity", "desc"),
                "Цена (по возрастанию)": ("price", "asc"),
                "Цена (по убыванию)": ("price", "desc")
            }
            
            
            current_index = 0
            for i, (key, value) in enumerate(sort_options.items()):
                if value == (sort_by, sort_order):
                    current_index = i
                    break
            
            sort_choice = st.selectbox(
                "Сортировка", 
                list(sort_options.keys()),
                index=current_index
            )
            sort_by, sort_order = sort_options[sort_choice]
            
            st.session_state.sort_settings = {"sort_by": sort_by, "sort_order": sort_order}
        with col4:
            if user["role"] == "Администратор":
                if st.button("Добавить", type="primary", use_container_width=True):
                    st.session_state.edit_article = None
                    st.session_state.page = "form"
                    st.rerun()
    else:
        # Для гостя и клиента - только поиск
        search = st.text_input("Поиск товаров", placeholder="Название, артикул, описание...")
    
    st.markdown("---")
    
    # Получаем товар
    products = get_products(
        search=search,
        supplier=supplier if supplier != "Все поставщики" else "",
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    if not products:
        st.info("Товары не найдены")
        if user["role"] == "Администратор" and st.button("Добавить первый товар"):
            st.session_state.edit_article = None
            st.session_state.page = "form"
            st.rerun()
        return
    
    st.subheader(f"Найдено товаров: {len(products)}")
    
    # Вывод товаров
    for product in products:
        
        bg_color = None
        if product['stock_quantity'] == 0:
            bg_color = "#ADD8E6"  # Нет в наличии
        elif product['discount'] > 17:
            bg_color = "#FFDEAD"  # скидка > 17%
        
        # Цена со скидкой
        final_price = product['price'] * (1 - product['discount'] / 100)
        has_discount = product['discount'] > 0
        
        with st.container():
            if bg_color:
                st.markdown(f'<div style="background-color: {bg_color}; padding: 10px; border-radius: 10px; margin: 5px 0;">', unsafe_allow_html=True)
            
            # Создаем 4 колонки: фото, информация, цена/наличие, кнопки
            cols = st.columns([1, 3, 2, 1])
            
            # Фото товаров
            with cols[0]:
                photo_url = get_photo_url(product['article'])
                if photo_url and os.path.exists(photo_url):
                    st.image(photo_url, width=200)
                else:
                    # Если нет фото - показываем заглушку
                    st.markdown("""
                        <div style="width:100px; height:100px; background:#F5DEB3; 
                                    border-radius:10px; display:flex; align-items:center; 
                                    justify-content:center; border:1px solid #DEB887;">
                            <span style="font-size:40px;">🧸</span>
                        </div>
                    """, unsafe_allow_html=True)
            
            # Информация о товаре
            with cols[1]:
                st.markdown(f"### {product['name']}")
                st.caption(f"Артикул: `{product['article']}` | Категория: {product['category'] or '—'}")
                if product['description']:
                    desc = product['description'][:100] + "..." if len(product['description']) > 100 else product['description']
                    st.caption(f"{desc}")
                st.caption(f"Производитель: {product['manufacturer'] or '—'} | Поставщик: {product['supplier'] or '—'}")
            
            # Цена и наличие
            with cols[2]:
                if has_discount:
                    # Перечеркнутая старая цена
                    st.markdown(f'<span style="text-decoration: line-through; color: red;">{product["price"]:,.2f} ₽</span>', unsafe_allow_html=True)
                    # Новая цена
                    st.markdown(f'### <span style="color: black;">{final_price:,.2f} ₽</span>', unsafe_allow_html=True)
                    st.caption(f"Скидка {product['discount']}%")
                else:
                    st.markdown(f"### {product['price']:,.2f} ₽")
                
                st.caption(f"Ед. измерения: {product['unit']}")
                
                if product['stock_quantity'] > 0:
                    st.success(f"В наличии: {product['stock_quantity']} {product['unit']}")
                else:
                    st.error("Нет в наличии")
            
            # Кнопки для админа
            with cols[3]:
                if user["role"] == "Администратор":
                    if st.button("Редактировать", key=f"edit_{product['article']}", use_container_width=True):
                        st.session_state.edit_article = product['article']
                        st.session_state.page = "form"
                        st.rerun()
                    
                    
                    st.write("")
                    
                    if st.button("Удалить", key=f"del_{product['article']}", use_container_width=True):
                        if product_in_orders(product['article']):
                            st.warning("Товар есть в заказах! Удаление невозможно.")
                        else:
                            ok, msg = delete_product(product['article'])
                            if ok:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
            
            if bg_color:
                st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("---")