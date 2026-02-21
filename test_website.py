#!/usr/bin/env python3
"""
測試網站功能
"""

import requests
import sys

BASE_URL = "http://localhost:5000"

def test_endpoint(url, name):
    """測試端點"""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print(f"✅ {name}: {url} (狀態碼: {response.status_code})")
            return True
        else:
            print(f"❌ {name}: {url} (狀態碼: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ {name}: {url} (錯誤: {e})")
        return False

def main():
    """主測試函數"""
    print("🔍 測試中文小學練習題網站...")
    print("=" * 50)
    
    endpoints = [
        ("首頁", "/"),
        ("題庫瀏覽", "/exercises/"),
        ("登入頁面", "/auth/login"),
        ("註冊頁面", "/auth/register"),
        ("管理後台", "/admin/"),
        ("隨機練習", "/exercises/random"),
    ]
    
    success_count = 0
    total_count = len(endpoints)
    
    for name, path in endpoints:
        url = BASE_URL + path
        if test_endpoint(url, name):
            success_count += 1
    
    print("=" * 50)
    print(f"📊 測試結果: {success_count}/{total_count} 個端點正常")
    
    if success_count == total_count:
        print("🎉 所有測試通過！網站運行正常。")
    else:
        print("⚠️  部分測試失敗，請檢查問題。")
    
    # 顯示訪問信息
    print("\n🌐 網站訪問信息:")
    print(f"   本地訪問: http://localhost:5000")
    print(f"   網絡訪問: http://192.168.128.62:5000")
    print(f"   管理後台: http://localhost:5000/admin")
    print(f"   測試帳戶: admin@example.com / admin123")
    
    return success_count == total_count

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)