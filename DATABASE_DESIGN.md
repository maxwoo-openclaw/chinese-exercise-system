# 數據庫設計（SQLAlchemy）

## 數據庫關係圖
```
User (用戶)
├── id (主鍵)
├── username (用戶名)
├── email (郵箱)
├── password_hash (密碼哈希)
├── role (角色: student/teacher/admin)
├── grade (年級: 1-6)
├── created_at (創建時間)
└── records (關聯: 練習記錄)

Category (分類)
├── id (主鍵)
├── name (分類名稱)
├── type (類型: grade/subject/difficulty/tag)
├── parent_id (父分類ID)
├── order (排序)
└── questions (關聯: 題目)

Question (題目)
├── id (主鍵)
├── title (題目標題)
├── content (題目內容)
├── question_type (題型: choice/fill/sentence/reading)
├── options (選項 - JSON格式)
├── answer (答案)
├── explanation (解析)
├── difficulty (難度: 1-5)
├── points (分值)
├── created_by (創建者)
├── created_at (創建時間)
├── updated_at (更新時間)
├── is_active (是否啟用)
├── categories (多對多: 分類)
└── records (關聯: 練習記錄)

QuestionCategory (題目分類關聯表)
├── question_id (外鍵)
└── category_id (外鍵)

PracticeRecord (練習記錄)
├── id (主鍵)
├── user_id (用戶ID)
├── question_id (題目ID)
├── user_answer (用戶答案)
├── is_correct (是否正確)
├── time_spent (用時-秒)
├── created_at (創建時間)
└── session_id (練習會話ID)

PracticeSession (練習會話)
├── id (主鍵)
├── user_id (用戶ID)
├── session_type (會話類型: random/chapter/exam)
├── category_ids (分類IDs - JSON)
├── total_questions (總題數)
├── correct_count (正確數)
├── total_score (總分)
├── start_time (開始時間)
└── end_time (結束時間)
```

## 詳細模型設計

### 1. User 模型
```python
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    role = db.Column(db.String(20), default='student')  # student, teacher, admin
    grade = db.Column(db.Integer)  # 1-6
    real_name = db.Column(db.String(64))
    school = db.Column(db.String(128))
    avatar = db.Column(db.String(256))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # 關係
    records = db.relationship('PracticeRecord', backref='user', lazy='dynamic')
    sessions = db.relationship('PracticeSession', backref='user', lazy='dynamic')
```

### 2. Category 模型
```python
class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)  # grade, subject, difficulty, tag
    color = db.Column(db.String(20))  # 用於前端顯示的顏色
    icon = db.Column(db.String(50))   # 圖標類名
    order = db.Column(db.Integer, default=0)
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    is_active = db.Column(db.Boolean, default=True)
    
    # 自引用關係
    parent = db.relationship('Category', remote_side=[id], backref='children')
    
    # 多對多關係
    questions = db.relationship('Question', secondary='question_categories', backref='categories')
```

### 3. Question 模型
```python
class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    content = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(30), nullable=False)  # choice, fill, sentence, reading, match, sort
    options = db.Column(db.JSON)  # 存儲選項，JSON格式
    answer = db.Column(db.Text, nullable=False)
    explanation = db.Column(db.Text)
    difficulty = db.Column(db.Integer, default=3)  # 1-5
    points = db.Column(db.Integer, default=10)
    hint = db.Column(db.Text)  # 提示
    image_url = db.Column(db.String(256))  # 題目圖片
    audio_url = db.Column(db.String(256))  # 題目音頻
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    review_status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    
    # 關係
    creator = db.relationship('User', backref='created_questions')
    records = db.relationship('PracticeRecord', backref='question', lazy='dynamic')
```

### 4. PracticeRecord 模型
```python
class PracticeRecord(db.Model):
    __tablename__ = 'practice_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    user_answer = db.Column(db.Text)
    is_correct = db.Column(db.Boolean)
    score = db.Column(db.Float)  # 得分
    time_spent = db.Column(db.Integer)  # 用時（秒）
    session_id = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 索引
    __table_args__ = (
        db.Index('idx_user_question', 'user_id', 'question_id'),
        db.Index('idx_user_session', 'user_id', 'session_id'),
    )
```

### 5. PracticeSession 模型
```python
class PracticeSession(db.Model):
    __tablename__ = 'practice_sessions'
    
    id = db.Column(db.String(50), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_type = db.Column(db.String(20))  # random, chapter, exam, review
    category_ids = db.Column(db.JSON)  # 分類ID列表
    total_questions = db.Column(db.Integer, default=0)
    completed_questions = db.Column(db.Integer, default=0)
    correct_count = db.Column(db.Integer, default=0)
    total_score = db.Column(db.Float, default=0.0)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    duration = db.Column(db.Integer)  # 總用時（秒）
    status = db.Column(db.String(20), default='in_progress')  # in_progress, completed, abandoned
    
    # 關係
    records = db.relationship('PracticeRecord', backref='session', lazy='dynamic')
```

### 6. 關聯表
```python
question_categories = db.Table('question_categories',
    db.Column('question_id', db.Integer, db.ForeignKey('questions.id'), primary_key=True),
    db.Column('category_id', db.Integer, db.ForeignKey('categories.id'), primary_key=True),
    db.Column('created_at', db.DateTime, default=datetime.utcnow)
)
```

## 數據初始化
系統需要預先插入以下基礎數據：
1. 年級分類：小一、小二、小三、小四、小五、小六
2. 科目分類：中文、數學、英文、常識、普通話
3. 難度分級：初級、中級、高級
4. 管理員用戶：admin