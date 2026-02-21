# 項目結構說明

## 目錄結構

```
chinese_exercise_system/
├── app/                            # 主應用程序包
│   ├── __init__.py                # 應用工廠和擴展初始化
│   ├── models.py                  # 數據庫模型定義
│   ├── admin.py                   # Flask-Admin配置
│   ├── auth/                      # 認證藍圖
│   │   ├── __init__.py
│   │   ├── routes.py              # 認證路由
│   │   ├── forms.py               # 認證表單
│   │   └── templates/             # 認證模板
│   │       ├── auth/
│   │       │   ├── login.html
│   │       │   └── register.html
│   ├── exercises/                 # 練習藍圖
│   │   ├── __init__.py
│   │   ├── routes.py              # 練習路由
│   │   └── templates/             # 練習模板
│   │       ├── exercises/
│   │       │   ├── browse.html
│   │       │   ├── practice.html
│   │       │   ├── wrong_questions.html
│   │       │   └── records.html
│   ├── admin_panel/               # 管理面板藍圖
│   │   ├── __init__.py
│   │   ├── routes.py              # 管理面板路由
│   │   └── templates/             # 管理面板模板
│   │       ├── admin_panel/
│   │       │   ├── dashboard.html
│   │       │   └── statistics.html
│   ├── static/                    # 靜態文件
│   │   ├── css/
│   │   │   └── custom.css         # 自定義CSS
│   │   ├── js/
│   │   │   └── custom.js          # 自定義JavaScript
│   │   └── images/                # 圖片資源
│   └── templates/                 # 主模板
│       ├── base.html              # 基礎模板
│       ├── index.html             # 首頁
│       └── errors/                # 錯誤頁面
│           ├── 404.html
│           └── 500.html
├── migrations/                    # 數據庫遷移文件
├── tests/                         # 測試文件
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_models.py
│   └── test_exercises.py
├── config.py                      # 配置類
├── run.py                         # 啟動腳本
├── requirements.txt               # Python依賴
├── .env.example                   # 環境變量示例
├── README.md                      # 項目說明
├── INSTALLATION_GUIDE.md          # 安裝指南
├── PROJECT_STRUCTURE.md           # 項目結構文檔
└── DATABASE_DESIGN.md             # 數據庫設計文檔
```

## 文件說明

### 核心文件

1. **app/__init__.py** - 應用工廠，初始化所有擴展和藍圖
2. **app/models.py** - 數據庫模型定義（6個主要模型）
3. **app/admin.py** - Flask-Admin管理界面配置
4. **config.py** - 配置類，支持開發/測試/生產環境
5. **run.py** - 啟動腳本，包含CLI命令

### 藍圖結構

系統採用模塊化設計，分為三個主要藍圖：

#### 1. 認證藍圖 (auth/)
- 用戶註冊、登入、登出
- 個人資料管理
- 密碼修改

#### 2. 練習藍圖 (exercises/)
- 題庫瀏覽和搜索
- 題目練習和答案提交
- 錯題本功能
- 練習記錄查看
- API接口

#### 3. 管理面板藍圖 (admin_panel/)
- 教師/管理員儀表板
- 統計數據查看
- 題目管理界面
- 學生進度追蹤

### 數據庫設計

#### 主要數據表

1. **users** - 用戶信息表
   - id, username, email, password_hash, role, is_active
   - 支持三種角色：student, teacher, admin

2. **questions** - 題目表
   - id, title, content, question_type, options, correct_answer
   - 支持多種題型：choice, fill_blank, sentence, reading, matching, ordering

3. **categories** - 分類表
   - id, name, description, parent_id
   - 支持多級分類

4. **exercise_records** - 練習記錄表
   - id, user_id, question_id, user_answer, is_correct, time_spent

5. **wrong_questions** - 錯題本表
   - id, user_id, question_id, wrong_count, last_wrong_at

6. **knowledge_points** - 知識點表
   - id, name, description, category_id

7. **question_knowledge_points** - 題目-知識點關聯表（多對多）

### 前端技術棧

#### 核心框架
- **Bootstrap 5** - 響應式CSS框架
- **jQuery** - JavaScript庫，簡化DOM操作
- **Font Awesome** - 圖標庫

#### 自定義文件
- **custom.css** - 自定義樣式，包括：
  - 全局樣式和字體
  - 卡片和按鈕樣式
  - 練習題特殊樣式
  - 響應式設計
  - 動畫效果

- **custom.js** - 自定義JavaScript，包括：
  - 頁面初始化
  - 選擇題交互
  - 練習計時器
  - AJAX加載
  - 答案檢查
  - 工具函數

### 模板結構

#### 基礎模板 (base.html)
- 統一的HTML結構
- 導航欄和頁腳
- 消息提示系統
- 靜態資源加載

#### 頁面模板
- **index.html** - 首頁，展示系統功能和最新題目
- **auth/login.html** - 登入頁面
- **auth/register.html** - 註冊頁面
- **exercises/browse.html** - 題庫瀏覽頁面
- **exercises/practice.html** - 題目練習頁面
- **exercises/wrong_questions.html** - 錯題本頁面
- **exercises/records.html** - 練習記錄頁面
- **admin_panel/dashboard.html** - 教師儀表板

### API設計

系統提供RESTful API接口：

#### 公開API
- `GET /api/questions` - 獲取題目列表（支持分頁和篩選）
- `GET /api/questions/<id>` - 獲取單個題目詳情

#### 需要認證的API
- `POST /api/check-answer` - 檢查答案（不保存記錄）
- `POST /exercises/<id>/submit` - 提交答案並保存記錄

### 配置系統

#### 環境配置
- **開發環境** - 調試模式，SQLite數據庫
- **測試環境** - 測試模式，內存數據庫
- **生產環境** - 優化配置，PostgreSQL數據庫

#### 安全配置
- 密鑰管理
- 會話安全
- CSRF保護
- 密碼哈希

### 部署選項

#### 開發部署
```bash
python run.py
```

#### 生產部署
1. **Gunicorn + Nginx** - 傳統部署方式
2. **Docker** - 容器化部署
3. **雲平台** - 支持各大雲平台部署

### 擴展性

#### 易於擴展的功能
1. **新題型支持** - 在models.py中添加新題型，在templates中添加對應模板
2. **新分類系統** - 修改Category模型，支持更多分類維度
3. **新統計功能** - 在admin_panel中添加新的統計頁面
4. **新API接口** - 在exercises/routes.py中添加新的API路由

#### 插件系統
- 可以通過藍圖添加新功能模塊
- 支持第三方擴展集成
- 模塊化設計，易於維護

### 性能優化

#### 數據庫優化
- 適當的索引
- 查詢優化
- 連接池管理

#### 前端優化
- 靜態資源壓縮
- 懶加載圖片
- AJAX分頁

#### 緩存策略
- 頁面緩存
- 數據庫查詢緩存
- CDN加速

這個結構設計考慮了可擴展性、可維護性和性能，適合從小型項目擴展到大型應用。