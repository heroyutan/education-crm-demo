# Education CRM

前后端分离的教育 CRM 起步项目。

- 后端：FastAPI + SQLAlchemy + JWT + MySQL
- 前端：Vue 3 + Vite
- 功能：登录、学生管理、课程管理、销售线索管理

## 后端启动

1. 创建 MySQL 数据库：

```sql
CREATE DATABASE education_crm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. 安装依赖：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. 配置环境变量：

```powershell
Copy-Item .env.example .env
```

修改 `.env` 里的 MySQL 用户名和密码。

4. 初始化数据库和管理员：

```powershell
python -m app.init_db
```

5. 启动后端：

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API 文档：`http://127.0.0.1:8000/docs`

## 前端启动

```powershell
cd frontend
npm install
npm run dev
```

前端地址通常是：`http://127.0.0.1:5173`

## 默认登录

初始化账号来自 `backend/.env`：

- 用户名：`ADMIN_USERNAME`
- 密码：`ADMIN_PASSWORD`

