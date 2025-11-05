"""
Точка входа в приложение NoteIt.
"""
import os
from app import create_app, db
from app.models import User, Folder, Note

app = create_app(os.getenv('FLASK_ENV', 'development'))


@app.shell_context_processor
def make_shell_context():
    """Контекст для Flask shell."""
    return {
        'db': db,
        'User': User,
        'Folder': Folder,
        'Note': Note
    }


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5001)

