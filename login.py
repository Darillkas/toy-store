import streamlit as st
from db import auth_user

def page_login():
    """Страница входа в систему"""
    st.set_page_config(
        page_title="Магазин игрушек - Вход",
        page_icon="static/icon.ico",
        layout="centered"
    )
    
    # Заголовок
    st.markdown("""
        <div style='text-align: center;'>
            <h1>Магазин игрушек</h1>
            <p>Система управления товарами</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("static/icon.png", width=350)  # лого
        
    
    # Форма авторизации
    with st.form("auth_form"):
        login = st.text_input("Логин", placeholder="Введите логин")
        password = st.text_input(" Пароль", type="password", placeholder="Введите пароль")
        
        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("Войти", type="primary", use_container_width=True)
        with col2:
            guest = st.form_submit_button("Гость", use_container_width=True)
    
    # Подсказка
    st.caption("Тестовые учетные записи:")
    st.caption("• Администратор: admin / admin123")
    
    
    # Обработка входа
    if submit:
        if not login:
            st.error("Введите логин")
        elif not password:
            st.error("Введите пароль")
        else:
            user = auth_user(login, password)
            if user:
                st.session_state.user = dict(user)
                st.session_state.page = "products"
                st.rerun()
            else:
                st.error("Неверный логин или пароль")
    
    # Гостевой вход
    if guest:
        st.session_state.user = {
            "role": "Гость",
            "full_name": "Гость",
            "id": 0
        }
        st.session_state.page = "products"
        st.rerun()