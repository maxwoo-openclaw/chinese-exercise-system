#!/usr/bin/env python3
"""
小學練習題系統 - 功能演示
"""

import os
import sys
from datetime import datetime, timedelta

# 添加項目路徑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def print_header(title):
    """打印標題"""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def demo_project_structure():
    """演示項目結構"""
    print_header("項目結構演示")
    
    structure = {
        "核心文件": [
            "run.py - 啟動文件",
            "config.py - 配置文件",
            "requirements.txt - 依賴包列表"
        ],
        "應用目錄 (app/)": [
            "__init__.py - 應用初始化",
            "models/ - 數據庫模型",
            "  ├── user.py - 用戶模型",
            "  ├── question.py - 題目模型",
            "  ├── category.py - 分類模型",
            "  └── record.py - 記錄模型",
            "forms/ - 表單定義",
            "routes/ - 路由藍圖",
            "templates/ - HTML模板",
            "static/ - 靜態文件",
            "admin/ - 後台管理"
        ],
        "數據庫": [
            "migrations/ - 數據庫遷移",
            "app.db - SQLite數據庫文件"
        ],
        "文檔": [
            "README.md - 項目說明",
            "INSTALLATION_GUIDE.md - 安裝指南",
            "PROJECT_STRUCTURE.md - 項目結構",
            "DATABASE_DESIGN.md - 數據庫設計"
        ]
    }
    
    for category, items in structure.items():
        print(f"\n{category}:")
        for item in items:
            print(f"  {item}")

def demo_database_models():
    """演示數據庫模型"""
    print_header("數據庫模型演示")
    
    models = {
        "User (用戶)": {
            "字段": "id, username, email, password_hash, role, grade, real_name, school",
            "功能": "用戶認證、角色管理、個人資料",
            "關係": "一對多：練習記錄、練習會話"
        },
        "Category (分類)": {
            "字段": "id, name, type, description, color, icon, order, parent_id",
            "類型": "grade(年級), subject(科目), difficulty(難度), tag(標籤)",
            "關係": "多對多：題目"
        },
        "Question (題目)": {
            "字段": "id, title, content, question_type, options, answer, explanation, difficulty",
            "題型": "choice(選擇), fill(填空), sentence(造句), reading(閱讀)",
            "關係": "多對多：分類，一對多：練習記錄"
        },
        "PracticeRecord (練習記錄)": {
            "字段": "id, user_id, question_id, user_answer, is_correct, score, time_spent",
            "功能": "記錄每次練習的詳細信息",
            "統計": "準確率、用時分析、錯題統計"
        },
        "PracticeSession (練習會話)": {
            "字段": "id, user_id, session_type, total_questions, correct_count, total_score",
            "類型": "random(隨機), chapter(章節), exam(考試), review(複習)",
            "功能": "管理完整的練習會話"
        }
    }
    
    for model_name, info in models.items():
        print(f"\n{model_name}:")
        for key, value in info.items():
            print(f"  {key}: {value}")

def demo_features():
    """演示系統功能"""
    print_header("系統功能演示")
    
    features = [
        {
            "模塊": "用戶系統",
            "功能": [
                "用戶註冊/登錄/登出",
                "三種角色：學生、教師、管理員",
                "個人資料管理",
                "密碼重置"
            ]
        },
        {
            "模塊": "題目管理",
            "功能": [
                "多種題型：選擇、填空、造句、閱讀",
                "題目創建/編輯/刪除",
                "分類標籤：年級、科目、難度",
                "審核機制：待審核、已通過、已拒絕"
            ]
        },
        {
            "模塊": "練習系統",
            "功能": [
                "隨機練習：隨機抽取題目",
                "章節練習：按分類練習",
                "模擬考試：計時考試模式",
                "錯題重練：針對性練習"
            ]
        },
        {
            "模塊": "記錄統計",
            "功能": [
                "練習記錄保存",
                "成績統計分析",
                "學習進度追蹤",
                "錯題本功能"
            ]
        },
        {
            "模塊": "後台管理",
            "功能": [
                "基於Flask-Admin的完整後台",
                "用戶管理",
                "題目管理",
                "分類管理",
                "記錄查看"
            ]
        }
    ]
    
    for feature in features:
        print(f"\n{feature['模塊']}:")
        for func in feature['功能']:
            print(f"  ✓ {func}")

def demo_workflow():
    """演示用戶工作流程"""
    print_header("用戶工作流程演示")
    
    workflows = [
        {
            "用戶": "學生",
            "步驟": [
                "1. 註冊帳號並登錄",
                "2. 選擇年級和科目",
                "3. 開始隨機練習或章節練習",
                "4. 在線答題，即時反饋",
                "5. 查看練習統計和錯題本",
                "6. 針對錯題進行強化練習"
            ]
        },
        {
            "用戶": "教師",
            "步驟": [
                "1. 註冊教師帳號",
                "2. 創建新的練習題目",
                "3. 為題目添加分類標籤",
                "4. 查看學生的練習情況",
                "5. 分析學生的學習進度",
                "6. 根據需要調整題目"
            ]
        },
        {
            "用戶": "管理員",
            "步驟": [
                "1. 登錄後台管理系統",
                "2. 管理用戶帳號和權限",
                "3. 審核教師提交的題目",
                "4. 管理分類體系",
                "5. 查看系統統計數據",
                "6. 配置系統參數"
            ]
        }
    ]
    
    for workflow in workflows:
        print(f"\n{workflow['用戶']}工作流程:")
        for step in workflow['步驟']:
            print(f"  {step}")

def demo_apis():
    """演示API接口"""
    print_header("API接口演示")
    
    apis = [
        {
            "端點": "POST /practice/start",
            "參數": "session_type, category_ids, limit",
            "返回": "session_id, questions, total_questions",
            "功能": "開始新的練習會話"
        },
        {
            "端點": "POST /practice/submit",
            "參數": "session_id, question_id, answer, time_spent",
            "返回": "record_id, is_correct, score, correct_answer",
            "功能": "提交單個題目答案"
        },
        {
            "端點": "POST /practice/complete",
            "參數": "session_id",
            "返回": "session_summary",
            "功能": "完成練習會話"
        },
        {
            "端點": "GET /api/records/stats",
            "參數": "days (可選)",
            "返回": "total_practices, correct_count, accuracy, daily_stats",
            "功能": "獲取練習統計"
        },
        {
            "端點": "GET /api/records/daily",
            "參數": "days (可選)",
            "返回": "daily_data, total_practices, accuracy",
            "功能": "獲取每日統計圖表數據"
        }
    ]
    
    for api in apis:
        print(f"\n{api['端點']}")
        print(f"  參數: {api['參數']}")
        print(f"  返回: {api['返回']}")
        print(f"  功能: {api['功能']}")

def demo_installation():
    """演示安裝步驟"""
    print_header("快速安裝步驟")
    
    steps = [
        "1. 克隆項目: git clone <項目地址>",
        "2. 進入目錄: cd chinese_exercise_system",
        "3. 創建虛擬環境: python3 -m venv venv",
        "4. 激活環境: source venv/bin/activate (Linux/Mac)",
        "5. 安裝依賴: pip install -r requirements.txt",
        "6. 配置環境: cp .env.example .env",
        "7. 初始化數據庫: flask init-db",
        "8. 創建示例: flask create-sample-questions",
        "9. 運行應用: python run.py",
        "10. 訪問: http://localhost:5000"
    ]
    
    print("只需10步即可運行系統：")
    for i, step in enumerate(steps, 1):
        print(f"{step}")

def main():
    """主演示函數"""
    print("小學練習題系統 - 完整功能演示")
    print("=" * 60)
    
    demos = [
        ("項目結構", demo_project_structure),
        ("數據庫模型", demo_database_models),
        ("系統功能", demo_features),
        ("用戶工作流程", demo_workflow),
        ("API接口", demo_apis),
        ("快速安裝", demo_installation)
    ]
    
    for demo_name, demo_func in demos:
        try:
            demo_func()
            input("\n按Enter繼續...")
        except KeyboardInterrupt:
            print("\n演示中斷")
            break
        except Exception as e:
            print(f"\n演示錯誤: {e}")
            continue
    
    print_header("演示完成")
    print("\n🎉 系統演示完成！")
    print("\n下一步操作：")
    print("1. 按照安裝指南設置系統")
    print("2. 運行測試腳本驗證設置")
    print("3. 啟動應用並訪問後台管理")
    print("4. 創建更多題目和用戶")
    print("5. 根據需要定制功能")
    
    print("\n管理員登錄信息：")
    print("  URL: http://localhost:5000/admin")
    print("  用戶名: admin")
    print("  密碼: admin123")

if __name__ == "__main__":
    main()