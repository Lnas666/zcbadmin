SET NAMES utf8mb4;

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(10, 0, '人事管理', 'hr', 1, '/hr', '', 'User', 8, 1);

UPDATE sys_menu SET sort = 9 WHERE id = 9;

UPDATE sys_menu SET parent_id = 10 WHERE id = 91;
UPDATE sys_menu SET parent_id = 10 WHERE id = 93;
UPDATE sys_menu SET parent_id = 10 WHERE id = 94;

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(101, 10, '花名册', 'roster', 2, '/hr/roster', 'views/hr/roster/index.vue', 'UserFilled', 2, 1);

INSERT INTO sys_role_menu (role_id, menu_id) VALUES (1, 10);
INSERT INTO sys_role_menu (role_id, menu_id) VALUES (1, 101);

CREATE TABLE IF NOT EXISTS hr_employee (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT,
    employee_no VARCHAR(50) NOT NULL COMMENT '工号',
    real_name VARCHAR(50) NOT NULL COMMENT '姓名',
    gender TINYINT DEFAULT 1 COMMENT '性别 1男 2女',
    birth_date DATE COMMENT '出生日期',
    id_card VARCHAR(18) COMMENT '身份证号',
    phone VARCHAR(20) COMMENT '手机号',
    email VARCHAR(100) COMMENT '邮箱',
    dept_id BIGINT COMMENT '部门ID',
    dept_name VARCHAR(100) COMMENT '部门名称',
    position VARCHAR(50) COMMENT '职位',
    role_id BIGINT COMMENT '角色ID',
    role_name VARCHAR(50) COMMENT '角色名称',
    entry_date DATE COMMENT '入职日期',
    probation_end_date DATE COMMENT '试用期结束日期',
    contract_start_date DATE COMMENT '合同开始日期',
    contract_end_date DATE COMMENT '合同结束日期',
    contract_type TINYINT DEFAULT 1 COMMENT '合同类型 1固定期限 2无固定期限',
    contract_count INT DEFAULT 1 COMMENT '合同签订次数',
    status TINYINT DEFAULT 1 COMMENT '状态 1在职 2离职 3试用',
    leave_date DATE COMMENT '离职日期',
    leave_reason VARCHAR(500) COMMENT '离职原因',
    education VARCHAR(20) COMMENT '学历',
    school VARCHAR(100) COMMENT '毕业院校',
    major VARCHAR(50) COMMENT '专业',
    address VARCHAR(200) COMMENT '家庭住址',
    emergency_contact VARCHAR(50) COMMENT '紧急联系人',
    emergency_phone VARCHAR(20) COMMENT '紧急联系人电话',
    bank_name VARCHAR(50) COMMENT '开户银行',
    bank_account VARCHAR(30) COMMENT '银行账号',
    photo VARCHAR(200) COMMENT '照片',
    remark TEXT COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by BIGINT,
    updated_by BIGINT,
    UNIQUE KEY uk_employee_no (employee_no),
    INDEX idx_user_id (user_id),
    INDEX idx_dept_id (dept_id),
    INDEX idx_status (status),
    INDEX idx_contract_end (contract_end_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='员工档案表';

CREATE TABLE IF NOT EXISTS hr_contract_remind (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    employee_id BIGINT NOT NULL,
    contract_end_date DATE NOT NULL,
    remind_days INT DEFAULT 30 COMMENT '提前提醒天数',
    remind_date DATE COMMENT '提醒日期',
    is_reminded TINYINT DEFAULT 0 COMMENT '是否已提醒',
    status TINYINT DEFAULT 1 COMMENT '状态 1待处理 2已处理 3已忽略',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_employee_id (employee_id),
    INDEX idx_remind_date (remind_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='合同到期提醒表';

CREATE TABLE IF NOT EXISTS sys_message (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL COMMENT '消息标题',
    content TEXT COMMENT '消息内容',
    message_type VARCHAR(20) DEFAULT 'system' COMMENT '消息类型 system/case/visit/announcement/remind/payment/contract',
    priority TINYINT DEFAULT 1 COMMENT '优先级 1普通 2重要 3紧急',
    sender_id BIGINT COMMENT '发送人ID',
    sender_name VARCHAR(50) COMMENT '发送人姓名',
    receiver_id BIGINT COMMENT '接收人ID，为空则全员',
    is_all TINYINT DEFAULT 0 COMMENT '是否全员发送',
    extra_data JSON COMMENT '额外数据',
    is_push TINYINT DEFAULT 1 COMMENT '是否推送',
    push_time DATETIME COMMENT '推送时间',
    expire_time DATETIME COMMENT '过期时间',
    status TINYINT DEFAULT 1 COMMENT '状态 1有效 0失效',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_message_type (message_type),
    INDEX idx_receiver_id (receiver_id),
    INDEX idx_is_push (is_push),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息表';

CREATE TABLE IF NOT EXISTS sys_message_read (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    message_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    is_read TINYINT DEFAULT 0 COMMENT '是否已读',
    read_time DATETIME COMMENT '阅读时间',
    is_deleted TINYINT DEFAULT 0 COMMENT '是否删除',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_message_user (message_id, user_id),
    INDEX idx_user_id (user_id),
    INDEX idx_is_read (is_read)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息阅读记录表';
