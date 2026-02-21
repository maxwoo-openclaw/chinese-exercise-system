from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.admin_panel import bp

@bp.route('/dashboard')
@login_required
def dashboard():
    """教師/管理員儀表板"""
    if not (current_user.is_teacher() or current_user.is_admin()):
        flash('您沒有權限訪問此頁面', 'danger')
        return redirect(url_for('index'))
    
    return render_template('admin_panel/dashboard.html', title='教師面板')

@bp.route('/statistics')
@login_required
def statistics():
    """統計數據"""
    if not (current_user.is_teacher() or current_user.is_admin()):
        flash('您沒有權限訪問此頁面', 'danger')
        return redirect(url_for('index'))
    
    # 這裡可以添加統計數據查詢邏輯
    return render_template('admin_panel/statistics.html', title='統計數據')

@bp.route('/question-management')
@login_required
def question_management():
    """題目管理"""
    if not (current_user.is_teacher() or current_user.is_admin()):
        flash('您沒有權限訪問此頁面', 'danger')
        return redirect(url_for('index'))
    
    return render_template('admin_panel/question_management.html', title='題目管理')

@bp.route('/student-progress')
@login_required
def student_progress():
    """學生進度追蹤"""
    if not (current_user.is_teacher() or current_user.is_admin()):
        flash('您沒有權限訪問此頁面', 'danger')
        return redirect(url_for('index'))
    
    return render_template('admin_panel/student_progress.html', title='學生進度')