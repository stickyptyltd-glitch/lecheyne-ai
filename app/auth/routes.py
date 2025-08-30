# app/auth/routes.py
from flask import render_template, request, redirect, url_for, flash, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import secrets
from datetime import datetime, timezone, timedelta

from . import auth_bp
from ..models import db, User, UserSession
from ..forms import LoginForm, RegistrationForm, ChangePasswordForm, ForgotPasswordForm, ResetPasswordForm

# Rate limiting for auth routes
limiter = Limiter(key_func=get_remote_address)

@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for('ui.home'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        
        if user is None:
            flash('Invalid email or password', 'error')
            return render_template('auth/login.html', form=form)
        
        # Check if account is locked
        if user.is_account_locked():
            flash('Account temporarily locked due to failed login attempts. Please try again later.', 'error')
            return render_template('auth/login.html', form=form)
        
        if not user.is_active:
            flash('Account has been deactivated. Please contact administrator.', 'error')
            return render_template('auth/login.html', form=form)
        
        if user.check_password(form.password.data):
            # Successful login
            user.record_successful_login()
            
            # Create session tracking
            session_token = secrets.token_urlsafe(32)
            user_session = UserSession(
                user_id=user.id,
                session_token=session_token,
                ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
                user_agent=request.headers.get('User-Agent', '')[:500],
                expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
            )
            db.session.add(user_session)
            db.session.commit()
            
            # Login user
            login_user(user, remember=form.remember_me.data)
            session['session_token'] = session_token
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('ui.home'))
        else:
            # Failed login
            user.record_failed_login()
            db.session.commit()
            flash('Invalid email or password', 'error')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    # Invalidate session
    if 'session_token' in session:
        user_session = UserSession.query.filter_by(
            session_token=session['session_token']
        ).first()
        if user_session:
            user_session.is_active = False
            db.session.commit()
    
    logout_user()
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit("3 per minute")
def register():
    if not current_app.config.get('ENABLE_REGISTRATION', False):
        flash('Registration is currently disabled', 'error')
        return redirect(url_for('auth.login'))
    
    if current_user.is_authenticated:
        return redirect(url_for('ui.home'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            email=form.email.data.lower().strip(),
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            role='user'
        )
        user.set_password(form.password.data)
        
        # Require email verification in production
        if current_app.config.get('ENABLE_EMAIL_VERIFICATION'):
            user.is_verified = False
        else:
            user.is_verified = True
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', form=form)

@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
@limiter.limit("5 per minute")
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Current password is incorrect', 'error')
            return render_template('auth/change_password.html', form=form)
        
        current_user.set_password(form.new_password.data)
        db.session.commit()
        
        flash('Password changed successfully', 'success')
        return redirect(url_for('ui.home'))
    
    return render_template('auth/change_password.html', form=form)

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
@limiter.limit("3 per minute")
def forgot_password():
    if not current_app.config.get('ENABLE_PASSWORD_RESET', True):
        flash('Password reset is currently disabled', 'error')
        return redirect(url_for('auth.login'))
    
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user and user.is_active:
            # In a real app, send password reset email here
            # For now, just show a message
            flash('If that email exists, password reset instructions have been sent.', 'info')
        else:
            flash('If that email exists, password reset instructions have been sent.', 'info')
        
        return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html', form=form)

@auth_bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html', user=current_user)

# Admin routes
@auth_bp.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin():
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('ui.home'))
    
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('auth/admin_users.html', users=users)

@auth_bp.route('/admin/user/<int:user_id>/toggle-status')
@login_required
def toggle_user_status(user_id):
    if not current_user.is_admin():
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('ui.home'))
    
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.', 'error')
    else:
        user.is_active = not user.is_active
        db.session.commit()
        status = 'activated' if user.is_active else 'deactivated'
        flash(f'User {user.email} has been {status}.', 'success')
    
    return redirect(url_for('auth.admin_users'))

# Security middleware
@auth_bp.before_request
def security_headers():
    """Add security headers to auth routes"""
    pass

@auth_bp.after_request
def after_request(response):
    """Add security headers"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    if request.is_secure:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response