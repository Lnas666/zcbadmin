-- 操作日志表
CREATE TABLE IF NOT EXISTS sys_operation_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(100) DEFAULT '' COMMENT '操作模块',
    business_type INT DEFAULT 0 COMMENT '业务类型',
    method VARCHAR(100) DEFAULT '' COMMENT '方法名称',
    request_method VARCHAR(10) DEFAULT '' COMMENT '请求方式',
    operator_id BIGINT COMMENT '操作人员ID',
    operator_name VARCHAR(50) DEFAULT '' COMMENT '操作人员',
    dept_name VARCHAR(100) DEFAULT '' COMMENT '部门名称',
    oper_url VARCHAR(255) DEFAULT '' COMMENT '请求URL',
    oper_ip VARCHAR(128) DEFAULT '' COMMENT '操作IP',
    oper_location VARCHAR(255) DEFAULT '' COMMENT '操作地点',
    oper_param TEXT COMMENT '请求参数',
    json_result TEXT COMMENT '返回结果',
    status INT DEFAULT 0 COMMENT '操作状态 0成功 1失败',
    error_msg TEXT COMMENT '错误消息',
    oper_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    cost_time INT DEFAULT 0 COMMENT '消耗时间(毫秒)',
    INDEX idx_operator (operator_id),
    INDEX idx_oper_time (oper_time),
    INDEX idx_business_type (business_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='操作日志表';

-- 登录日志表
CREATE TABLE IF NOT EXISTS sys_login_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT COMMENT '用户ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '用户名',
    ip_address VARCHAR(128) DEFAULT '' COMMENT '登录IP',
    login_location VARCHAR(255) DEFAULT '' COMMENT '登录地点',
    browser VARCHAR(50) DEFAULT '' COMMENT '浏览器',
    os VARCHAR(50) DEFAULT '' COMMENT '操作系统',
    status INT DEFAULT 0 COMMENT '登录状态 0成功 1失败',
    msg VARCHAR(255) DEFAULT '' COMMENT '提示消息',
    login_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '登录时间',
    INDEX idx_user (user_id),
    INDEX idx_login_time (login_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='登录日志表';

-- 消息通知表
CREATE TABLE IF NOT EXISTS sys_notification (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL COMMENT '消息标题',
    content TEXT COMMENT '消息内容',
    notification_type VARCHAR(50) DEFAULT 'system' COMMENT '消息类型',
    priority INT DEFAULT 0 COMMENT '优先级',
    sender_id BIGINT COMMENT '发送人ID',
    sender_name VARCHAR(50) DEFAULT '' COMMENT '发送人',
    receiver_id BIGINT COMMENT '接收人ID',
    receiver_name VARCHAR(50) DEFAULT '' COMMENT '接收人',
    is_read INT DEFAULT 0 COMMENT '是否已读 0未读 1已读',
    read_time DATETIME COMMENT '阅读时间',
    extra_data JSON COMMENT '扩展数据',
    status INT DEFAULT 1 COMMENT '状态 0删除 1正常',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_receiver (receiver_id),
    INDEX idx_is_read (is_read),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息通知表';

-- 文件记录表
CREATE TABLE IF NOT EXISTS sys_file (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    original_name VARCHAR(255) NOT NULL COMMENT '原始文件名',
    file_name VARCHAR(255) NOT NULL COMMENT '存储文件名',
    file_path VARCHAR(500) NOT NULL COMMENT '文件路径',
    file_size BIGINT DEFAULT 0 COMMENT '文件大小',
    file_md5 VARCHAR(64) DEFAULT '' COMMENT '文件MD5',
    file_type VARCHAR(50) DEFAULT '' COMMENT '文件类型',
    category VARCHAR(50) DEFAULT 'common' COMMENT '文件分类',
    upload_user_id BIGINT COMMENT '上传人ID',
    upload_user_name VARCHAR(50) DEFAULT '' COMMENT '上传人',
    business_type VARCHAR(50) DEFAULT '' COMMENT '业务类型',
    business_id BIGINT COMMENT '业务ID',
    status INT DEFAULT 1 COMMENT '状态 0删除 1正常',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_upload_user (upload_user_id),
    INDEX idx_business (business_type, business_id),
    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件记录表';

-- 定时任务执行记录表
CREATE TABLE IF NOT EXISTS sys_task_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    task_id VARCHAR(50) NOT NULL COMMENT '任务ID',
    task_name VARCHAR(100) DEFAULT '' COMMENT '任务名称',
    trigger_type VARCHAR(50) DEFAULT 'manual' COMMENT '触发类型',
    start_time DATETIME COMMENT '开始时间',
    end_time DATETIME COMMENT '结束时间',
    cost_time INT DEFAULT 0 COMMENT '耗时(毫秒)',
    status INT DEFAULT 0 COMMENT '执行状态 0成功 1失败',
    result TEXT COMMENT '执行结果',
    error_msg TEXT COMMENT '错误信息',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_task_id (task_id),
    INDEX idx_start_time (start_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='定时任务执行记录表';
