from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.routes import bp
from app.forms import LoginForm, RegistrationForm, ProfileForm
from app.models import User

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """登錄頁面"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user is None or not user.verify_password(form.password.data):
            flash('用戶名或密碼不正確', 'danger')
            return redirect(url_for('auth.login'))
        
        if not user.is_active:
            flash('該帳號已被停用，請聯繫管理員', 'danger')
            return redirect(url_for('auth.login'))
        
        login_user(user, remember=True)
        user.update_last_login()
        
        flash('登錄成功！', 'success')
        
        # 重定向到原始請求頁面或首頁
        next_page = request.args.get('next')
        if not next_page or not next_page.startswith('/'):
            next_page = url_for('main.index')
        
        return redirect(next_page)
    
    return render_template('auth/login.html', title='登錄', form=form)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """註冊頁面"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            real_name=form.real_name.data,
            grade=form.grade.data,
            school=form.school.data
        )
        user.password = form.password.data
        
        db.session.add(user)
        db.session.commit()
        
        flash('註冊成功！請登錄。', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', title='註冊', form=form)

@bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """個人資料頁面"""
    form = ProfileForm()
    
    if form.validate_on_submit():
        current_user.real_name = form.real_name.data
        current_user.grade = form.grade.data
        current_user.school = form.school.data
        
        # 更新密碼（如果提供了新密碼）
        if form.new_password.data:
            if not form.current_password.data:
                flash('請輸入當前密碼以修改密碼', 'danger')
                return redirect(url_for('auth.profile'))
            
            if not current_user.verify_password(form.current_password.data):
                flash('當前密碼不正確', 'danger')
                return redirect(url_for('auth.profile'))
            
            current_user.password = form.new_password.data
        
        db.session.commit()
        flash('個人資料已更新', 'success')
        return redirect(url_for('auth.profile'))
    
    # 填充表單數據
    form.real_name.data = current_user.real_name
    form.grade.data = current_user.grade
    form.school.data = current_user.school
    
    return render_template('auth/profile.html', title='個人資料', form=form)

@bp.route('/logout')
@login_required
def logout():
    """登出"""
    logout_user()
    flash('您已成功登出', 'info')
    return redirect(url_for('main.index'))