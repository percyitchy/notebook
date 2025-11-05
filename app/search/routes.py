from flask import render_template, request
from flask_login import login_required, current_user
from app.search import bp
from app.models.note import Note


@bp.route('/')
@login_required
def search():
    """Поиск по заметкам пользователя."""
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    if not query:
        return render_template('search/results.html', title='Поиск', notes=None, query='')
    
    # Поиск по заголовку и содержимому
    search_pattern = f'%{query}%'
    notes_query = Note.query.filter_by(user_id=current_user.id, is_archived=False).filter(
        (Note.title.like(search_pattern)) | (Note.content.like(search_pattern))
    )
    
    notes = notes_query.order_by(Note.updated_at.desc()).paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('search/results.html', title='Результаты поиска', notes=notes, query=query)

