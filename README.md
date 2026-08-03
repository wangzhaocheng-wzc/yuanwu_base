# AI实战学院

企业AI培训官网与课程回放平台。第一阶段采用 Next.js、Django REST Framework、MySQL 8、Redis/Celery。

## 本地启动

1. 复制 `.env.example` 为 `.env`，本地不配置 MySQL 时可直接使用 SQLite。
2. 后端：`cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python manage.py migrate && .venv/bin/python manage.py seed_workbuddy_course && .venv/bin/python manage.py runserver`。初始化命令会幂等写入首发的 WorkBuddy 企业实战课程。
3. 前端：`cd frontend && npm install && API_PROXY_TARGET=http://127.0.0.1:8000 npm run dev`。Docker 环境默认通过 `http://api:8000` 访问后端。

## 阶段 C 已实现能力

- 邮箱密码注册、邮箱验证码确认和登录；生产环境不回显验证码。
- 可选手机号验证绑定，以及验证成功后自动认领匹配的待认领课程。
- 多来源 `CourseGrant` 授权账本、永久或限时权限、来源精确撤销和旧 `Enrollment` 数据迁移。
- 公开课程目录与详情、服务端授权驱动的“我的课程”。
- 官网、课程、登录和学习页面共用深浅色与中英文偏好。

本地联调如尚未接入邮件供应商，可临时设置 `IDENTITY_VERIFICATION_ECHO_CODE=true`。该开关默认关闭，禁止在生产环境开启。

## 验证

- 后端：`cd backend && .venv/bin/python manage.py test`
- 数据库模型：`cd backend && .venv/bin/python manage.py makemigrations --check --dry-run`
- 前端：`cd frontend && npm run build`

## 测试服务器隔离预览

`compose.preview.yaml` 仅启动 Web 与 API，使用独立 SQLite 数据卷，不读取现有 `.env`、MySQL 或 Redis。默认监听宿主机 3003 端口；需要切换端口时，可在预览环境文件中设置 `PREVIEW_WEB_PORT`。

先在不提交的预览环境文件中设置随机 `PREVIEW_DJANGO_SECRET_KEY`，然后执行：

`docker-compose --env-file .env.preview -p yuanwu-course-phase-c -f compose.preview.yaml up -d --build`

真实密码、数据库连接串和供应商密钥只能保存在 `.env` 或服务器环境变量中，禁止提交。
