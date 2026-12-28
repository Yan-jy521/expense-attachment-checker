# 报销附件自查系统

一个面向门店日常报销的附件自查工具：财务端可配置检查规则、查看待处理单据；提交端可上传报销材料并获得附件完整性自查结果。

## 技术栈

- 后端：Python、FastAPI、SQLAlchemy、Alembic、MySQL 8
- 前端：Vue 3、Vite、TypeScript、Vitest

## 目录结构

```
backend/        FastAPI 服务、数据库迁移与测试
frontend/       Vue 3 前端与单元测试
scripts/        数据库初始化与备份脚本
docker-compose.yml
```

## 本地运行（Windows）

1. 安装 Docker Desktop、Python 3.12+ 与 Node.js 20+。
2. 复制环境变量模板并按需修改：

   ```powershell
   Copy-Item .env.example .env
   ```

3. 创建后端虚拟环境并安装依赖：

   ```powershell
   python -m venv backend\.venv
   backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
   ```

4. 安装前端依赖并构建：

   ```powershell
   npm --prefix frontend ci
   npm --prefix frontend run build
   ```

5. 启动服务（执行数据库迁移、构建并启动 API）：

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\deploy.ps1
   ```

   随后访问 <http://127.0.0.1:8000/>。

> 默认配置中的账号、密码和 `SECRET_KEY` 仅用于本地开发。部署到其他环境前请在 `.env` 中替换为强密码与随机密钥。

## 测试

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
npm --prefix frontend run test:unit -- --run
```