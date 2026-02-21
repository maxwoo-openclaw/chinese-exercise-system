from app import db
from datetime import datetime

class Category(db.Model):
    """分類模型"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)  # grade, subject, difficulty, tag
    color = db.Column(db.String(20), default='#6c757d')  # Bootstrap默認灰色
    icon = db.Column(db.String(50))
    order = db.Column(db.Integer, default=0)
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 自引用關係
    parent = db.relationship('Category', remote_side=[id], backref=db.backref('children', lazy='dynamic'))
    
    # 多對多關係
    questions = db.relationship('Question', secondary='question_categories', 
                               backref=db.backref('categories', lazy='dynamic'))
    
    def __repr__(self):
        return f'<Category {self.name} ({self.type})>'
    
    @classmethod
    def get_by_type(cls, type_name):
        """按類型獲取分類"""
        return cls.query.filter_by(type=type_name, is_active=True).order_by(cls.order).all()
    
    @classmethod
    def get_grade_categories(cls):
        """獲取年級分類"""
        return cls.get_by_type('grade')
    
    @classmethod
    def get_subject_categories(cls):
        """獲取科目分類"""
        return cls.get_by_type('subject')
    
    @classmethod
    def get_difficulty_categories(cls):
        """獲取難度分類"""
        return cls.get_by_type('difficulty')
    
    @classmethod
    def get_tag_categories(cls):
        """獲取標籤分類"""
        return cls.get_by_type('tag')
    
    def get_full_path(self):
        """獲取完整分類路徑"""
        path = []
        current = self
        while current:
            path.insert(0, current.name)
            current = current.parent
        return ' > '.join(path)
    
    def get_question_count(self):
        """獲取該分類下的題目數量"""
        return self.questions.filter_by(is_active=True).count()
    
    def to_dict(self):
        """轉換為字典"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'color': self.color,
            'icon': self.icon,
            'description': self.description,
            'question_count': self.get_question_count()
        }

# 題目分類關聯表
question_categories = db.Table('question_categories',
    db.Column('question_id', db.Integer, db.ForeignKey('questions.id'), primary_key=True),
    db.Column('category_id', db.Integer, db.ForeignKey('categories.id'), primary_key=True),
    db.Column('created_at', db.DateTime, default=datetime.utcnow)
)