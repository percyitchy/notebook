# Быстрый старт NoteIt

## Первоначальная настройка

1. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

2. **Создайте файл `.env`** на основе `env.example`:
```bash
cp env.example .env
```

3. **Инициализируйте базу данных:**
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

4. **Запустите приложение:**
```bash
python run.py
```

5. Откройте браузер и перейдите на `http://localhost:5000`

## Первые шаги

1. Зарегистрируйте нового пользователя
2. Войдите в систему
3. Создайте свою первую заметку
4. Попробуйте создать папку для организации заметок

## Структура проекта

- `app/` - основное приложение Flask
  - `models/` - модели данных (User, Folder, Note)
  - `auth/` - аутентификация и авторизация
  - `notes/` - управление заметками
  - `folders/` - управление папками
  - `search/` - поиск по заметкам
  - `templates/` - HTML шаблоны
  - `static/` - CSS, JS и изображения

- `instance/` - база данных SQLite
- `migrations/` - миграции базы данных
- `tests/` - тесты приложения

## Полезные команды

### Работа с базой данных
```bash
# Создать миграцию
flask db migrate -m "Описание изменений"

# Применить миграции
flask db upgrade

# Откатить миграцию
flask db downgrade
```

### Запуск тестов
```bash
pytest
```

### Flask shell
```bash
flask shell
```

## Следующие шаги

- Изучите `ARCHITECTURE.md` для понимания архитектуры проекта
- Прочитайте `README.md` для полной документации
- Настройте `.env` для production окружения

