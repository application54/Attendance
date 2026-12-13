from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.auth import admin_required
from app.db import db

bp = Blueprint('students', __name__)


@bp.route('/students')
@admin_required
def students_page():
    classes = db.get_all_classes()
    data = []
    for c in classes:
        data.append({
            'id': c['id'],
            'name': c['name'],
            'students': db.get_students_by_class(c['id']),
        })
    return render_template('students.html', classes=data)


@bp.route('/classes/add', methods=['POST'])
@admin_required
def classes_add():
    name = request.form.get('name', '').strip()
    if not name:
        flash('Введите название класса', 'error')
    elif db.add_class(name) is None:
        flash('Класс с таким названием уже есть', 'error')
    else:
        flash('Класс добавлен', 'success')
    return redirect(url_for('students.students_page'))


@bp.route('/classes/rename', methods=['POST'])
@admin_required
def classes_rename():
    class_id = request.form.get('id', type=int)
    name = request.form.get('name', '').strip()
    if not class_id or not name:
        flash('Введите название класса', 'error')
    elif not db.rename_class(class_id, name):
        flash('Класс с таким названием уже есть', 'error')
    else:
        flash('Класс переименован', 'success')
    return redirect(url_for('students.students_page'))


@bp.route('/classes/delete', methods=['POST'])
@admin_required
def classes_delete():
    class_id = request.form.get('id', type=int)
    if class_id and db.delete_class(class_id):
        flash('Класс удалён вместе с учениками и их пропусками', 'success')
    return redirect(url_for('students.students_page'))


@bp.route('/students/add', methods=['POST'])
@admin_required
def students_add():
    class_id = request.form.get('class_id', type=int)
    full_name = request.form.get('full_name', '').strip()
    if not class_id or not full_name:
        flash('Введите ФИО ученика', 'error')
    elif db.add_student(class_id, full_name) is None:
        flash('Такой ученик уже есть в этом классе', 'error')
    else:
        flash('Ученик добавлен', 'success')
    return redirect(url_for('students.students_page'))


@bp.route('/students/rename', methods=['POST'])
@admin_required
def students_rename():
    student_id = request.form.get('id', type=int)
    full_name = request.form.get('full_name', '').strip()
    if not student_id or not full_name:
        flash('Введите ФИО ученика', 'error')
    elif not db.rename_student(student_id, full_name):
        flash('Такой ученик уже есть в этом классе', 'error')
    else:
        flash('Ученик переименован', 'success')
    return redirect(url_for('students.students_page'))


@bp.route('/students/delete', methods=['POST'])
@admin_required
def students_delete():
    student_id = request.form.get('id', type=int)
    if student_id and db.delete_student(student_id):
        flash('Ученик удалён', 'success')
    return redirect(url_for('students.students_page'))
