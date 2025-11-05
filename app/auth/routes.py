from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import bp
from app.auth.forms import LoginForm, RegistrationForm
from app.models.user import User
from app import db


@bp.route('/register', methods=['GET', 'POST'])
def register():
    """Регистрация нового пользователя."""
    if current_user.is_authenticated:
        return redirect(url_for('notes.list_notes'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Регистрация успешна! Теперь вы можете войти.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', title='Регистрация', form=form)


def _is_safe_redirect_url(target: str) -> bool:
    """Проверка, что next-ссылка ведёт на локальный путь и не содержит доменов."""
    from urllib.parse import urlparse
    try:
        ref = urlparse(target)
        return (not ref.netloc) and (ref.scheme in ('', 'http', 'https')) and target.startswith('/')
    except Exception:
        return False


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Вход пользователя."""
    if current_user.is_authenticated:
        return redirect(url_for('notes.list_notes'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            if next_page and not _is_safe_redirect_url(next_page):
                abort(400)
            return redirect(next_page or url_for('notes.list_notes'))
        flash('Неверное имя пользователя или пароль.', 'danger')
    
    return render_template('auth/login.html', title='Вход', form=form)


@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """Выход пользователя (POST)."""
    logout_user()
    flash('Вы успешно вышли из системы.', 'info')
    return redirect(url_for('auth.login'))

