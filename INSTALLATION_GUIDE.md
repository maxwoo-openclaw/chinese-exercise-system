# 安裝指南

## 系統要求

- Python 3.8 或更高版本
- pip（Python包管理器）
- 虛擬環境工具（推薦）

## 快速安裝

### 1. 克隆或下載項目
```bash
# 克隆項目（如果有Git）
git clone <項目地址>
cd chinese_exercise_system

# 或者直接下載並解壓
```

### 2. 創建虛擬環境
```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. 安裝依賴
```bash
pip install -r requirements.txt
```

### 4. 配置環境變量
```bash
# 複製環境變量示例文件
cp .env.example .env

# 編輯 .env 文件，設置你的配置
# 至少需要修改 SECRET_KEY
```

### 5. 初始化數據庫
```bash
# 初始化數據庫結構
flask init-db

# 創建示例題目
flask create-sample-questions

# 創建管理員帳戶
flask create-admin
# 或者使用默認帳戶：admin@example.com / admin123
```

### 6. 運行開發服務器
```bash
python run.py
```

### 7. 訪問網站
- 網站首頁：http://localhost:5000
- 後台管理：http://localhost:5000/admin
  - 默認管理員帳號：admin@example.com
  - 默認密碼：admin123

## 詳細配置

### 數據庫配置

#### SQLite（默認，適合開發）
```env
DATABASE_URL=sqlite:///app.db
```

#### PostgreSQL（適合生產）
```env
DATABASE_URL=postgresql://username:password@localhost/database_name
```

安裝PostgreSQL依賴：
```bash
pip install psycopg2-binary
```

### 郵件配置（可選）

如果需要郵件功能（密碼重置等），配置SMTP：

```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=your-email@gmail.com
```

### 安全配置

#### 開發環境
```env
SECRET_KEY=dev-secret-key
SESSION_COOKIE_SECURE=false
```

#### 生產環境
```env
SECRET_KEY=your-very-secure-random-key
SESSION_COOKIE_SECURE=true
```

生成安全密鑰：
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## 部署

### 使用Gunicorn（生產環境）

```bash
# 安裝Gunicorn
pip install gunicorn

# 運行
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

### 使用Docker

創建 Dockerfile：
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=run.py
ENV FLASK_CONFIG=production

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:create_app()"]
```

構建和運行：
```bash
docker build -t chinese-exercise-system .
docker run -p 5000:5000 chinese-exercise-system
```

### 使用Nginx反向代理

Nginx配置示例：
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /path/to/chinese_exercise_system/app/static;
        expires 30d;
    }
}
```

## 故障排除

### 常見問題

#### 1. 端口已被占用
```bash
# 更改端口
python run.py --port 5001
```

#### 2. 數據庫連接錯誤
- 檢查DATABASE_URL配置
- 確保數據庫服務正在運行
- 檢查用戶名和密碼

#### 3. 導入錯誤
```bash
# 確保在虛擬環境中
which python  # 應該顯示venv路徑

# 重新安裝依賴
pip install --upgrade -r requirements.txt
```

#### 4. 權限問題
```bash
# 確保有寫入權限
chmod -R 755 chinese_exercise_system
```

### 日誌查看

```bash
# 查看應用日誌
tail -f logs/chinese_exercise_system.log

# 查看錯誤日誌
journalctl -u your-service-name
```

## 更新

### 更新代碼
```bash
git pull origin main
pip install -r requirements.txt
flask db upgrade
```

### 數據庫遷移
```bash
# 創建遷移
flask db migrate -m "描述更改"

# 應用遷移
flask db upgrade
```

## 備份

### 數據庫備份
```bash
# SQLite
cp app.db app.db.backup

# PostgreSQL
pg_dump database_name > backup.sql
```

### 完整備份
```bash
tar -czf backup-$(date +%Y%m%d).tar.gz chinese_exercise_system/
```

## 支持

如有問題，請：
1. 檢查日誌文件
2. 查看文檔
3. 提交Issue

祝使用愉快！