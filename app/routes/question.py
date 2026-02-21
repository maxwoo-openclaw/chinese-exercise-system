import json
from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.routes import bp
from app.forms import QuestionForm, QuestionFilterForm
from app.models import Question, Category, PracticeRecord, PracticeSession

@bp.route('/questions')
def question_list():
    """題目列表頁面"""
    page = request.args.get('page', 1, type=int)
    
    # 獲取篩選參數
    grade = request.args.get('grade', type=int)
    subject = request.args.get('subject', type=int)
    difficulty = request.args.get('difficulty', type=int)
    question_type = request.args.get('question_type')
    
    # 構建查詢
    query = Question.query.filter_by(is_active=True, review_status='approved')
    
    if grade:
        query = query.join(Question.categories).filter(
            Category.type == 'grade',
            Category.id == grade
        )
    
    if subject:
        query = query.join(Question.categories).filter(
            Category.type == 'subject',
            Category.id == subject
        )
    
    if difficulty:
        query = query.join(Question.categories).filter(
            Category.type == 'difficulty',
            Category.id == difficulty
        )
    
    if question_type:
        query = query.filter_by(question_type=question_type)
    
    # 分頁
    questions = query.order_by(Question.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # 創建篩選表單
    form = QuestionFilterForm()
    
    # 填充分類選項
    form.grade.choices = [(0, '所有年級')] + [(c.id, c.name) for c in Category.get_grade_categories()]
    form.subject.choices = [(0, '所有科目')] + [(c.id, c.name) for c in Category.get_subject_categories()]
    form.difficulty.choices = [(0, '所有難度')] + [(c.id, c.name) for c in Category.get_difficulty_categories()]
    
    # 設置表單數據
    form.grade.data = grade or 0
    form.subject.data = subject or 0
    form.difficulty.data = difficulty or 0
    form.question_type.data = question_type or ''
    
    return render_template('question/list.html',
                         title='題目列表',
                         questions=questions,
                         form=form)

@bp.route('/questions/<int:question_id>')
def question_detail(question_id):
    """題目詳情頁面"""
    question = Question.query.get_or_404(question_id)
    
    # 檢查題目是否可用
    if not question.is_active or question.review_status != 'approved':
        flash('該題目不可用', 'warning')
        return redirect(url_for('question.question_list'))
    
    # 如果用戶已登錄，獲取練習記錄
    user_record = None
    if current_user.is_authenticated:
        user_record = PracticeRecord.query.filter_by(
            user_id=current_user.id,
            question_id=question_id
        ).order_by(PracticeRecord.created_at.desc()).first()
    
    return render_template('question/detail.html',
                         title=question.title,
                         question=question,
                         user_record=user_record)

@bp.route('/questions/create', methods=['GET', 'POST'])
@login_required
def create_question():
    """創建題目頁面"""
    # 檢查用戶權限
    if not current_user.is_teacher() and not current_user.is_admin():
        flash('只有教師和管理員可以創建題目', 'warning')
        return redirect(url_for('question.question_list'))
    
    form = QuestionForm()
    
    # 填充分類選項
    form.grade_category.choices = [(0, '選擇年級')] + [(c.id, c.name) for c in Category.get_grade_categories()]
    form.subject_category.choices = [(0, '選擇科目')] + [(c.id, c.name) for c in Category.get_subject_categories()]
    form.difficulty_category.choices = [(0, '選擇難度分類')] + [(c.id, c.name) for c in Category.get_difficulty_categories()]
    form.tag_categories.choices = [(c.id, c.name) for c in Category.get_tag_categories()]
    
    if form.validate_on_submit():
        # 創建題目
        question = Question(
            title=form.title.data,
            content=form.content.data,
            question_type=form.question_type.data,
            answer=form.answer.data,
            explanation=form.explanation.data,
            hint=form.hint.data,
            difficulty=form.difficulty.data,
            points=form.points.data,
            created_by=current_user.id
        )
        
        # 處理選項（如果是選擇題）
        if form.question_type.data == 'choice':
            options_data = form.get_options_data()
            if options_data:
                question.options = options_data
        
        # 添加分類
        categories_to_add = []
        
        if form.grade_category.data and form.grade_category.data != 0:
            categories_to_add.append(form.grade_category.data)
        
        if form.subject_category.data and form.subject_category.data != 0:
            categories_to_add.append(form.subject_category.data)
        
        if form.difficulty_category.data and form.difficulty_category.data != 0:
            categories_to_add.append(form.difficulty_category.data)
        
        if form.tag_categories.data:
            categories_to_add.extend(form.tag_categories.data)
        
        # 添加分類到題目
        for category_id in categories_to_add:
            category = Category.query.get(category_id)
            if category:
                question.categories.append(category)
        
        db.session.add(question)
        db.session.commit()
        
        flash('題目創建成功，等待管理員審核', 'success')
        return redirect(url_for('question.question_detail', question_id=question.id))
    
    return render_template('question/create.html',
                         title='創建題目',
                         form=form)

@bp.route('/practice/start', methods=['POST'])
@login_required
def start_practice():
    """開始練習"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '無效的請求數據'}), 400
    
    session_type = data.get('session_type', 'random')
    category_ids = data.get('category_ids', [])
    
    # 創建練習會話
    session = PracticeSession.create_session(
        user_id=current_user.id,
        session_type=session_type,
        category_ids=category_ids
    )
    
    # 獲取題目
    questions = Question.get_by_filters(
        grade=data.get('grade'),
        subject=data.get('subject'),
        difficulty=data.get('difficulty'),
        question_type=data.get('question_type'),
        limit=data.get('limit', 10)
    )
    
    # 添加題目到會話
    for question in questions:
        session.add_question(question.id)
    
    return jsonify({
        'session_id': session.id,
        'questions': [q.to_dict() for q in questions],
        'total_questions': len(questions)
    })

@bp.route('/practice/submit', methods=['POST'])
@login_required
def submit_practice():
    """提交練習答案"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '無效的請求數據'}), 400
    
    session_id = data.get('session_id')
    question_id = data.get('question_id')
    user_answer = data.get('answer')
    time_spent = data.get('time_spent')
    
    # 創建練習記錄
    record = PracticeRecord.create_record(
        user_id=current_user.id,
        question_id=question_id,
        user_answer=user_answer,
        time_spent=time_spent,
        session_id=session_id
    )
    
    if not record:
        return jsonify({'error': '題目不存在'}), 404
    
    # 獲取題目詳情
    question = Question.query.get(question_id)
    
    return jsonify({
        'record_id': record.id,
        'is_correct': record.is_correct,
        'score': record.score,
        'correct_answer': question.get_correct_answer_display(),
        'explanation': question.explanation
    })

@bp.route('/practice/complete', methods=['POST'])
@login_required
def complete_practice():
    """完成練習會話"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '無效的請求數據'}), 400
    
    session_id = data.get('session_id')
    
    # 獲取會話
    session = PracticeSession.query.get(session_id)
    if not session or session.user_id != current_user.id:
        return jsonify({'error': '會話不存在或無權訪問'}), 404
    
    # 完成會話
    session.complete_session()
    
    return jsonify(session.get_session_summary())