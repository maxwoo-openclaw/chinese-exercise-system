from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_babel import Babel
from flask_migrate import Migrate
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
babel = Babel()
migrate = Migrate()

def create_app(config_class=Config):
    """應用程序工廠函數"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # 初始化擴展
    db.init_app(app)
    login_manager.init_app(app)
    babel.init_app(app)
    migrate.init_app(app, db)
    
    # 設置登錄視圖
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '請先登錄以訪問此頁面'
    login_manager.login_message_category = 'info'
    
    # 註冊藍圖
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.exercises import bp as exercises_bp
    app.register_blueprint(exercises_bp, url_prefix='/exercises')
    
    from app.admin_panel import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # 註冊主頁路由
    @app.route('/')
    def index():
        from flask import render_template
        from app.models import Question
        
        # 直接從數據庫加載最新題目
        latest_questions = Question.query.filter_by(is_active=True)\
            .order_by(Question.created_at.desc())\
            .limit(6)\
            .all()
        
        return render_template('index.html', latest_questions=latest_questions)
    
    # 測試路由
    @app.route('/test-questions')
    def test_questions():
        from flask import render_template
        from app.models import Question
        from flask import g
        
        # 獲取題目用於測試
        questions = Question.query.filter_by(is_active=True).limit(5).all()
        
        # 創建一個上下文函數供模板使用
        def get_questions():
            return questions
        
        return render_template('test_questions.html', get_questions=get_questions)
    
    # 初始化管理界面
    try:
        from flask_admin import Admin
        admin = Admin(app, name='中文小學練習題系統', template_mode='bootstrap4')
        
        # 添加管理視圖
        from app.models import User, Question, Category, ExerciseRecord
        from flask_admin.contrib.sqla import ModelView
        
        class AdminModelView(ModelView):
            def is_accessible(self):
                from flask_login import current_user
                return current_user.is_authenticated and current_user.is_admin()
        
        admin.add_view(AdminModelView(User, db.session, name='用戶管理'))
        admin.add_view(AdminModelView(Question, db.session, name='題目管理'))
        admin.add_view(AdminModelView(Category, db.session, name='分類管理'))
        admin.add_view(AdminModelView(ExerciseRecord, db.session, name='練習記錄'))
        
    except ImportError as e:
        # 如果admin模塊不存在，跳過初始化
        app.logger.warning(f'Flask-Admin初始化失敗: {e}')
    
    return app