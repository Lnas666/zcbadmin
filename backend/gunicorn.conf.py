# =============================================
# Gunicorn 配置文件
# =============================================

import multiprocessing
import os

# 绑定地址
bind = "0.0.0.0:5000"

# 工作进程数 (推荐: CPU核心数 * 2 + 1)
workers = multiprocessing.cpu_count() * 2 + 1

# 工作模式 (gevent 提高并发性能)
worker_class = "gevent"

# 每个工作进程的并发数
worker_connections = 1000

# 最大并发请求数
max_requests = 1000
max_requests_jitter = 50

# 超时设置
timeout = 120
keepalive = 120
graceful_timeout = 30

# 预加载应用 (减少内存占用)
preload_app = True

# 日志配置
accesslog = os.path.join(os.path.dirname(__file__), "logs", "gunicorn_access.log")
errorlog = os.path.join(os.path.dirname(__file__), "logs", "gunicorn_error.log")
loglevel = "info"

# 进程名
proc_name = "case-management"

# 安全设置
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190
