from datetime import date

from flask import Blueprint, jsonify, render_template, request

from app.auth import login_required
from app import config
from app.db import db

bp = Blueprint('home', __name__)

MONTH_NAMES = ['', 'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
               'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']


@bp.route('/')
@login_required
def attendance():
    classes = db.get_all_classes()
    class_id = request.args.get('class', type=int)
    if class_id and not any(c['id'] == class_id for c in classes):
        class_id = None
    if not class_id and classes:
        class_id = classes[0]['id']

    today = date.today()
    year = request.args.get('year', type=int, default=today.year)
    month = request.args.get('month', type=int, default=today.month)

    class_row = db.get_class_by_id(class_id) if class_id else None
    students = db.get_students_by_class(class_id) if class_id else []
    db.ensure_days_for_month(year, month)
    days = db.get_days_for_month(year, month)
    hours_map = db.get_attendance_map(year, month)

    table = []
    grand_total = 0
    for s in students:
        cells = []
        total = 0
        for d in days:
            day_num = int(d['date'][8:10])
            hours = hours_map.get((s['id'], d['date']), 0)
            total += hours
            cells.append({'date': d['date'], 'day': day_num,
                          'working': d['working'], 'hours': hours})
        table.append({'id': s['id'], 'full_name': s['full_name'],
                      'cells': cells, 'total': total})
        grand_total += total

    return render_template(
        'attendance.html',
        classes=classes,
        class_id=class_id,
        class_name=class_row['name'] if class_row else None,
        year=year,
        month=month,
        month_name=MONTH_NAMES[month],
        years=range(2020, 2031),
        month_names=MONTH_NAMES,
        days=days,
        table=table,
        grand_total=grand_total,
        default_hours=config.DEFAULT_DAY_HOURS,
    )


@bp.route('/save_attendance', methods=['POST'])
@login_required
def save_attendance():
    data = request.get_json(silent=True) or {}
    for item in data.get('updates', []):
        student = db.get_student_by_id(item.get('student_id'))
        if not student:
            continue
        day_date = str(item.get('date', ''))
        if len(day_date) != 10:
            continue
        try:
            hours = int(item.get('hours', 0))
        except (TypeError, ValueError):
            continue
        db.set_attendance_hours(student['id'], day_date, hours)
    return jsonify({'status': 'success'})


@bp.route('/toggle_day', methods=['POST'])
@login_required
def toggle_day():
    data = request.get_json(silent=True) or {}
    day_date = str(data.get('date', ''))
    if len(day_date) != 10:
        return jsonify({'error': 'Ошибка'}), 400
    db.set_day_working(day_date, bool(data.get('working')))
    return jsonify({'status': 'success'})
