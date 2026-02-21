from flask import redirect, url_for, request
from flask_admin import AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from flask_admin.form import Select2Widget
from flask_admin.model import typefmt
from flask_login import current_user
from wtforms import SelectField
from app import db
from app.models import User, Category, Question, PracticeRecord, PracticeSession

class AdminHomeView(AdminIndexView):
    """自定義管理首頁"""
    
    def is_accessible(self):
        return current_user.is_authenticated and current_user.is_admin()
    
    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('auth.login', next=request.url))
    
    @expose('/')
    def index(self):
        return self.render('admin/index.html')

class BaseModelView(ModelView):
    """基礎模型視圖"""
    
    def is_accessible(self):
        return current_user.is_authenticated and current_user.is_admin()
    
    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('auth.login', next=request.url))
    
    # 設置每頁顯示數量
    page_size = 50
    
    # 設置可排序列
    column_sortable_list = ['id', 'created_at']
    
    # 設置可搜索列
    column_searchable_list = []
    
    # 設置過濾器
    column_filters = []

class UserAdminView(BaseModelView):
    """用戶管理視圖"""
    
    column_list = ['id', 'username', 'email', 'role', 'grade', 'real_name', 'school', 'is_active', 'created_at']
    column_labels = {
        'id': 'ID',
        'username': '用戶名',
        'email': '電子郵件',
        'role': '角色',
        'grade': '年級',
        'real_name': '真實姓名',
        'school': '學校',
        'is_active': '是否啟用',
        'created_at': '創建時間',
        'last_login': '最後登錄'
    }
    
    column_searchable_list = ['username', 'email', 'real_name']
    column_filters = ['role', 'grade', 'is_active']
    
    form_columns = ['username', 'email', 'role', 'grade', 'real_name', 'school', 'is_active']
    form_choices = {
        'role': [
            ('student', '學生'),
            ('teacher', '教師'),
            ('admin', '管理員')
        ],
        'grade': [
            (1, '小一'),
            (2, '小二'),
            (3, '小三'),
            (4, '小四'),
            (5, '小五'),
            (6, '小六')
        ]
    }
    
    form_widget_args = {
        'password_hash': {
            'readonly': True
        }
    }
    
    def on_model_change(self, form, model, is_created):
        """在模型更改時觸發"""
        if is_created and 'password' in form:
            model.password = form.password.data

class CategoryAdminView(BaseModelView):
    """分類管理視圖"""
    
    column_list = ['id', 'name', 'type', 'description', 'order', 'parent', 'is_active']
    column_labels = {
        'id': 'ID',
        'name': '名稱',
        'type': '類型',
        'description': '描述',
        'order': '排序',
        'parent': '父分類',
        'is_active': '是否啟用',
        'color': '顏色',
        'icon': '圖標'
    }
    
    column_searchable_list = ['name', 'description']
    column_filters = ['type', 'is_active']
    
    form_columns = ['name', 'type', 'description', 'color', 'icon', 'order', 'parent', 'is_active']
    form_choices = {
        'type': [
            ('grade', '年級'),
            ('subject', '科目'),
            ('difficulty', '難度'),
            ('tag', '標籤')
        ]
    }
    
    form_widget_args = {
        'description': {
            'rows': 3
        }
    }

class QuestionAdminView(BaseModelView):
    """題目管理視圖"""
    
    column_list = ['id', 'title', 'question_type', 'difficulty', 'points', 'created_by', 'review_status', 'is_active', 'created_at']
    column_labels = {
        'id': 'ID',
        'title': '標題',
        'question_type': '題型',
        'difficulty': '難度',
        'points': '分值',
        'created_by': '創建者',
        'review_status': '審核狀態',
        'is_active': '是否啟用',
        'created_at': '創建時間'
    }
    
    column_searchable_list = ['title', 'content']
    column_filters = ['question_type', 'difficulty', 'review_status', 'is_active']
    
    form_columns = [
        'title', 'content', 'question_type', 'options', 'answer', 'explanation',
        'hint', 'difficulty', 'points', 'categories', 'review_status',
        'review_notes', 'is_active'
    ]
    
    form_choices = {
        'question_type': [
            ('choice', '選擇題'),
            ('fill', '填空題'),
            ('sentence', '造句題'),
            ('reading', '閱讀理解'),
            ('match', '連線題'),
            ('sort', '排序題')
        ],
        'difficulty': [
            (1, '非常簡單'),
            (2, '簡單'),
            (3, '中等'),
            (4, '困難'),
            (5, '非常困難')
        ],
        'review_status': [
            ('pending', '待審核'),
            ('approved', '已通過'),
            ('rejected', '已拒絕')
        ]
    }
    
    form_widget_args = {
        'content': {
            'rows': 5
        },
        'answer': {
            'rows': 3
        },
        'explanation': {
            'rows': 5
        },
        'hint': {
            'rows': 3
        },
        'review_notes': {
            'rows': 3
        }
    }
    
    form_overrides = {
        'options': Select2Widget
    }
    
    def on_model_change(self, form, model, is_created):
        """在模型更改時觸發"""
        if is_created and not model.created_by:
            model.created_by = current_user.id

class PracticeRecordAdminView(BaseModelView):
    """練習記錄管理視圖"""
    
    column_list = ['id', 'user', 'question', 'is_correct', 'score', 'time_spent', 'created_at']
    column_labels = {
        'id': 'ID',
        'user': '用戶',
        'question': '題目',
        'is_correct': '是否正確',
        'score': '得分',
        'time_spent': '用時(秒)',
        'created_at': '創建時間',
        'session_id': '會話ID'
    }
    
    column_filters = ['is_correct', 'session_id']
    
    form_columns = ['user', 'question', 'user_answer', 'is_correct', 'score', 'time_spent', 'session_id']
    
    form_widget_args = {
        'user_answer': {
            'rows': 3
        }
    }
    
    can_create = False  # 禁止創建記錄
    can_edit = False    # 禁止編輯記錄

class PracticeSessionAdminView(BaseModelView):
    """練習會話管理視圖"""
    
    column_list = ['id', 'user', 'session_type', 'total_questions', 'completed_questions', 'correct_count', 'total_score', 'status', 'start_time']
    column_labels = {
        'id': 'ID',
        'user': '用戶',
        'session_type': '會話類型',
        'total_questions': '總題數',
        'completed_questions': '完成題數',
        'correct_count': '正確數',
        'total_score': '總分',
        'status': '狀態',
        'start_time': '開始時間',
        'end_time': '結束時間',
        'duration': '用時(秒)'
    }
    
    column_filters = ['session_type', 'status']
    
    form_columns = ['user', 'session_type', 'category_ids', 'status', 'start_time', 'end_time']
    
    form_choices = {
        'session_type': [
            ('random', '隨機練習'),
            ('chapter', '章節練習'),
            ('exam', '模擬考試'),
            ('review', '錯題重練')
        ],
        'status': [
            ('in_progress', '進行中'),
            ('completed', '已完成'),
            ('abandoned', '已放棄')
        ]
    }
    
    can_create = False  # 禁止創建會話

# 創建管理視圖實例
user_admin_view = UserAdminView(User, db.session, name='用戶管理', category='用戶')
category_admin_view = CategoryAdminView(Category, db.session, name='分類管理', category='內容')
question_admin_view = QuestionAdminView(Question, db.session, name='題目管理', category='內容')
record_admin_view = PracticeRecordAdminView(PracticeRecord, db.session, name='練習記錄', category='數據')
session_admin_view = PracticeSessionAdminView(PracticeSession, db.session, name='練習會話', category='數據')