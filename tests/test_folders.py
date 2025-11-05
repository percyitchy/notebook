"""
Тесты для модуля папок.
"""
import pytest
from app import create_app, db
from app.models.user import User
from app.models.folder import Folder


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


@pytest.fixture
def logged_in_user(client):
    """Создание залогиненного пользователя."""
    with client.application.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('testpass123')
        db.session.add(user)
        db.session.commit()
    
    client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'testpass123'
    })
    
    return user


def test_create_folder(client, logged_in_user):
    """Тест создания папки."""
    response = client.post('/folders/create', data={
        'name': 'Test Folder',
        'parent_id': 0
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b'Папка успешно создана' in response.data
    
    # Проверка создания папки в БД
    with client.application.app_context():
        folder = Folder.query.filter_by(name='Test Folder').first()
        assert folder is not None
        assert folder.user_id == logged_in_user.id

