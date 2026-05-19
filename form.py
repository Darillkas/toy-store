import streamlit as st
from db import (
    get_product_by_article, add_product, update_product,
    get_suppliers, get_categories
)


if "form_open" not in st.session_state:
    st.session_state.form_open = False

def page_form():
    """Страница формы добавления/редактирования товара"""
    user = st.session_state.get("user")
    
    # Проверка прав доступа
    if user["role"] != "Администратор":
        st.error("Доступ запрещен! Только для администратора.")
        if st.button("Назад"):
            st.session_state.page = "products"
            st.rerun()
        return
    
    # Проверка, не открыта ли уже форма
    if st.session_state.form_open and st.session_state.get("edit_article") is None:
        st.warning("Форма редактирования уже открыта. Закройте её перед добавлением нового товара.")
        if st.button("Вернуться к списку"):
            st.session_state.page = "products"
            st.rerun()
        return
    
    # Отмечаем, что форма открыта
    st.session_state.form_open = True
    
    st.set_page_config(
        page_title="Товар - Магазин игрушек",
        page_icon="",
        layout="centered"
    )
    
    
    edit_article = st.session_state.get("edit_article")
    is_edit = edit_article is not None
    
    
    if is_edit:
        st.title("Редактирование товара")
    else:
        st.title("Добавление товара")
    
    
    suppliers = get_suppliers()
    categories = get_categories()
    units = ["шт.", "кг", "л", "м", "уп.", "кор.", "пак.", "набор"]
    
    # Загружаем данные товара если редактируем
    product_data = None
    if is_edit:
        product_data = get_product_by_article(edit_article)
        if not product_data:
            st.error("Товар не найден")
            st.session_state.form_open = False
            if st.button("Назад"):
                st.session_state.page = "products"
                st.rerun()
            return
    
    # Форма
    with st.form("product_form"):
        
        article = st.text_input(
            "Артикул *",
            value=product_data['article'] if product_data else "",
            disabled=is_edit,
            help="Уникальный идентификатор товара. После создания изменить нельзя."
        )
        
        
        name = st.text_input(
            "Наименование *",
            value=product_data['name'] if product_data else "",
            help="Полное название товара"
        )
        
        
        category_index = 0
        if product_data and product_data['category'] in categories:
            category_index = categories.index(product_data['category'])
        category = st.selectbox("Категория", categories, index=category_index)
        
        
        description = st.text_area(
            "Описание",
            value=product_data['description'] if product_data else "",
            height=80,
            help="Подробное описание товара"
        )
        
        
        col1, col2 = st.columns(2)
        with col1:
            manufacturer = st.text_input(
                "Производитель",
                value=product_data['manufacturer'] if product_data else ""
            )
        with col2:
            supplier_index = 0
            if product_data and product_data['supplier'] in suppliers:
                supplier_index = suppliers.index(product_data['supplier'])
            supplier = st.selectbox("Поставщик", suppliers, index=supplier_index)
        
        
        col1, col2 = st.columns(2)
        with col1:
            price = st.number_input(
                "Цена (₽) *",
                min_value=0.0,
                step=10.0,
                value=float(product_data['price']) if product_data and product_data['price'] else 0.0,
                help="Цена не может быть отрицательной"
            )
        with col2:
            unit_index = 0
            if product_data and product_data['unit'] in units:
                unit_index = units.index(product_data['unit'])
            unit = st.selectbox("Единица измерения", units, index=unit_index)
        
       
        col1, col2 = st.columns(2)
        with col1:
            stock = st.number_input(
                "Количество на складе",
                min_value=0,
                step=1,
                value=int(product_data['stock_quantity']) if product_data else 0,
                help="Не может быть отрицательным"
            )
        with col2:
            discount = st.slider(
                "Скидка (%)",
                min_value=0,
                max_value=100,
                value=int(product_data['discount']) if product_data else 0,
                help="Если скидка > 17%, строка подсветится оранжевым"
            )
        
        st.markdown("* — обязательные поля")
        
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            submit = st.form_submit_button("Сохранить", type="primary", use_container_width=True)
        with col2:
            cancel = st.form_submit_button("Отмена", use_container_width=True)
    
    # Обработка отмены
    if cancel:
        st.session_state.form_open = False
        st.session_state.page = "products"
        st.rerun()
    
    # Обработка сохранения
    if submit:
        
        errors = []
        if not article:
            errors.append("Артикул обязателен")
        if not name:
            errors.append("Наименование обязательно")
        if price < 0:
            errors.append("Цена не может быть отрицательной")
        if stock < 0:
            errors.append("Количество не может быть отрицательным")
        
        if errors:
            for err in errors:
                st.error(f"{err}")
        else:
            #  Данные
            data = {
                'article': article,
                'name': name,
                'category': category,
                'description': description,
                'manufacturer': manufacturer,
                'supplier': supplier,
                'price': price,
                'unit': unit,
                'stock_quantity': stock,
                'discount': discount
            }
            
            # Сохраняем 
            if is_edit:
                ok, msg = update_product(edit_article, data)
                if ok:
                    st.success(msg)
                    st.session_state.form_open = False
                    st.session_state.page = "products"
                    st.rerun()
                else:
                    st.error(f"{msg}")
            else:
                ok, msg = add_product(data)
                if ok:
                    st.success(msg)
                    st.session_state.form_open = False
                    st.session_state.page = "products"
                    st.rerun()
                else:
                    st.error(f"{msg}")
    
    # Кнопка "Назад"
    if st.button("Назад к списку"):
        st.session_state.form_open = False
        st.session_state.page = "products"
        st.rerun()