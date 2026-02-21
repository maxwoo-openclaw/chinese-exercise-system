# 中文小學練習題系統

一個基於Flask嘅中文小學練習題網站，支持多種題目類型同完整嘅管理功能。

## 功能特色

### 🎯 核心功能
- 多種題目類型：選擇題、填空題、造句題、閱讀理解等
- 完整嘅用戶系統：學生、教師、管理員三種角色
- 題目分類：年級、科目、難度分級
- 練習記錄同成績統計
- 錯題本功能

### 🛠️ 技術棧
- **後端**: Flask 2.3 + SQLAlchemy 2.0
- **前端**: Bootstrap 5 + jQuery
- **管理**: Flask-Admin
- **數據庫**: SQLite (開發) / PostgreSQL (生產)

## 快速開始

### 1. 環境設置
```bash
# 克隆項目
git clone <項目地址>
cd chinese_exercise_system

# 創建虛擬環境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt
```

### 2. 配置
```bash
# 複製環境變量文件
cp .env.example .env

# 編輯 .env 文件，設置數據庫連接等配置
```

### 3. 初始化數據庫
```bash
# 初始化數據庫
flask init-db

# 創建示例題目
flask create-sample-questions

# 創建管理員帳戶
flask create-admin
```

### 4. 運行開發服務器
```bash
python run.py
```

### 5. 訪問網站
- 網站首頁: http://localhost:5000
- 後台管理: http://localhost:5000/admin
  - 默認管理員帳號: admin@example.com
  - 默認密碼: admin123

## 項目結構

```
chinese_exercise_system/
├── app/                    # 主應用程序
│   ├── __init__.py        # 應用工廠
│   ├── models.py          # 數據庫模型
│   ├── admin.py           # Flask-Admin配置
│   ├── auth/              # 認證藍圖
│   ├── exercises/         # 練習藍圖
│   ├── admin_panel/       # 管理藍圖
│   ├── static/            # 靜態文件
│   └── templates/         # 模板文件
├── migrations/            # 數據庫遷移
├── tests/                 # 測試文件
├── requirements.txt       # Python依賴
├── config.py              # 配置
├── run.py                 # 啟動腳本
└── .env.example           # 環境變量示例
```

## 數據庫設計

系統包含以下主要數據表：

1. **users** - 用戶信息
2. **questions** - 題目信息
3. **categories** - 分類信息
4. **exercise_records** - 練習記錄
5. **wrong_questions** - 錯題本
6. **knowledge_points** - 知識點

## 題目類型支持

1. **選擇題** - 單選/多選
2. **填空題** - 文本填空
3. **造句題** - 句子創作
4. **閱讀理解** - 文章+問題
5. **連線題** - 配對題
6. **排序題** - 順序排列

## 部署

### 開發環境
```bash
python run.py
```

### 生產環境
```bash
# 使用Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"

# 配合Nginx
# 參考 deployment/nginx.conf
```

### Docker部署
```bash
docker build -t chinese-exercise-system .
docker run -p 5000:5000 chinese-exercise-system
```

## API文檔

系統提供RESTful API接口：

- `GET /api/questions` - 獲取題目列表
- `GET /api/questions/<id>` - 獲取單個題目
- `POST /api/exercises` - 提交練習
- `GET /api/statistics` - 獲取統計數據

## 開發指南

### 添加新題目類型
1. 在 `app/models.py` 中添加新嘅題目類型
2. 在 `app/exercises/views.py` 中添加處理邏輯
3. 在 `app/templates/exercises/` 中添加對應模板

### 自定義主題
修改 `app/static/css/custom.css` 文件

### 添加新語言
1. 創建新嘅語言文件在 `app/translations/`
2. 更新配置文件中嘅語言設置

## 貢獻

歡迎提交Issue同Pull Request！

## 許可證

MIT License