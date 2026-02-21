from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

class User(UserMixin, db.Model):
    """用戶模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256))
    role = db.Column(db.String(20), default='student')  # student, teacher, admin
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # 關係
    exercise_records = db.relationship('ExerciseRecord', backref='user', lazy='dynamic')
    wrong_questions = db.relationship('WrongQuestion', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        """設置密碼"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """檢查密碼"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """檢查是否係管理員"""
        return self.role == 'admin'
    
    def is_teacher(self):
        """檢查是否係教師"""
        return self.role == 'teacher'
    
    def is_student(self):
        """檢查是否係學生"""
        return self.role == 'student'
    
    def __repr__(self):
        return f'<User {self.username}>'

class Category(db.Model):
    """題目分類模型"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 關係
    questions = db.relationship('Question', backref='category', lazy='dynamic')
    children = db.relationship('Category', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Question(db.Model):
    """題目模型"""
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20), nullable=False)  # choice, fill_blank, sentence, reading, matching, ordering
    options = db.Column(db.JSON)  # 用於選擇題嘅選項
    correct_answer = db.Column(db.Text, nullable=False)
    explanation = db.Column(db.Text)
    difficulty = db.Column(db.String(10))  # 初級, 中級, 高級
    grade_level = db.Column(db.String(10))  # 小一, 小二, ..., 小六
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # 關係
    exercise_records = db.relationship('ExerciseRecord', backref='question', lazy='dynamic')
    wrong_questions = db.relationship('WrongQuestion', backref='question', lazy='dynamic')
    knowledge_points = db.relationship('KnowledgePoint', secondary='question_knowledge_points', backref='questions', lazy='dynamic')
    
    def get_options_list(self):
        """獲取選項列表"""
        if self.options and isinstance(self.options, list):
            return self.options
        return []
    
    def check_answer(self, user_answer):
        """檢查答案"""
        if self.question_type == 'choice':
            return str(user_answer) == str(self.correct_answer)
        elif self.question_type == 'fill_blank':
            # 填空題可能有多個答案，用逗號分隔
            correct_answers = [ans.strip() for ans in str(self.correct_answer).split(',')]
            user_answers = [ans.strip() for ans in str(user_answer).split(',')]
            return correct_answers == user_answers
        else:
            # 其他題型可能需要更複雜嘅檢查
            return str(user_answer).strip() == str(self.correct_answer).strip()
    
    def __repr__(self):
        return f'<Question {self.title}>'

class ExerciseRecord(db.Model):
    """練習記錄模型"""
    __tablename__ = 'exercise_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    user_answer = db.Column(db.Text)
    is_correct = db.Column(db.Boolean)
    time_spent = db.Column(db.Integer)  # 用時（秒）
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ExerciseRecord User:{self.user_id} Question:{self.question_id}>'

class WrongQuestion(db.Model):
    """錯題本模型"""
    __tablename__ = 'wrong_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    wrong_count = db.Column(db.Integer, default=1)
    last_wrong_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 唯一約束：一個用戶對一個題目只能有一條記錄
    __table_args__ = (db.UniqueConstraint('user_id', 'question_id', name='_user_question_uc'),)
    
    def __repr__(self):
        return f'<WrongQuestion User:{self.user_id} Question:{self.question_id}>'

class KnowledgePoint(db.Model):
    """知識點模型"""
    __tablename__ = 'knowledge_points'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<KnowledgePoint {self.name}>'

# 多對多關係表：題目-知識點
question_knowledge_points = db.Table('question_knowledge_points',
    db.Column('question_id', db.Integer, db.ForeignKey('questions.id'), primary_key=True),
    db.Column('knowledge_point_id', db.Integer, db.ForeignKey('knowledge_points.id'), primary_key=True),
    db.Column('created_at', db.DateTime, default=datetime.utcnow)
)

@login_manager.user_loader
def load_user(id):
    """加載用戶嘅回調函數"""
    return User.query.get(int(id))