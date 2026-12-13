import time
from flask import Blueprint, current_app, jsonify
from app import db
from app.models import User

bp = Blueprint('health', __name__)


@bp.route('/healthz')
def healthz():
    start = time.time()
    problems = []
    if current_app.config['SECRET_KEY'] == 'you-will-never-guess':
        problems.append('SECRET_KEY not set')
    try:
        db.session.scalar(db.select(User.id).limit(1))
    except Exception:
        db.session.rollback()
        problems.append('database not migrated')
    client = current_app.test_client()
    for page in ['/auth/login', '/auth/register']:
        status = client.get(page).status_code
        if status != 200:
            problems.append(f'{page} returned {status}')
    if problems:
        current_app.logger.warning('Health check failed: %s', problems)
    ms = round((time.time() - start) * 1000)
    return jsonify(problems=problems, ms=ms), 503 if problems else 200
