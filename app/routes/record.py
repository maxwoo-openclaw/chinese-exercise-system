from flask import render_template, request, jsonify
from flask_login import login_required, current_user
from app.routes import bp
from app.models import PracticeRecord, PracticeSession

@bp.route('/records')
@login_required
def record_list():
    """練習記錄列表"""
    page = request.args.get('page', 1, type=int)
    
    # 獲取用戶的練習記錄
    records = PracticeRecord.query.filter_by(
        user_id=current_user.id
    ).order_by(
        PracticeRecord.created_at.desc()
    ).paginate(
        page=page, per_page=50, error_out=False
    )
    
    return render_template('record/history.html',
                         title='練習記錄',
                         records=records)

@bp.route('/records/stats')
@login_required
def record_stats():
    """練習統計"""
    # 獲取統計數據
    stats = PracticeRecord.get_user_stats(current_user.id, days=30)
    
    # 獲取最近會話
    recent_sessions = PracticeSession.get_user_sessions(current_user.id, limit=10)
    
    # 獲取錯題統計
    wrong_questions = PracticeRecord.get_wrong_questions(current_user.id, limit=20)
    
    return render_template('record/stats.html',
                         title='練習統計',
                         stats=stats,
                         recent_sessions=recent_sessions,
                         wrong_questions=wrong_questions)

@bp.route('/records/wrong')
@login_required
def wrong_questions():
    """錯題本"""
    page = request.args.get('page', 1, type=int)
    
    # 獲取錯題記錄
    records = PracticeRecord.query.filter_by(
        user_id=current_user.id,
        is_correct=False
    ).order_by(
        PracticeRecord.created_at.desc()
    ).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('record/wrong.html',
                         title='錯題本',
                         records=records)

@bp.route('/records/sessions')
@login_required
def session_list():
    """練習會話列表"""
    page = request.args.get('page', 1, type=int)
    
    # 獲取用戶的練習會話
    sessions = PracticeSession.query.filter_by(
        user_id=current_user.id
    ).order_by(
        PracticeSession.start_time.desc()
    ).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('record/sessions.html',
                         title='練習會話',
                         sessions=sessions)

@bp.route('/records/sessions/<session_id>')
@login_required
def session_detail(session_id):
    """練習會話詳情"""
    # 獲取會話
    session = PracticeSession.query.get_or_404(session_id)
    
    # 檢查權限
    if session.user_id != current_user.id and not current_user.is_admin():
        flash('無權訪問此會話', 'warning')
        return redirect(url_for('record.session_list'))
    
    # 獲取會話中的記錄
    records = session.records.order_by(PracticeRecord.created_at).all()
    
    return render_template('record/session_detail.html',
                         title='會話詳情',
                         session=session,
                         records=records)

@bp.route('/api/records/stats')
@login_required
def api_record_stats():
    """API：獲取練習統計"""
    days = request.args.get('days', 30, type=int)
    
    stats = PracticeRecord.get_user_stats(current_user.id, days=days)
    
    return jsonify(stats)

@bp.route('/api/records/daily')
@login_required
def api_daily_stats():
    """API：獲取每日統計"""
    days = request.args.get('days', 30, type=int)
    
    stats = PracticeRecord.get_user_stats(current_user.id, days=days)
    
    # 格式化每日數據用於圖表
    daily_data = []
    for day_stat in stats.get('daily_stats', []):
        daily_data.append({
            'date': day_stat['date'],
            'total': day_stat['count'],
            'correct': day_stat['correct']
        })
    
    return jsonify({
        'daily_data': daily_data,
        'total_practices': stats['total_practices'],
        'accuracy': stats['accuracy']
    })