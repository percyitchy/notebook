from functools import wraps
from flask import abort
from flask_login import current_user


def owner_required(f):
    """
    Декоратор для проверки прав владельца.
    Используется для проверки доступа к заметкам и папкам.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Эта функция будет переопределена в конкретных маршрутах
        # где будет доступ к объекту (note или folder)
        return f(*args, **kwargs)
    return decorated_function


def check_note_owner(note):
    """Проверка, является ли текущий пользователь владельцем заметки."""
    if note.user_id != current_user.id:
        abort(403)


def check_folder_owner(folder):
    """Проверка, является ли текущий пользователь владельцем папки."""
    if folder.user_id != current_user.id:
        abort(403)

