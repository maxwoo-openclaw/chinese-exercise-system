from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app.routes import bp
from app.models import Category, Question, PracticeRecord

@bp.route('/')
def index():
    """首頁"""
    # 獲取熱門分類
    popular_categories = Category.query.filter_by(is_active=True).limit(6).all()
    
    # 獲取最新題目
    recent_questions = Question.query.filter_by(
        is_active=True,
        review_status='approved'
    ).order_by(
        Question.created_at.desc()
    ).limit(10).all()
    
    # 如果用戶已登錄，顯示個人統計
    user_stats = None
    if current_user.is_authenticated:
        user_stats = PracticeRecord.get_user_stats(current_user.id, days=7)
    
    return render_template('index.html',
                         title='首頁',
                         popular_categories=popular_categories,
                         recent_questions=recent_questions,
                         user_stats=user_stats)

@bp.route('/dashboard')
@login_required
def dashboard():
    """用戶儀表板"""
    # 獲取用戶統計
    stats = PracticeRecord.get_user_stats(current_user.id, days=30)
    
    # 獲取最近練習記錄
    recent_records = PracticeRecord.query.filter_by(
        user_id=current_user.id
    ).order_by(
        PracticeRecord.created_at.desc()
    ).limit(10).all()
    
    # 獲取錯題
    wrong_questions = PracticeRecord.get_wrong_questions(current_user.id, limit=5)
    
    return render_template('main/dashboard.html',
                         title='儀表板',
                         stats=stats,
                         recent_records=recent_records,
                         wrong_questions=wrong_questions)

@bp.route('/categories')
def categories():
    """分類頁面"""
    # 按類型獲取所有分類
    grade_categories = Category.get_grade_categories()
    subject_categories = Category.get_subject_categories()
    difficulty_categories = Category.get_difficulty_categories()
    tag_categories = Category.get_tag_categories()
    
    return render_template('main/categories.html',
                         title='題目分類',
                         grade_categories=grade_categories,
                         subject_categories=subject_categories,
                         difficulty_categories=difficulty_categories,
                         tag_categories=tag_categories)

@bp.route('/about')
def about():
    """關於頁面"""
    return render_template('main/about.html', title='關於我們')

@bp.route('/help')
def help():
    """幫助頁面"""
    return render_template('main/help.html', title='幫助中心')