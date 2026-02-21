from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.exercises import bp
from app.models import Question, ExerciseRecord, WrongQuestion, Category

@bp.route('/')
def browse():
    """瀏覽題庫"""
    # 獲取篩選參數
    grade = request.args.get('grade', '')
    category_id = request.args.get('category', '')
    difficulty = request.args.get('difficulty', '')
    page = request.args.get('page', 1, type=int)
    
    # 構建查詢
    query = Question.query.filter_by(is_active=True)
    
    if grade:
        query = query.filter_by(grade_level=grade)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    
    # 分頁
    questions = query.paginate(page=page, per_page=20, error_out=False)
    
    # 獲取分類列表
    categories = Category.query.all()
    
    return render_template('exercises/browse.html',
                         title='題庫瀏覽',
                         questions=questions,
                         categories=categories,
                         current_grade=grade,
                         current_category=category_id,
                         current_difficulty=difficulty)

@bp.route('/<int:question_id>')
@login_required
def practice(question_id):
    """練習單個題目"""
    question = Question.query.get_or_404(question_id)
    
    if not question.is_active:
        flash('該題目暫時不可用', 'warning')
        return redirect(url_for('exercises.browse'))
    
    return render_template('exercises/practice.html',
                         title='練習題目',
                         question=question)

@bp.route('/<int:question_id>/submit', methods=['POST'])
@login_required
def submit_answer(question_id):
    """提交答案"""
    question = Question.query.get_or_404(question_id)
    
    if not question.is_active:
        return jsonify({'error': '題目不可用'}), 400
    
    # 獲取用戶答案
    user_answer = request.form.get('answer', '').strip()
    time_spent = request.form.get('time_spent', 0, type=int)
    
    if not user_answer:
        return jsonify({'error': '請輸入答案'}), 400
    
    # 檢查答案
    is_correct = question.check_answer(user_answer)
    
    # 保存練習記錄
    record = ExerciseRecord(
        user_id=current_user.id,
        question_id=question.id,
        user_answer=user_answer,
        is_correct=is_correct,
        time_spent=time_spent
    )
    db.session.add(record)
    
    # 更新錯題本
    if not is_correct:
        wrong_question = WrongQuestion.query.filter_by(
            user_id=current_user.id,
            question_id=question.id
        ).first()
        
        if wrong_question:
            wrong_question.wrong_count += 1
            wrong_question.last_wrong_at = db.func.now()
        else:
            wrong_question = WrongQuestion(
                user_id=current_user.id,
                question_id=question.id
            )
            db.session.add(wrong_question)
    
    db.session.commit()
    
    # 返回結果
    return jsonify({
        'correct': is_correct,
        'correct_answer': question.correct_answer,
        'explanation': question.explanation
    })

@bp.route('/random')
@login_required
def random():
    """隨機練習"""
    # 獲取一個隨機題目
    question = Question.query.filter_by(is_active=True).order_by(db.func.random()).first()
    
    if not question:
        flash('暫無可用題目', 'warning')
        return redirect(url_for('exercises.browse'))
    
    return redirect(url_for('exercises.practice', question_id=question.id))

@bp.route('/wrong-questions')
@login_required
def wrong_questions():
    """錯題本"""
    page = request.args.get('page', 1, type=int)
    
    # 獲取用戶嘅錯題
    wrongs = WrongQuestion.query.filter_by(user_id=current_user.id)\
        .order_by(WrongQuestion.last_wrong_at.desc())\
        .paginate(page=page, per_page=20, error_out=False)
    
    return render_template('exercises/wrong_questions.html',
                         title='錯題本',
                         wrongs=wrongs)

@bp.route('/records')
@login_required
def records():
    """練習記錄"""
    page = request.args.get('page', 1, type=int)
    
    records = ExerciseRecord.query.filter_by(user_id=current_user.id)\
        .order_by(ExerciseRecord.created_at.desc())\
        .paginate(page=page, per_page=20, error_out=False)
    
    # 計算統計
    total = records.total
    correct = ExerciseRecord.query.filter_by(
        user_id=current_user.id,
        is_correct=True
    ).count()
    accuracy = (correct / total * 100) if total > 0 else 0
    
    return render_template('exercises/records.html',
                         title='練習記錄',
                         records=records,
                         total=total,
                         correct=correct,
                         accuracy=round(accuracy, 1))

@bp.route('/search')
def search():
    """搜索題目"""
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    if not query:
        return redirect(url_for('exercises.browse'))
    
    # 搜索題目
    questions = Question.query.filter(
        Question.is_active == True,
        db.or_(
            Question.title.ilike(f'%{query}%'),
            Question.content.ilike(f'%{query}%')
        )
    ).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('exercises/search.html',
                         title=f'搜索結果：{query}',
                         questions=questions,
                         query=query)

# API路由
@bp.route('/api/questions')
def api_questions():
    """API：獲取題目列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    grade = request.args.get('grade', '')
    difficulty = request.args.get('difficulty', '')
    order_by = request.args.get('order_by', 'id')  # id, newest, random
    
    query = Question.query.filter_by(is_active=True)
    
    if grade:
        query = query.filter_by(grade_level=grade)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    
    # 排序
    if order_by == 'newest':
        query = query.order_by(Question.created_at.desc())
    elif order_by == 'random':
        query = query.order_by(db.func.random())
    else:
        query = query.order_by(Question.id)
    
    # 分頁
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    questions = []
    for q in pagination.items:
        questions.append({
            'id': q.id,
            'title': q.title,
            'content': q.content,
            'question_type': q.question_type,
            'difficulty': q.difficulty,
            'grade_level': q.grade_level,
            'category': q.category.name if q.category else '',
            'created_at': q.created_at.isoformat() if q.created_at else None
        })
    
    return jsonify({
        'questions': questions,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'total': pagination.total,
        'pages': pagination.pages,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    })

@bp.route('/api/check-answer', methods=['POST'])
@login_required
def api_check_answer():
    """API：檢查答案（不保存記錄）"""
    question_id = request.form.get('question_id', type=int)
    user_answer = request.form.get('user_answer', '').strip()
    
    if not question_id or not user_answer:
        return jsonify({'error': '參數缺失'}), 400
    
    question = Question.query.get(question_id)
    if not question:
        return jsonify({'error': '題目不存在'}), 404
    
    is_correct = question.check_answer(user_answer)
    
    return jsonify({
        'correct': is_correct,
        'correct_answer': question.correct_answer,
        'explanation': question.explanation
    })