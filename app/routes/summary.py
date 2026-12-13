from datetime import date

from flask import Blueprint, render_template, request

from app.auth import login_required
from app.db import db
from app.routes.home import MONTH_NAMES

bp = Blueprint('summary', __name__)


@bp.route('/summary')
@login_required
def summary():
    classes = db.get_all_classes()
    class_id = request.args.get('class', type=int)
    if class_id and not any(c['id'] == class_id for c in classes):
        class_id = None

    today = date.today()
    year = request.args.get('year', type=int, default=today.year)
    month = request.args.get('month', type=int, default=today.month)

    rows = db.get_summary(year, month, class_id)
    grand_total = sum(r['total_hours'] for r in rows)

    return render_template(
        'summary.html',
        classes=classes,
        class_id=class_id,
        rows=rows,
        year=year,
        month=month,
        month_name=MONTH_NAMES[month],
        years=range(2020, 2031),
        month_names=MONTH_NAMES,
        grand_total=grand_total,
    )
