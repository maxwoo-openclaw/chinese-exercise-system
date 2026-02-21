#!/usr/bin/env python3
"""
中文小學練習題系統 - 啟動腳本
"""

import os
import sys
from app import create_app, db
from app.models import User, Question, Category, ExerciseRecord, WrongQuestion, KnowledgePoint
from flask_migrate import Migrate

# 添加項目根目錄到Python路徑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 獲取配置類
config_name = os.getenv('FLASK_CONFIG') or 'development'
if config_name == 'development':
    from config import DevelopmentConfig as Config
elif config_name == 'testing':
    from config import TestingConfig as Config
elif config_name == 'production':
    from config import ProductionConfig as Config
else:
    from config import DevelopmentConfig as Config

app = create_app(Config)
migrate = Migrate(app, db)

@app.shell_context_processor
def make_shell_context():
    """為Flask shell添加上下文"""
    return {
        'db': db,
        'User': User,
        'Question': Question,
        'Category': Category,
        'ExerciseRecord': ExerciseRecord,
        'WrongQuestion': WrongQuestion,
        'KnowledgePoint': KnowledgePoint
    }

@app.cli.command('init-db')
def init_db_command():
    """初始化數據庫命令"""
    import click
    
    @click.command('init-db')
    def init_db():
        """初始化數據庫"""
        click.echo('正在創建數據庫...')
        db.create_all()
        
        # 創建默認分類
        from app.models import Category
        default_categories = [
            {'name': '中文', 'description': '中文科目相關題目'},
            {'name': '數學', 'description': '數學科目相關題目'},
            {'name': '英文', 'description': '英文科目相關題目'},
            {'name': '常識', 'description': '常識科目相關題目'},
            {'name': '普通話', 'description': '普通話科目相關題目'},
        ]
        
        for cat_data in default_categories:
            category = Category.query.filter_by(name=cat_data['name']).first()
            if not category:
                category = Category(**cat_data)
                db.session.add(category)
        
        db.session.commit()
        click.echo('數據庫初始化完成！')
    
    return init_db

@app.cli.command('create-sample-questions')
def create_sample_questions_command():
    """創建示例題目命令"""
    import click
    from app.models import Question, Category
    
    @click.command('create-sample-questions')
    def create_sample_questions():
        """創建示例題目"""
        click.echo('正在創建示例題目...')
        
        # 獲取中文分類
        chinese_category = Category.query.filter_by(name='中文').first()
        
        if not chinese_category:
            click.echo('錯誤：找不到中文分類，請先運行 init-db')
            return
        
        sample_questions = [
            {
                'title': '選擇正確嘅詞語填空',
                'content': '我今日好___（開心/傷心）去公園玩。',
                'question_type': 'choice',
                'options': ['開心', '傷心'],
                'correct_answer': '0',
                'explanation': '根據語境，去公園玩應該係開心嘅。',
                'difficulty': '初級',
                'grade_level': '小一',
                'category_id': chinese_category.id
            },
            {
                'title': '造句練習',
                'content': '用「美麗」造一個句子。',
                'question_type': 'sentence',
                'correct_answer': '公園裏面嘅花好美麗。',
                'explanation': '「美麗」可以用嚟形容風景、事物等。',
                'difficulty': '初級',
                'grade_level': '小一',
                'category_id': chinese_category.id
            },
            {
                'title': '填空題',
                'content': '太陽從___邊升起，從___邊落下。',
                'question_type': 'fill_blank',
                'correct_answer': '東,西',
                'explanation': '太陽每日從東方升起，西方落下。',
                'difficulty': '初級',
                'grade_level': '小二',
                'category_id': chinese_category.id
            }
        ]
        
        for q_data in sample_questions:
            question = Question.query.filter_by(title=q_data['title']).first()
            if not question:
                question = Question(**q_data)
                db.session.add(question)
        
        db.session.commit()
        click.echo(f'成功創建 {len(sample_questions)} 個示例題目！')
    
    return create_sample_questions

@app.cli.command('create-admin')
def create_admin_command():
    """創建管理員帳戶命令"""
    import click
    from werkzeug.security import generate_password_hash
    
    @click.command('create-admin')
    @click.option('--username', prompt='管理員用戶名', default='admin')
    @click.option('--email', prompt='管理員郵箱', default='admin@example.com')
    @click.option('--password', prompt='管理員密碼', hide_input=True, confirmation_prompt=True)
    def create_admin(username, email, password):
        """創建管理員帳戶"""
        from app.models import User
        
        # 檢查是否已存在
        admin = User.query.filter_by(email=email).first()
        if admin:
            click.echo(f'錯誤：郵箱 {email} 已經存在！')
            return
        
        # 創建管理員
        admin = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='admin',
            is_active=True
        )
        
        db.session.add(admin)
        db.session.commit()
        click.echo(f'管理員帳戶創建成功！\n用戶名: {username}\n郵箱: {email}')
    
    return create_admin

if __name__ == '__main__':
    # 運行開發服務器
    app.run(host='0.0.0.0', port=5000, debug=True)