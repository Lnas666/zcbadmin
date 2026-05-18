# 案件管理系统 - 宝塔面板部署文档

## 一、系统概述

### 1.1 技术栈
| 组件 | 技术选型 | 版本要求 |
|------|---------|---------|
| 后端框架 | Flask | 3.0+ |
| 运行环境 | Python | 3.9+ |
| 前端框架 | Vue 3 + Vite | 5.0+ |
| UI组件库 | Element Plus | 2.4+ |
| 数据库 | MySQL | 8.0+ |
| 缓存 | Redis | 6.0+ |
| Web服务器 | Nginx | 1.20+ |
| 进程管理 | Gunicorn + Supervisor | - |

### 1.2 项目结构
```
project/
├── backend/              # 后端代码
│   ├── app/             # 应用核心
│   ├── config.py        # 配置文件
│   ├── main.py          # 入口文件
│   └── requirements.txt # Python依赖
├── frontend/            # 前端代码
│   ├── dist/           # 构建产物
│   ├── src/            # 源代码
│   └── package.json    # Node依赖
├── database/           # 数据库脚本
└── miniprogram/        # 微信小程序
```

---

## 二、宝塔面板环境准备

### 2.1 安装宝塔面板
```bash
# CentOS 安装命令
yum install -y wget && wget -O install.sh http://download.bt.cn/install/install_6.0.sh && sh install.sh

# Ubuntu/Debian 安装命令
wget -O install.sh http://download.bt.cn/install/install-ubuntu_6.0.sh && sudo bash install.sh
```

### 2.2 安装必要软件
在宝塔面板【软件商店】中安装以下软件：

| 软件 | 版本 | 用途 |
|------|------|------|
| Nginx | 1.22+ | Web服务器、反向代理 |
| MySQL | 8.0 | 数据库 |
| Redis | 6.0+ | 缓存服务 |
| PM2管理器 | 最新 | Node.js进程管理 |
| Python项目管理器 | 最新 | Python项目管理 |

### 2.3 安装Python版本
1. 进入【软件商店】→【Python项目管理器】→【设置】
2. 点击【版本管理】→ 安装 **Python 3.9** 或更高版本

---

## 三、数据库配置

### 3.1 创建数据库
1. 进入宝塔面板【数据库】菜单
2. 点击【添加数据库】
3. 配置如下：
   - **数据库名**：`case_management`
   - **用户名**：`case_user`（建议独立用户）
   - **密码**：生成强密码并记录
   - **访问权限**：本地服务器

### 3.2 导入数据库结构
1. 点击数据库后的【管理】进入phpMyAdmin
2. 选择 `case_management` 数据库
3. 点击【导入】，按顺序导入以下SQL文件：
   ```
   database/init.sql           # 核心表结构
   database/init_data.sql      # 初始数据
   database/dict_init.sql      # 字典数据
   database/visit_tables.sql   # 外访相关表
   ```

### 3.3 数据库优化配置
编辑MySQL配置文件（/etc/my.cnf），添加以下配置：
```ini
[mysqld]
# 字符集
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci

# InnoDB优化
innodb_buffer_pool_size = 1G
innodb_log_file_size = 256M
innodb_flush_log_at_trx_commit = 2
innodb_flush_method = O_DIRECT

# 连接优化
max_connections = 500
wait_timeout = 600
interactive_timeout = 600

# 慢查询日志
slow_query_log = 1
slow_query_log_file = /var/log/mysql/slow.log
long_query_time = 2
```

重启MySQL服务使配置生效。

---

## 四、Redis配置

### 4.1 Redis基础配置
1. 进入宝塔面板【软件商店】→【Redis】→【设置】
2. 点击【配置修改】，修改以下参数：
   ```conf
   # 绑定地址（仅本地访问）
   bind 127.0.0.1
   
   # 端口
   port 6379
   
   # 密码（重要！设置强密码）
   requirepass YourStrongRedisPassword123!
   
   # 最大内存
   maxmemory 512mb
   maxmemory-policy allkeys-lru
   
   # 持久化
   appendonly yes
   appendfsync everysec
   ```

### 4.2 重启Redis
点击【重载配置】→【重启】

---

## 五、后端部署

### 5.1 上传代码
1. 使用宝塔【文件】功能，创建项目目录：
   ```
   /www/wwwroot/case-management/
   ```
2. 上传 `backend` 目录到此路径

### 5.2 创建Python项目
1. 进入【软件商店】→【Python项目管理器】→【设置】
2. 点击【添加项目】
3. 配置如下：
   - **项目名称**：`case-backend`
   - **项目路径**：`/www/wwwroot/case-management/backend`
   - **Python版本**：3.9
   - **框架**：Flask
   - **启动方式**：Gunicorn
   - **启动文件**：`main.py`
   - **端口**：5000

### 5.3 安装依赖
点击项目后的【模块】，安装以下依赖：
```
Flask==3.0.0
Flask-CORS==4.0.0
Flask-SQLAlchemy==3.1.1
PyMySQL==1.1.0
cryptography==41.0.7
bcrypt==4.1.2
PyJWT==2.8.0
python-dotenv==1.0.0
openpyxl==3.1.2
redis==5.0.1
Werkzeug==3.0.1
email-validator==2.1.0
gunicorn==21.2.0
gevent==23.9.0
```

或通过终端安装：
```bash
cd /www/wwwroot/case-management/backend
pip install -r requirements.txt
pip install gunicorn gevent
```

### 5.4 配置环境变量
在项目目录创建 `.env` 文件：
```bash
cd /www/wwwroot/case-management/backend
cat > .env << 'EOF'
# 运行环境
FLASK_ENV=production

# 数据库配置
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=case_user
MYSQL_PASSWORD=YourDbPassword123!
MYSQL_DATABASE=case_management

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=YourStrongRedisPassword123!
REDIS_DB=0

# JWT密钥（生成新的强密钥）
SECRET_KEY=$(openssl rand -hex 32)
JWT_SECRET_KEY=$(openssl rand -hex 32)

# 微信小程序（可选）
WECHAT_MINI_APPID=
WECHAT_MINI_SECRET=
EOF
```

### 5.5 Gunicorn配置
创建 `gunicorn.conf.py`：
```python
# gunicorn.conf.py
import multiprocessing

bind = "0.0.0.0:5000"
workers = multiprocessing.cpu_count() * 2 + 1  # 推荐配置
worker_class = "gevent"  # 使用gevent提高并发
keepalive = 120
timeout = 120
preload_app = True

# 日志配置
accesslog = "/www/wwwroot/case-management/backend/logs/gunicorn_access.log"
errorlog = "/www/wwwroot/case-management/backend/logs/gunicorn_error.log"
loglevel = "info"
```

### 5.6 启动后端服务
在Python项目管理器中：
1. 点击项目【启动】
2. 设置【开机启动】

---

## 六、前端部署

### 6.1 本地构建（推荐）
在本地开发环境执行：
```bash
cd frontend

# 安装依赖
npm install

# 构建生产版本
npm run build
```

将生成的 `dist` 目录上传到服务器。

### 6.2 服务器构建（可选）
如需在服务器构建：
```bash
# 安装Node.js（宝塔已安装PM2管理器时自带）
cd /www/wwwroot/case-management/frontend

# 安装依赖
npm install

# 构建
npm run build
```

### 6.3 前端文件放置
将构建产物放置到：
```
/www/wwwroot/case-management/frontend/dist/
```

---

## 七、Nginx配置

### 7.1 创建网站
1. 进入宝塔面板【网站】菜单
2. 点击【添加站点】
3. 配置如下：
   - **域名**：`your-domain.com`（或IP）
   - **根目录**：`/www/wwwroot/case-management/frontend/dist`
   - **PHP版本**：纯静态
   - **创建数据库**：否（已创建）

### 7.2 配置反向代理
点击网站【设置】→【配置文件】，替换为以下配置：

```nginx
server {
    listen 80;
    server_name your-domain.com;  # 替换为实际域名
    
    # 访问日志
    access_log /www/wwwlogs/case-management.access.log;
    error_log /www/wwwlogs/case-management.error.log;
    
    # 前端静态文件
    root /www/wwwroot/case-management/frontend/dist;
    index index.html;
    
    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1k;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/javascript application/javascript application/json application/xml;
    
    # 静态资源缓存
    location /assets {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    # API反向代理
    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # 上传文件代理
    location /uploads {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
    
    # Vue Router History模式支持
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
}
```

### 7.3 配置SSL（推荐）
1. 点击网站【设置】→【SSL】
2. 选择【Let's Encrypt】免费证书
3. 点击【申请证书】
4. 开启【强制HTTPS】

---

## 八、微信小程序部署（可选）

### 8.1 小程序配置
1. 使用微信开发者工具打开 `miniprogram` 目录
2. 修改 `app.js` 中的API地址：
   ```javascript
   const API_BASE_URL = 'https://your-domain.com/api'
   ```
3. 上传代码并提交审核

### 8.2 后端配置
在 `.env` 文件中配置微信小程序信息：
```bash
WECHAT_MINI_APPID=your_appid
WECHAT_MINI_SECRET=your_secret
```

---

## 九、系统优化

### 9.1 服务器优化
编辑 `/etc/sysctl.conf`：
```ini
# 网络优化
net.core.somaxconn = 65535
net.ipv4.tcp_max_syn_backlog = 65535
net.ipv4.tcp_fin_timeout = 30
net.ipv4.tcp_keepalive_time = 1200
net.ipv4.tcp_syncookies = 1

# 文件描述符
fs.file-max = 65535
```

执行 `sysctl -p` 使配置生效。

### 9.2 文件描述符限制
编辑 `/etc/security/limits.conf`：
```
* soft nofile 65535
* hard nofile 65535
* soft nproc 65535
* hard nproc 65535
```

### 9.3 Nginx优化
编辑 `/www/server/nginx/conf/nginx.conf`：
```nginx
# worker进程数
worker_processes auto;
worker_rlimit_nofile 65535;

events {
    use epoll;
    worker_connections 65535;
    multi_accept on;
}

http {
    # 连接优化
    keepalive_timeout 65;
    keepalive_requests 1000;
    
    # 缓冲区
    client_body_buffer_size 128k;
    client_max_body_size 20m;
}
```

---

## 十、备份策略

### 10.1 数据库备份
在宝塔面板【计划任务】中添加：

**任务类型**：备份网站
- **执行周期**：每天 02:00
- **备份内容**：数据库 `case_management`
- **保留份数**：7份
- **备份到**：本地 + 远程（建议配置FTP/S3）

### 10.2 代码备份
添加计划任务：

**任务类型**：Shell脚本
- **执行周期**：每周日 03:00
- **脚本内容**：
```bash
#!/bin/bash
BACKUP_DIR="/www/backup/case-management"
DATE=$(date +%Y%m%d)
mkdir -p $BACKUP_DIR

# 备份代码
tar -czf $BACKUP_DIR/code_$DATE.tar.gz /www/wwwroot/case-management

# 保留最近4周
find $BACKUP_DIR -name "code_*.tar.gz" -mtime +28 -delete
```

### 10.3 Redis备份
Redis已配置AOF持久化，数据文件位于：
```
/www/server/redis/appendonly.aof
```

---

## 十一、监控与日志

### 11.1 日志位置
| 日志类型 | 路径 |
|---------|------|
| Nginx访问日志 | `/www/wwwlogs/case-management.access.log` |
| Nginx错误日志 | `/www/wwwlogs/case-management.error.log` |
| 后端应用日志 | `/www/wwwroot/case-management/backend/logs/` |
| Gunicorn日志 | `/www/wwwroot/case-management/backend/logs/gunicorn_*.log` |

### 11.2 日志轮转
在宝塔面板【计划任务】中添加日志切割任务：
- **任务类型**：日志切割
- **执行周期**：每天 00:00
- **日志路径**：选择相关日志文件

### 11.3 性能监控
推荐安装宝塔插件：
- **Linux工具箱**：系统资源监控
- **MySQL监控**：数据库性能监控
- **Redis监控**：缓存状态监控

---

## 十二、安全加固

### 12.1 防火墙配置
在宝塔面板【安全】中：
1. 放行端口：80, 443, 22
2. 其他端口仅限本地访问

### 12.2 数据库安全
```sql
-- 删除空用户
DELETE FROM mysql.user WHERE user = '';

-- 禁止root远程登录
DELETE FROM mysql.user WHERE user = 'root' AND host != 'localhost';

-- 刷新权限
FLUSH PRIVILEGES;
```

### 12.3 定期更新
- 定期更新系统补丁
- 定期更新Python依赖
- 定期更新Node依赖

---

## 十三、常见问题

### 13.1 后端无法启动
**检查步骤**：
1. 查看日志：`tail -f /www/wwwroot/case-management/backend/logs/gunicorn_error.log`
2. 检查端口占用：`netstat -tlnp | grep 5000`
3. 检查Python环境：`python -V`
4. 检查依赖：`pip list`

### 13.2 数据库连接失败
**检查步骤**：
1. 确认MySQL服务运行中
2. 检查用户名密码是否正确
3. 检查数据库是否存在
4. 检查用户权限

### 13.3 Redis连接失败
**检查步骤**：
1. 确认Redis服务运行中
2. 检查密码配置是否一致
3. 检查端口是否正确

### 13.4 前端页面空白
**检查步骤**：
1. 检查Nginx配置是否正确
2. 检查dist目录是否存在
3. 检查浏览器控制台错误
4. 检查API请求是否正常

---

## 十四、部署检查清单

### 部署前检查
- [ ] 服务器已安装宝塔面板
- [ ] Nginx、MySQL、Redis已安装
- [ ] Python 3.9+已安装
- [ ] 域名已解析到服务器IP

### 部署中检查
- [ ] 数据库已创建并导入数据
- [ ] Redis已配置密码
- [ ] 后端依赖已安装
- [ ] 环境变量已配置
- [ ] 前端已构建
- [ ] Nginx配置已更新

### 部署后检查
- [ ] 后端服务正常运行
- [ ] 前端页面可访问
- [ ] API接口可调用
- [ ] 登录功能正常
- [ ] SSL证书已配置
- [ ] 备份任务已设置

---

## 十五、联系与支持

如遇部署问题，请检查：
1. 各服务日志文件
2. 宝塔面板日志
3. 系统资源使用情况

**技术支持**：
- 后端日志：`/www/wwwroot/case-management/backend/logs/`
- Nginx日志：`/www/wwwlogs/`
- 宝塔日志：`/www/server/panel/logs/`
