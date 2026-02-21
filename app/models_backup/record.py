import uuid
from datetime import datetime, timedelta
from app import db

class PracticeRecord(db.Model):
    """練習記錄模型"""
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
        db.Index('idx_user_created', 'user_id', 'created_at'),
    )
    
    def __repr__(self):
        return f'<PracticeRecord {self.id}: User {self.user_id}, Question {self.question_id}>'
    
    @classmethod
    def create_record(cls, user_id, question_id, user_answer, time_spent=None, session_id=None):
        """創建練習記錄"""
        question = db.session.get(Question, question_id)
        if not question:
            return None
        
        is_correct = question.check_answer(user_answer)
        score = question.calculate_score(user_answer, time_spent)
        
        record = cls(
            user_id=user_id,
            question_id=question_id,
            user_answer=user_answer,
            is_correct=is_correct,
            score=score,
            time_spent=time_spent,
            session_id=session_id
        )
        
        db.session.add(record)
        db.session.commit()
        
        return record
    
    @classmethod
    def get_user_stats(cls, user_id, days=30):
        """獲取用戶統計數據"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        # 總練習次數
        total = cls.query.filter_by(user_id=user_id).filter(
            cls.created_at >= since_date
        ).count()
        
        # 正確次數
        correct = cls.query.filter_by(user_id=user_id, is_correct=True).filter(
            cls.created_at >= since_date
        ).count()
        
        # 準確率
        accuracy = (correct / total * 100) if total > 0 else 0
        
        # 平均用時
        avg_time = db.session.query(db.func.avg(cls.time_spent)).filter(
            cls.user_id == user_id,
            cls.time_spent.isnot(None),
            cls.created_at >= since_date
        ).scalar() or 0
        
        # 每日練習統計
        daily_stats = db.session.query(
            db.func.date(cls.created_at).label('date'),
            db.func.count().label('count'),
            db.func.sum(db.case((cls.is_correct == True, 1), else_=0)).label('correct')
        ).filter(
            cls.user_id == user_id,
            cls.created_at >= since_date
        ).group_by(
            db.func.date(cls.created_at)
        ).order_by(
            db.func.date(cls.created_at)
        ).all()
        
        return {
            'total_practices': total,
            'correct_count': correct,
            'accuracy': round(accuracy, 1),
            'avg_time_spent': round(avg_time, 1),
            'daily_stats': [
                {
                    'date': stat.date.isoformat() if hasattr(stat.date, 'isoformat') else str(stat.date),
                    'count': stat.count,
                    'correct': stat.correct or 0
                }
                for stat in daily_stats
            ]
        }
    
    @classmethod
    def get_wrong_questions(cls, user_id, limit=50):
        """獲取用戶的錯題"""
        return cls.query.filter_by(
            user_id=user_id,
            is_correct=False
        ).order_by(
            cls.created_at.desc()
        ).limit(limit).all()

class PracticeSession(db.Model):
    """練習會話模型"""
    __tablename__ = 'practice_sessions'
    
    id = db.Column(db.String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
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
    records = db.relationship('PracticeRecord', backref='session', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<PracticeSession {self.id}: {self.session_type}>'
    
    @classmethod
    def create_session(cls, user_id, session_type, category_ids=None):
        """創建新的練習會話"""
        session = cls(
            user_id=user_id,
            session_type=session_type,
            category_ids=category_ids or []
        )
        
        db.session.add(session)
        db.session.commit()
        
        return session
    
    def add_question(self, question_id):
        """添加題目到會話"""
        self.total_questions += 1
        db.session.commit()
    
    def update_stats(self):
        """更新會話統計"""
        records = self.records.all()
        
        self.completed_questions = len(records)
        self.correct_count = sum(1 for r in records if r.is_correct)
        self.total_score = sum(r.score or 0 for r in records)
        
        db.session.commit()
    
    def complete_session(self):
        """完成會話"""
        self.end_time = datetime.utcnow()
        
        if self.start_time and self.end_time:
            self.duration = int((self.end_time - self.start_time).total_seconds())
        
        self.status = 'completed'
        self.update_stats()
        db.session.commit()
    
    def abandon_session(self):
        """放棄會話"""
        self.end_time = datetime.utcnow()
        self.status = 'abandoned'
        db.session.commit()
    
    def get_session_summary(self):
        """獲取會話摘要"""
        accuracy = (self.correct_count / self.completed_questions * 100) if self.completed_questions > 0 else 0
        
        return {
            'session_id': self.id,
            'session_type': self.session_type,
            'total_questions': self.total_questions,
            'completed_questions': self.completed_questions,
            'correct_count': self.correct_count,
            'accuracy': round(accuracy, 1),
            'total_score': self.total_score,
            'duration': self.duration,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'status': self.status
        }
    
    @classmethod
    def get_user_sessions(cls, user_id, limit=20):
        """獲取用戶的練習會話"""
        return cls.query.filter_by(user_id=user_id).order_by(
            cls.start_time.desc()
        ).limit(limit).all()