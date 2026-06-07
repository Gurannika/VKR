# app.py
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_user, logout_user, current_user, login_required
import mysql.connector
from db import get_db_connection
from config import config
from datetime import datetime, date, timedelta
import logging
from collections import defaultdict

# Импорт всех моделей
from models.user import User
from models.subject import Subject
from models.work_type import WorkType
from models.assignment import Assignment
from models.event import Event
from models.todo import Todo

# Инициализация приложения
app = Flask(__name__)

# Настройка логирования
logging.basicConfig(level=logging.DEBUG)
app.logger.setLevel(logging.DEBUG)

# Настройка секретного ключа для сессий
app.secret_key = 'your_secret_key_here_change_in_production'

# Инициализация Flask-Login
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Маршрут: Главная страница
@app.route('/')
def home():
    return redirect(url_for('login'))

# Маршрут: Регистрация
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        middle_name = request.form.get('middle_name', None)

        if password != confirm_password:
            flash('Пароли не совпадают', 'danger')
            return redirect(url_for('register'))

        try:
            if User.create(username, password, first_name, last_name, middle_name):
                flash('Регистрация успешна!', 'success')
                return redirect(url_for('login'))
            else:
                flash('Ошибка регистрации', 'danger')
        except Exception as e:
            app.logger.error(f"Ошибка при создании пользователя: {e}")
            flash('Произошла ошибка при регистрации', 'danger')

    return render_template('register.html')

# Маршрут: Авторизация
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.authenticate(username, password)
        if user:
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Неверные логин или пароль', 'danger')
    
    return render_template('login.html')

# Маршрут: Панель пользователя
@app.route('/dashboard')
@login_required
def dashboard():
    subjects = Subject.get_all_for_user(current_user.id)
    assignments = Assignment.get_all_for_user(current_user.id)
    events = Event.get_all_for_user(current_user.id)
    work_types = WorkType.get_all_for_user(current_user.id)
    
    # Вызываем алгоритм анализа нагрузки (Workload Analysis)
    workload_alerts = Assignment.get_workload_alerts(current_user.id)
    
    return render_template(
        'dashboard.html',
        subjects=subjects,
        assignments=assignments,
        events=events,
        work_types=work_types,
        workload_alerts=workload_alerts,  # передаем результат в HTML-шаблон
        full_name=f"{current_user.last_name} {current_user.first_name} {current_user.middle_name or ''}".strip()
    )

# Маршрут: Выход
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'success')
    return redirect(url_for('login'))

# Маршруты для добавления типов работ
@app.route('/add_work_type', methods=['GET', 'POST'])
@login_required
def add_work_type():
    if request.method == 'POST':
        name = request.form['name'].strip()
        
        if not name:
            flash('Название типа работы не может быть пустым', 'danger')
            return redirect(url_for('add_work_type'))
        
        try:
            WorkType.create(current_user.id, name)
            flash('Тип работы успешно добавлен!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            app.logger.error(f"Ошибка при создании типа работы: {e}")
            flash('Ошибка при создании типа работы. Возможно, такой тип уже существует.', 'danger')
    
    return render_template('add_work_type.html')

# Маршруты для предметов
@app.route('/add_subject', methods=['GET', 'POST'])
@login_required
def add_subject():
    if request.method == 'POST':
        name = request.form['name'].strip()
        description = request.form.get('description', '').strip()
        color = request.form.get('color', '#3498db')
        
        if not name:
            flash('Название предмета не может быть пустым', 'danger')
            return redirect(url_for('add_subject'))
        
        try:
            Subject.create(current_user.id, name, description, color)
            flash('Предмет успешно добавлен!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            app.logger.error(f"Ошибка при создании предмета: {e}")
            flash('Ошибка при создании предмета', 'danger')
    
    return render_template('add_subject.html')

# Маршруты для событий
@app.route('/add_event', methods=['GET', 'POST'])
@login_required
def add_event():
    if request.method == 'POST':
        title = request.form['title'].strip()
        description = request.form.get('description', '').strip()
        event_date = request.form['event_date']
        color = request.form.get('color', '#e74c3c')
        
        if not title or not event_date:
            flash('Название и дата события обязательны', 'danger')
            return redirect(url_for('add_event'))
        
        try:
            event_date_obj = date.fromisoformat(event_date)
            Event.create(current_user.id, title, event_date_obj, description, color)
            flash('Событие успешно добавлено!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            app.logger.error(f"Ошибка при создании события: {e}")
            flash('Ошибка при создании события', 'danger')
    
    return render_template('add_event.html')

# Маршруты для работ/заданий
@app.route('/add_assignment', methods=['GET', 'POST'])
@login_required
def add_assignment():
    subjects = Subject.get_all_for_user(current_user.id)
    work_types = WorkType.get_all_for_user(current_user.id)
    
    if request.method == 'POST':
        subject_id = request.form.get('subject_id')
        work_type_id = request.form.get('work_type_id')
        title = request.form['title'].strip()
        description = request.form.get('description', '').strip()
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        
        if not all([subject_id, work_type_id, title, start_date, end_date]):
            flash('Все обязательные поля должны быть заполнены', 'danger')
            return redirect(url_for('add_assignment'))
        
        try:
            start_date_obj = date.fromisoformat(start_date)
            end_date_obj = date.fromisoformat(end_date)
            
            if start_date_obj > end_date_obj:
                flash('Дата начала не может быть позже даты окончания', 'danger')
                return redirect(url_for('add_assignment'))
            
            # Убираем проверку на прошлые даты
            
            Assignment.create(
                current_user.id, 
                int(subject_id), 
                int(work_type_id), 
                title, 
                start_date_obj, 
                end_date_obj, 
                description
            )
            flash('Работа успешно добавлена!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            app.logger.error(f"Ошибка при создании работы: {e}")
            flash('Ошибка при создании работы', 'danger')
    
    return render_template('add_assignment.html', subjects=subjects, work_types=work_types)

@app.route('/assignments/<int:assignment_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_assignment(assignment_id):
    assignment = Assignment.get_by_id(assignment_id)
    if not assignment:
        flash('Работа не найдена', 'danger')
        return redirect(url_for('dashboard'))
    
    subjects = Subject.get_all_for_user(current_user.id)
    work_types = WorkType.get_all_for_user(current_user.id)
    
    if request.method == 'POST':
        subject_id = request.form.get('subject_id')
        work_type_id = request.form.get('work_type_id')
        title = request.form['title'].strip()
        description = request.form.get('description', '').strip()
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        status = request.form.get('status', 'planned')
        
        try:
            Assignment.update(
                assignment_id, int(subject_id), int(work_type_id),
                title, date.fromisoformat(start_date), 
                date.fromisoformat(end_date), description, status
            )
            flash('Работа обновлена!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            app.logger.error(f"Ошибка при обновлении работы: {e}")
            flash('Ошибка при сохранении', 'danger')
            
    return render_template('edit_assignment.html', assignment=assignment, subjects=subjects, work_types=work_types)

@app.route('/assignments/<int:assignment_id>/delete', methods=['POST'])
@login_required
def delete_assignment(assignment_id):
    try:
        Assignment.delete(assignment_id)
        flash('Работа удалена', 'success')
    except Exception as e:
        app.logger.error(f"Ошибка при удалении работы: {e}")
        flash('Не удалось удалить работу', 'danger')
    return redirect(url_for('dashboard'))

# Маршрут для Gantt диаграммы
@app.route('/gantt')
@login_required
def gantt_view():
    assignments = Assignment.get_all_for_user(current_user.id)
    events = Event.get_all_for_user(current_user.id)
    subjects = Subject.get_all_for_user(current_user.id)
    
    # Создаем словарь предметов для быстрого доступа
    subjects_dict = {s['id']: s for s in subjects}
    
    # Группируем задания по предметам
    assignments_by_subject = defaultdict(list)
    for assignment in assignments:
        assignments_by_subject[assignment['subject_id']].append(assignment)
    
    return render_template(
        'gantt.html',
        assignments=assignments,
        events=events,
        subjects=subjects,
        subjects_dict=subjects_dict,
        assignments_by_subject=assignments_by_subject
    )

# API для получения данных для диаграммы Ганта
@app.route('/api/gantt_data')
@login_required
def gantt_data():
    assignments = Assignment.get_all_for_user(current_user.id)
    events = Event.get_all_for_user(current_user.id)
    
    # Преобразуем даты в строки для JSON
    for assignment in assignments:
        assignment['start_date'] = assignment['start_date'].isoformat()
        assignment['end_date'] = assignment['end_date'].isoformat()
    
    for event in events:
        event['event_date'] = event['event_date'].isoformat()
    
    return jsonify({
        'assignments': assignments,
        'events': events
    })

# TODOList
@app.route('/todos')
@login_required
def todos():
    filter_type = request.args.get('filter', 'all')
    todos = Todo.get_all_for_user(current_user.id, filter_type)
    stats = Todo.get_stats(current_user.id)
    return render_template(
        'todos.html',
        todos=todos,
        stats=stats,
        current_filter=filter_type,
        today=date.today()
    )

@app.route('/todos/add', methods=['POST'])
@login_required
def add_todo():
    title = request.form['title'].strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', 'medium')
    due_date = request.form.get('due_date') or None
    
    if title:
        try:
            Todo.create(current_user.id, title, description, priority, due_date)
            flash('Задача успешно добавлена!', 'success')
        except Exception as e:
            app.logger.error(f"Ошибка при создании TODO: {e}")
            flash('Ошибка при создании задачи', 'danger')
    
    return redirect(url_for('todos'))

@app.route('/todos/<int:todo_id>/toggle', methods=['POST'])
@login_required
def toggle_todo(todo_id):
    try:
        Todo.toggle_completed(todo_id)
        flash('Статус задачи обновлен!', 'success')
    except Exception as e:
        app.logger.error(f"Ошибка при обновлении TODO: {e}")
        flash('Ошибка при обновлении задачи', 'danger')
    
    return redirect(url_for('todos'))

@app.route('/todos/<int:todo_id>/delete', methods=['POST'])
@login_required
def delete_todo(todo_id):
    try:
        Todo.delete(todo_id)
        flash('Задача удалена!', 'success')
    except Exception as e:
        app.logger.error(f"Ошибка при удалении TODO: {e}")
        flash('Ошибка при удалении задачи', 'danger')
    
    return redirect(url_for('todos'))

@app.route('/todos/<int:todo_id>/edit', methods=['POST'])
@login_required
def edit_todo(todo_id):
    title = request.form['title'].strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', 'medium')
    due_date = request.form.get('due_date') or None
    
    if title:
        try:
            Todo.update(todo_id, title, description, priority, due_date)
            flash('Задача обновлена!', 'success')
        except Exception as e:
            app.logger.error(f"Ошибка при обновлении TODO: {e}")
            flash('Ошибка при обновлении задачи', 'danger')
    
    return redirect(url_for('todos'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)