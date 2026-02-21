from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.auth import bp
from app.models import User
from app.auth.forms import LoginForm, RegistrationForm

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """登入頁面"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('郵箱或密碼錯誤', 'danger')
            return redirect(url_for('auth.login'))
        
        if not user.is_active:
            flash('帳戶已被停用', 'danger')
            return redirect(url_for('auth.login'))
        
        login_user(user, remember=form.remember_me.data)
        flash('登入成功！', 'success')
        
        next_page = request.args.get('next')
        if not next_page or not next_page.startswith('/'):
            next_page = url_for('index')
        return redirect(next_page)
    
    return render_template('auth/login.html', title='登入', form=form)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """註冊頁面"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # 檢查郵箱是否已存在
        if User.query.filter_by(email=form.email.data).first():
            flash('該郵箱已被註冊', 'danger')
            return redirect(url_for('auth.register'))
        
        # 檢查用戶名是否已存在
        if User.query.filter_by(username=form.username.data).first():
            flash('該用戶名已被使用', 'danger')
            return redirect(url_for('auth.register'))
        
        # 創建新用戶
        user = User(
            username=form.username.data,
            email=form.email.data,
            role='student'  # 默認為學生
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('註冊成功！請登入。', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', title='註冊', form=form)

@bp.route('/logout')
@login_required
def logout():
    """登出"""
    logout_user()
    flash('已成功登出', 'info')
    return redirect(url_for('index'))

@bp.route('/profile')
@login_required
def profile():
    """個人資料頁面"""
    return render_template('auth/profile.html', title='個人資料')

@bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """修改密碼"""
    # 這裡可以實現修改密碼功能
    flash('修改密碼功能開發中', 'info')
    return redirect(url_for('auth.profile'))