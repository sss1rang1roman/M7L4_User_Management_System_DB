import pytest 
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."

def test_add_duplicate_user(setup_database):
    add_user('duplicate', 'first@example.com', 'pass123') #логит уже есть
    result = add_user('duplicate', 'second@example.com', 'pass456')
    assert result == False 

def test_authenticate_success(setup_database):
    add_user('user', 'user@example.com', 'secret123') #верная аутификация
    result = authenticate_user('user', 'secret123')
    assert result == True  

def test_authenticate_wrong_password(setup_database):
    add_user('user', 'user@example.com', 'correctpass')
    result = authenticate_user('user', 'wrongpass')
    assert result == False  

def test_authenticate_nonexistent_user(setup_database):
    result = authenticate_user('user', 'anypass') #попытка входа нет в баез
    assert result == False 


"""
Тест добавления пользователя с существующим логином.
Тест успешной аутентификации пользователя.
Тест аутентификации несуществующего пользователя.
Тест аутентификации пользователя с неправильным паролем.
Тест отображения списка пользователей.
"""