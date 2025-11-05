"""
Тесты для модуля заметок.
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


def test_create_note(client, logged_in_user):
    """Тест создания заметки."""
    response = client.post('/notes/create', data={
        'title': 'Test Note',
        'content': '# Test Content\nThis is a test note.',
        'folder_id': 0
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b'Заметка успешно создана' in response.data
    
    # Проверка создания заметки в БД
    with client.application.app_context():
        note = Note.query.filter_by(title='Test Note').first()
        assert note is not None
        assert note.user_id == logged_in_user.id


def test_view_note(client, logged_in_user):
    """Тест просмотра заметки."""
    # Создание заметки
    with client.application.app_context():
        note = Note(
            title='Test Note',
            content='Test content',
            user_id=logged_in_user.id
        )
        db.session.add(note)
        db.session.commit()
        note_id = note.id
    
    # Просмотр заметки
    response = client.get(f'/notes/{note_id}')
    assert response.status_code == 200
    assert b'Test Note' in response.data

