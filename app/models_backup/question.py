import json
from datetime import datetime
from app import db

class Question(db.Model):
    """題目模型"""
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
    review_notes = db.Column(db.Text)  # 審核備註
    
    # 關係
    records = db.relationship('PracticeRecord', backref='question', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Question {self.id}: {self.title[:50]}...>'
    
    @property
    def type_display(self):
        """獲取題型顯示名稱"""
        type_map = {
            'choice': '選擇題',
            'fill': '填空題',
            'sentence': '造句題',
            'reading': '閱讀理解',
            'match': '連線題',
            'sort': '排序題'
        }
        return type_map.get(self.question_type, self.question_type)
    
    @property
    def difficulty_display(self):
        """獲取難度顯示名稱"""
        difficulty_map = {
            1: '非常簡單',
            2: '簡單',
            3: '中等',
            4: '困難',
            5: '非常困難'
        }
        return difficulty_map.get(self.difficulty, '未知')
    
    def get_options_list(self):
        """獲取選項列表"""
        if not self.options:
            return []
        
        try:
            if isinstance(self.options, str):
                options_data = json.loads(self.options)
            else:
                options_data = self.options
            
            if self.question_type == 'choice':
                return options_data.get('choices', [])
            elif self.question_type == 'match':
                return options_data.get('pairs', [])
            elif self.question_type == 'sort':
                return options_data.get('items', [])
            else:
                return []
        except (json.JSONDecodeError, AttributeError):
            return []
    
    def get_correct_answer_display(self):
        """獲取正確答案的顯示形式"""
        if self.question_type == 'choice':
            options = self.get_options_list()
            try:
                answer_index = int(self.answer) - 1
                if 0 <= answer_index < len(options):
                    return options[answer_index]
            except ValueError:
                pass
        return self.answer
    
    def check_answer(self, user_answer):
        """檢查用戶答案是否正確"""
        if self.question_type == 'choice':
            # 選擇題：比較答案索引
            try:
                return str(user_answer).strip() == str(self.answer).strip()
            except:
                return False
        elif self.question_type == 'fill':
            # 填空題：允許部分匹配
            correct_answers = [ans.strip() for ans in self.answer.split('|')]
            user_answers = [ans.strip() for ans in user_answer.split('|')]
            
            if len(correct_answers) != len(user_answers):
                return False
            
            for correct, user in zip(correct_answers, user_answers):
                if correct.lower() != user.lower():
                    return False
            return True
        else:
            # 其他題型：簡單字符串比較
            return str(user_answer).strip() == str(self.answer).strip()
    
    def calculate_score(self, user_answer, time_spent=None):
        """計算得分"""
        is_correct = self.check_answer(user_answer)
        
        if is_correct:
            # 基礎分數
            base_score = self.points
            
            # 時間獎勵（如果提供用時）
            time_bonus = 0
            if time_spent and time_spent < 30:  # 30秒內完成
                time_bonus = self.points * 0.2  # 20%獎勵
            
            return base_score + time_bonus
        else:
            return 0
    
    def to_dict(self, include_answer=False):
        """轉換為字典"""
        data = {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'question_type': self.question_type,
            'type_display': self.type_display,
            'difficulty': self.difficulty,
            'difficulty_display': self.difficulty_display,
            'points': self.points,
            'hint': self.hint,
            'explanation': self.explanation,
            'image_url': self.image_url,
            'audio_url': self.audio_url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'options': self.get_options_list(),
            'categories': [cat.to_dict() for cat in self.categories]
        }
        
        if include_answer:
            data['answer'] = self.answer
            data['correct_answer_display'] = self.get_correct_answer_display()
        
        return data
    
    @classmethod
    def get_by_filters(cls, grade=None, subject=None, difficulty=None, question_type=None, limit=20):
        """根據篩選條件獲取題目"""
        query = cls.query.filter_by(is_active=True, review_status='approved')
        
        if grade:
            # 通過分類關聯查詢
            query = query.join(cls.categories).filter(
                Category.type == 'grade',
                Category.name.like(f'%{grade}%')
            )
        
        if subject:
            query = query.join(cls.categories).filter(
                Category.type == 'subject',
                Category.id == subject
            )
        
        if difficulty:
            query = query.join(cls.categories).filter(
                Category.type == 'difficulty',
                Category.id == difficulty
            )
        
        if question_type:
            query = query.filter_by(question_type=question_type)
        
        return query.order_by(db.func.random()).limit(limit).all()