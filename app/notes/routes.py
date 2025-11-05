from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.notes import bp
from app.notes.forms import NoteForm, populate_folder_choices
from app.models.note import Note
from app.models.folder import Folder
from app.auth.decorators import check_note_owner
from app import db


@bp.route('/')
@login_required
def list_notes():
    """Список заметок пользователя."""
    page = request.args.get('page', 1, type=int)
    folder_id = request.args.get('folder', None, type=int)
    show_archived = request.args.get('archived', 'false') == 'true'
    
    query = Note.query.filter_by(user_id=current_user.id)
    
    if folder_id:
        query = query.filter_by(folder_id=folder_id)
    
    if not show_archived:
        query = query.filter_by(is_archived=False)
    
    notes = query.order_by(Note.updated_at.desc()).paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    folders = Folder.query.filter_by(user_id=current_user.id).all()
    current_folder = Folder.query.get(folder_id) if folder_id else None
    
    return render_template(
        'notes/list.html',
        title='Мои заметки',
        notes=notes,
        folders=folders,
        current_folder=current_folder,
        show_archived=show_archived
    )


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_note():
    """Создание новой заметки."""
    form = NoteForm()
    populate_folder_choices(form, current_user.id)
    
    if form.validate_on_submit():
        note = Note(
            title=form.title.data,
            content=form.content.data,
            user_id=current_user.id,
            folder_id=form.folder_id.data if form.folder_id.data != 0 else None
        )
        note.generate_and_save_html()
        db.session.add(note)
        db.session.commit()
        flash('Заметка успешно создана!', 'success')
        return redirect(url_for('notes.view_note', note_id=note.id))
    
    return render_template('notes/create.html', title='Создать заметку', form=form)


@bp.route('/<int:note_id>')
@login_required
def view_note(note_id):
    """Просмотр заметки."""
    note = Note.query.get_or_404(note_id)
    check_note_owner(note)
    
    # Генерация HTML если еще не сгенерирован
    if not note.content_html:
        note.generate_and_save_html()
        db.session.commit()
    
    return render_template('notes/view.html', title=note.title, note=note)


@bp.route('/<int:note_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_note(note_id):
    """Редактирование заметки."""
    note = Note.query.get_or_404(note_id)
    check_note_owner(note)
    
    form = NoteForm(obj=note)
    populate_folder_choices(form, current_user.id, current_folder_id=note.folder_id)
    
    if form.validate_on_submit():
        note.title = form.title.data
        note.content = form.content.data
        note.folder_id = form.folder_id.data if form.folder_id.data != 0 else None
        note.generate_and_save_html()
        db.session.commit()
        flash('Заметка успешно обновлена!', 'success')
        return redirect(url_for('notes.view_note', note_id=note.id))
    
    return render_template('notes/edit.html', title='Редактировать заметку', form=form, note=note)


@bp.route('/<int:note_id>/delete', methods=['POST'])
@login_required
def delete_note(note_id):
    """Удаление заметки."""
    note = Note.query.get_or_404(note_id)
    check_note_owner(note)
    
    db.session.delete(note)
    db.session.commit()
    flash('Заметка успешно удалена!', 'success')
    return redirect(url_for('notes.list_notes'))


@bp.route('/<int:note_id>/archive', methods=['POST'])
@login_required
def archive_note(note_id):
    """Архивация/разархивация заметки."""
    note = Note.query.get_or_404(note_id)
    check_note_owner(note)
    
    note.is_archived = not note.is_archived
    db.session.commit()
    
    action = 'заархивирована' if note.is_archived else 'разархивирована'
    flash(f'Заметка {action}!', 'success')
    return redirect(url_for('notes.view_note', note_id=note.id))

