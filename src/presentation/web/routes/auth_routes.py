"""Authentication routes"""
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from sqlalchemy.exc import IntegrityError
from src.models import db, User


auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    email_value = ''

    if session.get('user_id'):
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''
        email_value = email

        if not email or not password:
            flash('Vui lòng nhập email và mật khẩu.', 'error')
            return render_template('auth/login.html', email=email_value)

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['user_email'] = user.email
            flash('Đăng nhập thành công.', 'success')
            return redirect(url_for('dashboard.index'))

        flash('Email hoặc mật khẩu không chính xác.', 'error')

    return render_template('auth/login.html', email=email_value)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration"""
    email_value = ''

    if session.get('user_id'):
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''
        confirm_password = request.form.get('confirm_password') or ''
        email_value = email

        if not email or not password:
            flash('Vui lòng nhập email và mật khẩu.', 'error')
            return render_template('auth/register.html', email=email_value)

        if len(password) < 6:
            flash('Mật khẩu phải có ít nhất 6 ký tự.', 'error')
            return render_template('auth/register.html', email=email_value)

        if password != confirm_password:
            flash('Mật khẩu xác nhận không khớp.', 'error')
            return render_template('auth/register.html', email=email_value)

        new_user = User(email=email)
        new_user.set_password(password)
        db.session.add(new_user)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash('Email này đã được sử dụng.', 'error')
            return render_template('auth/register.html', email=email_value)
        except Exception as exc:  # pylint: disable=broad-except
            db.session.rollback()
            current_app.logger.exception('Registration failed: %s', exc)
            flash('Không thể đăng ký, vui lòng thử lại.', 'error')
            return render_template('auth/register.html', email=email_value)

        session['user_id'] = new_user.id
        session['user_email'] = new_user.email
        flash('Đăng ký thành công.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('auth/register.html', email=email_value)


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Clear session and logout user"""
    if session.get('user_id'):
        session.pop('user_id', None)
        session.pop('user_email', None)
        flash('Bạn đã đăng xuất.', 'success')

    return redirect(url_for('auth.login'))
