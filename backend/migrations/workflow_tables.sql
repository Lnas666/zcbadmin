-- 待办事项表
CREATE TABLE IF NOT EXISTS todo_item (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL COMMENT '用户ID',
    todo_type VARCHAR(50) NOT NULL COMMENT '待办类型',
    todo_title VARCHAR(200) NOT NULL COMMENT '待办标题',
    todo_content TEXT COMMENT '待办内容',
    related_id BIGINT COMMENT '关联ID',
    related_type VARCHAR(50) COMMENT '关联类型',
    related_no VARCHAR(50) COMMENT '关联编号',
    priority SMALLINT DEFAULT 1 COMMENT '优先级：1-低，2-中，3-高',
    status SMALLINT DEFAULT 0 COMMENT '状态：0-待办，1-已完成',
    plan_time DATETIME COMMENT '计划时间',
    finish_time DATETIME COMMENT '完成时间',
    remind_time DATETIME COMMENT '提醒时间',
    created_by BIGINT COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_plan_time (plan_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='待办事项表';

-- 工单表
CREATE TABLE IF NOT EXISTS work_order (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    order_no VARCHAR(50) NOT NULL UNIQUE COMMENT '工单编号',
    order_type VARCHAR(50) NOT NULL COMMENT '工单类型',
    order_title VARCHAR(200) NOT NULL COMMENT '工单标题',
    order_content TEXT COMMENT '工单内容',
    case_id BIGINT COMMENT '案件ID',
    case_no VARCHAR(50) COMMENT '案件编号',
    project_id BIGINT COMMENT '项目ID',
    applicant_id BIGINT NOT NULL COMMENT '申请人ID',
    applicant_name VARCHAR(50) COMMENT '申请人姓名',
    dept_id BIGINT COMMENT '部门ID',
    dept_name VARCHAR(100) COMMENT '部门名称',
    handler_id BIGINT COMMENT '处理人ID',
    handler_name VARCHAR(50) COMMENT '处理人姓名',
    priority SMALLINT DEFAULT 1 COMMENT '优先级：1-低，2-中，3-高',
    status SMALLINT DEFAULT 0 COMMENT '状态：0-待处理，1-已完成，2-已驳回',
    attachments JSON COMMENT '附件',
    apply_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
    assign_time DATETIME COMMENT '分配时间',
    finish_time DATETIME COMMENT '完成时间',
    result TEXT COMMENT '处理结果',
    remark VARCHAR(500) COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_order_no (order_no),
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_handler_id (handler_id),
    INDEX idx_status (status),
    INDEX idx_case_id (case_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工单表';

-- 工单流程表
CREATE TABLE IF NOT EXISTS work_order_flow (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    order_id BIGINT NOT NULL COMMENT '工单ID',
    node_name VARCHAR(100) NOT NULL COMMENT '节点名称',
    node_type SMALLINT DEFAULT 1 COMMENT '节点类型：1-提交，2-处理，3-审批',
    handler_id BIGINT COMMENT '处理人ID',
    handler_name VARCHAR(50) COMMENT '处理人姓名',
    handle_status SMALLINT DEFAULT 0 COMMENT '处理状态：0-待处理，1-已通过，2-已驳回',
    handle_time DATETIME COMMENT '处理时间',
    handle_remark VARCHAR(500) COMMENT '处理备注',
    sort INT DEFAULT 0 COMMENT '排序',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_order_id (order_id),
    INDEX idx_handler_id (handler_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工单流程表';

-- 通知表
CREATE TABLE IF NOT EXISTS notification (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL COMMENT '用户ID',
    notify_type VARCHAR(50) NOT NULL COMMENT '通知类型',
    notify_title VARCHAR(200) NOT NULL COMMENT '通知标题',
    notify_content TEXT COMMENT '通知内容',
    related_id BIGINT COMMENT '关联ID',
    related_type VARCHAR(50) COMMENT '关联类型',
    is_read SMALLINT DEFAULT 0 COMMENT '是否已读：0-未读，1-已读',
    read_time DATETIME COMMENT '阅读时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_is_read (is_read),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='通知表';

-- 插入测试数据
-- 插入测试待办
INSERT INTO todo_item (user_id, todo_type, todo_title, todo_content, priority, status, plan_time) VALUES
(1, 'follow', '跟进案件A001', '需要电话跟进债务人，确认还款计划', 3, 0, NOW() + INTERVAL 1 DAY),
(1, 'payment', '确认还款', '案件B002承诺今日还款，需要确认到账', 2, 0, NOW() + INTERVAL 2 HOUR);

-- 插入测试工单
INSERT INTO work_order (order_no, order_type, order_title, order_content, applicant_id, applicant_name, handler_id, handler_name, priority, status) VALUES
('WO20260420001', 'case_assign', '案件分配申请', '申请将案件A001分配给催收员张三', 1, '管理员', 2, '催收员A', 2, 0),
('WO20260420002', 'visit', '外访派单申请', '需要对债务人李四进行外访', 2, '催收员A', 1, '管理员', 3, 0);

-- 插入测试通知
INSERT INTO notification (user_id, notify_type, notify_title, notify_content) VALUES
(1, 'system', '系统通知', '欢迎使用案件管理系统'),
(1, 'work_order', '工单通知', '您有一个新的工单需要处理');
