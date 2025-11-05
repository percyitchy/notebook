from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.folders import bp
from app.folders.forms import FolderForm, populate_parent_choices
from app.models.folder import Folder
from app.models.note import Note
from app.auth.decorators import check_folder_owner
from app import db


@bp.route('/')
@login_required
def list_folders():
    """Список папок пользователя."""
    folders = Folder.query.filter_by(user_id=current_user.id, parent_id=None).all()
    return render_template('folders/list.html', title='Мои папки', folders=folders)


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_folder():
    """Создание новой папки."""
    form = FolderForm()
    populate_parent_choices(form, current_user.id)
    
    if form.validate_on_submit():
        folder = Folder(
            name=form.name.data,
            user_id=current_user.id,
            parent_id=form.parent_id.data if form.parent_id.data != 0 else None
        )
        db.session.add(folder)
        db.session.commit()
        flash('Папка успешно создана!', 'success')
        return redirect(url_for('folders.list_folders'))
    
    return render_template('folders/create.html', title='Создать папку', form=form)


@bp.route('/<int:folder_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_folder(folder_id):
    """Редактирование папки."""
    folder = Folder.query.get_or_404(folder_id)
    check_folder_owner(folder)
    
    form = FolderForm(obj=folder)
    populate_parent_choices(form, current_user.id, exclude_folder_id=folder_id)
    
    if form.validate_on_submit():
        folder.name = form.name.data
        parent_id = form.parent_id.data if form.parent_id.data != 0 else None
        # Проверка на создание циклической зависимости
        if parent_id and parent_id != folder_id:
            folder.parent_id = parent_id
        db.session.commit()
        flash('Папка успешно обновлена!', 'success')
        return redirect(url_for('folders.list_folders'))
    
    return render_template('folders/edit.html', title='Редактировать папку', form=form, folder=folder)


@bp.route('/<int:folder_id>/delete', methods=['POST'])
@login_required
def delete_folder(folder_id):
    """Удаление папки."""
    folder = Folder.query.get_or_404(folder_id)
    check_folder_owner(folder)
    
    # Перемещаем заметки из удаляемой папки в корень (без папки)
    Note.query.filter_by(folder_id=folder_id).update({'folder_id': None})
    
    # Удаляем папку
    db.session.delete(folder)
    db.session.commit()
    flash('Папка успешно удалена! Заметки перемещены в корень.', 'success')
    return redirect(url_for('folders.list_folders'))

