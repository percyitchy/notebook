from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length
from app.models.folder import Folder


class NoteForm(FlaskForm):
    """Форма для создания и редактирования заметки."""
    title = StringField(
        'Заголовок',
        validators=[
            DataRequired(message='Заголовок обязателен'),
            Length(max=200, message='Заголовок не должен превышать 200 символов')
        ]
    )
    content = TextAreaField(
        'Содержимое (Markdown)',
        validators=[DataRequired(message='Содержимое заметки обязательно')]
    )
    folder_id = SelectField(
        'Папка',
        coerce=int,
        choices=[(0, 'Без папки')],
        default=0
    )
    submit = SubmitField('Сохранить')
    
    def __init__(self, *args, **kwargs):
        super(NoteForm, self).__init__(*args, **kwargs)
        # Динамически заполняем список папок
        # Это будет вызвано в маршруте перед валидацией формы


def populate_folder_choices(form, user_id, current_folder_id=None):
    """Заполнение списка папок для формы заметки."""
    folders = Folder.query.filter_by(user_id=user_id).all()
    form.folder_id.choices = [(0, 'Без папки')] + [(f.id, f.name) for f in folders]
    # Устанавливаем текущее значение, если передано
    if current_folder_id is not None:
        form.folder_id.data = current_folder_id if current_folder_id else 0

