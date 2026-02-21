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
    grade = db.Column(db.Integer)  # 1-6，對應小一至小六
    real_name = db.Column(db.String(64))
    school = db.Column(db.String(128))
    avatar = db.Column(db.String(256))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 關係
    records = db.relationship('PracticeRecord', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    sessions = db.relationship('PracticeSession', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    created_questions = db.relationship('Question', backref='creator', lazy='dynamic')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_teacher(self):
        return self.role == 'teacher'
    
    def is_student(self):
        return self.role == 'student'
    
    def get_grade_display(self):
        """獲取年級顯示名稱"""
        if self.grade:
            return f'小{self.grade}'
        return '未設置'
    
    def get_stats(self):
        """獲取用戶統計信息"""
        from .record import PracticeRecord, PracticeSession
        
        total_records = self.records.count()
        correct_records = self.records.filter_by(is_correct=True).count()
        accuracy = (correct_records / total_records * 100) if total_records > 0 else 0
        
        completed_sessions = self.sessions.filter_by(status='completed').count()
        
        return {
            'total_practices': total_records,
            'correct_count': correct_records,
            'accuracy': round(accuracy, 1),
            'completed_sessions': completed_sessions
        }
    
    def update_last_login(self):
        """更新最後登錄時間"""
        self.last_login = datetime.utcnow()
        db.session.commit()

@login_manager.user_loader
def load_user(user_id):
    """加載用戶回調函數"""
    return User.query.get(int(user_id))