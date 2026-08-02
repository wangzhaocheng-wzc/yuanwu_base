# AI实战学院

企业AI培训官网与课程回放平台。第一阶段采用 Next.js、Django REST Framework、MySQL 8、Redis/Celery。

## 本地启动

1. 复制 `.env.example` 为 `.env`，本地不配置 MySQL 时可直接使用 SQLite。
2. 后端：`cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python manage.py migrate && .venv/bin/python manage.py runserver`。
3. 前端：`cd frontend && npm install && npm run dev`。

真实密码、数据库连接串和供应商密钥只能保存在 `.env` 或服务器环境变量中，禁止提交。
