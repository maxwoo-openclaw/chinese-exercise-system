#!/usr/bin/env python3
"""
初始化數據庫腳本
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Question, Category
from werkzeug.security import generate_password_hash

def init_database():
    """初始化數據庫"""
    print("正在創建數據庫...")
    
    app = create_app()
    with app.app_context():
        # 創建所有表
        db.create_all()
        print("✓ 數據表創建完成")
        
        # 創建默認分類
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
                print(f"✓ 創建分類: {cat_data['name']}")
        
        db.session.commit()
        
        # 創建示例題目
        chinese_category = Category.query.filter_by(name='中文').first()
        if chinese_category:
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
                    print(f"✓ 創建題目: {q_data['title']}")
            
            db.session.commit()
        
        # 創建管理員帳戶
        admin = User.query.filter_by(email='admin@example.com').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@example.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                is_active=True
            )
            db.session.add(admin)
            db.session.commit()
            print("✓ 創建管理員帳戶: admin@example.com / admin123")
        
        print("\n✅ 數據庫初始化完成！")

def create_admin(username='admin', email='admin@example.com', password='admin123'):
    """創建管理員帳戶"""
    app = create_app()
    with app.app_context():
        admin = User.query.filter_by(email=email).first()
        if admin:
            print(f"❌ 郵箱 {email} 已經存在！")
            return
        
        admin = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='admin',
            is_active=True
        )
        
        db.session.add(admin)
        db.session.commit()
        print(f"✅ 管理員帳戶創建成功！")
        print(f"   用戶名: {username}")
        print(f"   郵箱: {email}")
        print(f"   密碼: {password}")

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='數據庫初始化工具')
    parser.add_argument('action', choices=['init', 'create-admin'], help='執行動作')
    parser.add_argument('--username', default='admin', help='管理員用戶名')
    parser.add_argument('--email', default='admin@example.com', help='管理員郵箱')
    parser.add_argument('--password', default='admin123', help='管理員密碼')
    
    args = parser.parse_args()
    
    if args.action == 'init':
        init_database()
    elif args.action == 'create-admin':
        create_admin(args.username, args.email, args.password)