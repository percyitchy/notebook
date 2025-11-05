from datetime import datetime
import markdown
from app import db


class Note(db.Model):
    """Модель заметки в формате Markdown."""
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    content_html = db.Column(db.Text, nullable=True)  # Кэш сгенерированного HTML
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    folder_id = db.Column(db.Integer, db.ForeignKey('folders.id'), nullable=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_archived = db.Column(db.Boolean, default=False, index=True)
    
    
    def generate_and_save_html(self):
        """Генерация HTML из Markdown и сохранение в поле content_html."""
        self.content_html = markdown.markdown(
            self.content,
            extensions=['extra', 'codehilite', 'tables']
        ) if self.content else ''
    
    def __repr__(self):
        return f'<Note {self.title}>'

