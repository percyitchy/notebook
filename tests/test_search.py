"""
Тесты для модуля поиска.
"""
import pytest
from app import create_app, db
from app.models.user import User
from app.models.note import Note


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


def test_search_notes(client, logged_in_user):
    """Тест поиска заметок."""
    # Создание тестовых заметок
    with client.application.app_context():
        note1 = Note(
            title='Python Tutorial',
            content='Learn Python programming',
            user_id=logged_in_user.id
        )
        note2 = Note(
            title='Flask Guide',
            content='Flask web framework tutorial',
            user_id=logged_in_user.id
        )
        db.session.add(note1)
        db.session.add(note2)
        db.session.commit()
    
    # Поиск по содержимому
    response = client.get('/search/?q=Python')
    assert response.status_code == 200
    assert b'Python Tutorial' in response.data

