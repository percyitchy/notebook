from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from app.config import config

# Инициализация расширений
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()


def create_app(config_name='default'):
    """
    Application factory для создания Flask приложения.
    
    Args:
        config_name: Имя конфигурации ('development', 'production', 'testing')
    
    Returns:
        Flask: Экземпляр приложения
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Инициализация расширений
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    @login_manager.user_loader
    def load_user(user_id):
        """Загрузка пользователя для Flask-Login."""
        from app.models.user import User
        return User.query.get(int(user_id))
    
    # Регистрация Blueprints (ДО настройки login_view)
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.notes import bp as notes_bp
    app.register_blueprint(notes_bp, url_prefix='/notes')
    
    from app.folders import bp as folders_bp
    app.register_blueprint(folders_bp, url_prefix='/folders')
    
    from app.search import bp as search_bp
    app.register_blueprint(search_bp, url_prefix='/search')
    
    # Настройка Flask-Login (ПОСЛЕ регистрации blueprints)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Пожалуйста, войдите для доступа к этой странице.'
    login_manager.login_message_category = 'info'
    
    # Регистрация главной страницы
    @app.route('/')
    def index():
        """Главная страница приложения."""
        from flask import redirect, url_for
        from flask_login import current_user
        
        if current_user.is_authenticated:
            return redirect(url_for('notes.list_notes'))
        return redirect(url_for('auth.login'))
    
    # Обработка ошибок
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(403)
    def forbidden_error(error):
        from flask import render_template
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app

