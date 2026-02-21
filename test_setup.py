#!/usr/bin/env python3
"""
測試項目設置
"""

import os
import sys

def check_structure():
    """檢查項目結構"""
    required_dirs = [
        'app',
        'app/models',
        'app/forms',
        'app/routes',
        'app/templates',
        'app/static/css',
        'app/static/js',
        'app/static/images',
        'app/utils',
        'app/admin',
        'migrations'
    ]
    
    required_files = [
        'requirements.txt',
        'config.py',
        'run.py',
        'README.md',
        '.env.example',
        'app/__init__.py',
        'app/models/__init__.py',
        'app/models/user.py',
        'app/models/category.py',
        'app/models/question.py',
        'app/models/record.py',
        'app/forms/__init__.py',
        'app/forms/auth.py',
        'app/forms/question.py',
        'app/routes/__init__.py',
        'app/routes/auth.py',
        'app/routes/main.py',
        'app/routes/question.py',
        'app/routes/record.py',
        'app/templates/base.html',
        'app/templates/index.html',
        'app/static/css/style.css',
        'app/static/js/main.js',
        'app/static/js/practice.js',
        'app/admin/__init__.py',
        'app/admin/views.py'
    ]
    
    print("檢查項目結構...")
    
    # 檢查目錄
    missing_dirs = []
    for directory in required_dirs:
        if not os.path.exists(directory):
            missing_dirs.append(directory)
    
    if missing_dirs:
        print("❌ 缺少目錄:")
        for d in missing_dirs:
            print(f"  - {d}")
    else:
        print("✅ 所有目錄都存在")
    
    # 檢查文件
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ 缺少文件:")
        for f in missing_files:
            print(f"  - {f}")
    else:
        print("✅ 所有文件都存在")
    
    return len(missing_dirs) == 0 and len(missing_files) == 0

def check_requirements():
    """檢查依賴文件"""
    print("\n檢查requirements.txt...")
    
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt 不存在")
        return False
    
    with open('requirements.txt', 'r') as f:
        content = f.read()
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        
        required_packages = [
            'Flask',
            'Flask-SQLAlchemy',
            'Flask-Migrate',
            'Flask-Login',
            'Flask-WTF',
            'Flask-Admin'
        ]
        
        missing_packages = []
        for package in required_packages:
            if not any(package in line for line in lines):
                missing_packages.append(package)
        
        if missing_packages:
            print("❌ 缺少必要的包:")
            for p in missing_packages:
                print(f"  - {p}")
            return False
        else:
            print("✅ requirements.txt 包含所有必要包")
            return True

def check_config():
    """檢查配置文件"""
    print("\n檢查config.py...")
    
    if not os.path.exists('config.py'):
        print("❌ config.py 不存在")
        return False
    
    with open('config.py', 'r') as f:
        content = f.read()
        
        required_configs = [
            'class Config',
            'SECRET_KEY',
            'SQLALCHEMY_DATABASE_URI',
            'SQLALCHEMY_TRACK_MODIFICATIONS'
        ]
        
        missing_configs = []
        for config in required_configs:
            if config not in content:
                missing_configs.append(config)
        
        if missing_configs:
            print("❌ 缺少必要的配置:")
            for c in missing_configs:
                print(f"  - {c}")
            return False
        else:
            print("✅ config.py 包含所有必要配置")
            return True

def check_app_init():
    """檢查應用初始化"""
    print("\n檢查app/__init__.py...")
    
    if not os.path.exists('app/__init__.py'):
        print("❌ app/__init__.py 不存在")
        return False
    
    with open('app/__init__.py', 'r') as f:
        content = f.read()
        
        required_components = [
            'create_app',
            'db = SQLAlchemy()',
            'login_manager = LoginManager()',
            'admin = Admin'
        ]
        
        missing_components = []
        for component in required_components:
            if component not in content:
                missing_components.append(component)
        
        if missing_components:
            print("❌ 缺少必要的組件:")
            for c in missing_components:
                print(f"  - {c}")
            return False
        else:
            print("✅ app/__init__.py 包含所有必要組件")
            return True

def main():
    """主測試函數"""
    print("=" * 50)
    print("小學練習題系統 - 項目設置測試")
    print("=" * 50)
    
    tests = [
        ("項目結構", check_structure),
        ("依賴文件", check_requirements),
        ("配置文件", check_config),
        ("應用初始化", check_app_init)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ 測試失敗: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("測試結果:")
    print("=" * 50)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ 通過" if passed else "❌ 失敗"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 所有測試通過！項目設置正確。")
        print("\n下一步:")
        print("1. 複製 .env.example 為 .env")
        print("2. 設置虛擬環境: python -m venv venv")
        print("3. 激活虛擬環境並安裝依賴: pip install -r requirements.txt")
        print("4. 初始化數據庫: flask init-db")
        print("5. 運行應用: python run.py")
    else:
        print("⚠️  有些測試失敗，請檢查項目設置。")
    
    return all_passed

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)