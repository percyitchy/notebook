"""
Тесты для модуля аутентификации.
"""
import pytest
from app import create_app, db
from app.models.user import User


@pytest.fixture
def client():
    """Создание тестового клиента."""
    app = create_app('testing')
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()


def test_register(client):
    """Тест регистрации пользователя."""
    response = client.post('/auth/register', data={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpass123',
        'password2': 'testpass123'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    body = response.data.decode('utf-8')
    assert 'Регистрация успешна' in body
    
    # Проверка создания пользователя в БД
    user = User.query.filter_by(username='testuser').first()
    assert user is not None
    assert user.email == 'test@example.com'


def test_login(client):
    """Тест входа пользователя."""
    # Создание тестового пользователя
    with client.application.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('testpass123')
        db.session.add(user)
        db.session.commit()
    
    # Попытка входа
    response = client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'testpass123'
    }, follow_redirects=True)
    
    assert response.status_code == 200


def test_logout(client):
    """Тест выхода пользователя."""
    # Создание и вход пользователя
    with client.application.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('testpass123')
        db.session.add(user)
        db.session.commit()
    
    client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'testpass123'
    })
    
    # Выход
    response = client.post('/auth/logout', follow_redirects=True)
    assert response.status_code == 200

