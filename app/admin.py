from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from flask_admin.menu import MenuLink
from flask_login import current_user
from app import db
from app.models import User, Question, Category, ExerciseRecord, WrongQuestion, KnowledgePoint

class AdminModelView(ModelView):
    """自定義管理視圖基類"""
    
    def is_accessible(self):
        """檢查是否可訪問"""
        return current_user.is_authenticated and current_user.is_admin()
    
    def inaccessible_callback(self, name, **kwargs):
        """無權限訪問時嘅回調"""
        from flask import redirect, url_for, flash
        flash('您沒有權限訪問管理頁面', 'danger')
        return redirect(url_for('auth.login'))

class UserAdminView(AdminModelView):
    """用戶管理視圖"""
    column_list = ['id', 'username', 'email', 'role', 'is_active', 'created_at']
    column_searchable_list = ['username', 'email']
    column_filters = ['role', 'is_active']
    column_editable_list = ['role', 'is_active']
    form_columns = ['username', 'email', 'role', 'is_active']
    
    def on_model_change(self, form, model, is_created):
        """模型變更時嘅處理"""
        if is_created and 'password' in form:
            model.set_password(form.password.data)

class QuestionAdminView(AdminModelView):
    """題目管理視圖"""
    column_list = ['id', 'title', 'question_type', 'difficulty', 'grade_level', 'category', 'created_at']
    column_searchable_list = ['title', 'content']
    column_filters = ['question_type', 'difficulty', 'grade_level', 'category.name']
    column_editable_list = ['difficulty', 'grade_level', 'is_active']
    form_columns = ['title', 'content', 'question_type', 'options', 'correct_answer', 
                   'explanation', 'difficulty', 'grade_level', 'category', 'is_active']
    
    form_widget_args = {
        'content': {
            'rows': 5
        },
        'explanation': {
            'rows': 3
        }
    }
    
    def on_model_change(self, form, model, is_created):
        """模型變更時嘅處理"""
        if is_created and not model.created_by and current_user.is_authenticated:
            model.created_by = current_user.id

class CategoryAdminView(AdminModelView):
    """分類管理視圖"""
    column_list = ['id', 'name', 'description', 'parent', 'created_at']
    column_searchable_list = ['name', 'description']
    form_columns = ['name', 'description', 'parent']

class ExerciseRecordAdminView(AdminModelView):
    """練習記錄管理視圖"""
    column_list = ['id', 'user', 'question', 'is_correct', 'time_spent', 'created_at']
    column_filters = ['is_correct', 'user.username', 'question.title']
    column_searchable_list = ['user_answer']
    form_columns = ['user', 'question', 'user_answer', 'is_correct', 'time_spent']
    
    can_create = False  # 練習記錄應該由系統自動創建

class KnowledgePointAdminView(AdminModelView):
    """知識點管理視圖"""
    column_list = ['id', 'name', 'description', 'category', 'created_at']
    column_searchable_list = ['name', 'description']
    column_filters = ['category.name']
    form_columns = ['name', 'description', 'category', 'questions']

def init_admin(app):
    """初始化管理界面"""
    admin = Admin(
        app,
        name='中文小學練習題系統',
        template_mode='bootstrap4',
        base_template='admin/base.html'
    )
    
    # 添加視圖
    admin.add_view(UserAdminView(User, db.session, name='用戶管理', category='用戶'))
    admin.add_view(QuestionAdminView(Question, db.session, name='題目管理', category='內容'))
    admin.add_view(CategoryAdminView(Category, db.session, name='分類管理', category='內容'))
    admin.add_view(ExerciseRecordAdminView(ExerciseRecord, db.session, name='練習記錄', category='數據'))
    admin.add_view(KnowledgePointAdminView(KnowledgePoint, db.session, name='知識點管理', category='內容'))
    
    # 添加自定義鏈接
    admin.add_link(MenuLink(name='返回網站', url='/'))
    admin.add_link(MenuLink(name='登出', url='/auth/logout'))
    
    return admin