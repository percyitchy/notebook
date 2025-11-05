from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length
from app.models.folder import Folder


class FolderForm(FlaskForm):
    """Форма для создания и редактирования папки."""
    name = StringField(
        'Название папки',
        validators=[
            DataRequired(message='Название папки обязательно'),
            Length(max=100, message='Название не должно превышать 100 символов')
        ]
    )
    parent_id = SelectField(
        'Родительская папка',
        coerce=int,
        choices=[(0, 'Корневая папка')],
        default=0
    )
    submit = SubmitField('Сохранить')
    
    def __init__(self, *args, **kwargs):
        super(FolderForm, self).__init__(*args, **kwargs)
        # Динамически заполняем список папок
        # Это будет вызвано в маршруте перед валидацией формы


def populate_parent_choices(form, user_id, exclude_folder_id=None):
    """Заполнение списка родительских папок для формы папки."""
    folders = Folder.query.filter_by(user_id=user_id).all()
    # Исключаем текущую папку из списка, чтобы избежать циклических зависимостей
    if exclude_folder_id:
        folders = [f for f in folders if f.id != exclude_folder_id]
    form.parent_id.choices = [(0, 'Корневая папка')] + [(f.id, f.name) for f in folders]

