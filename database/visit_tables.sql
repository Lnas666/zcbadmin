-- 外访人员专用数据库表

-- 外访打卡记录表
CREATE TABLE IF NOT EXISTS visit_clock (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    handler_id BIGINT NOT NULL COMMENT '外访员ID',
    clock_in_time DATETIME COMMENT '上班打卡时间',
    clock_in_lat DECIMAL(10, 7) COMMENT '上班打卡纬度',
    clock_in_lng DECIMAL(10, 7) COMMENT '上班打卡经度',
    clock_in_address VARCHAR(500) COMMENT '上班打卡地址',
    clock_out_time DATETIME COMMENT '下班打卡时间',
    clock_out_lat DECIMAL(10, 7) COMMENT '下班打卡纬度',
    clock_out_lng DECIMAL(10, 7) COMMENT '下班打卡经度',
    clock_out_address VARCHAR(500) COMMENT '下班打卡地址',
    work_hours DECIMAL(5, 2) COMMENT '工作时长(小时)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_handler_date (handler_id, clock_in_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='外访打卡记录表';

-- 外访路线表
CREATE TABLE IF NOT EXISTS visit_route (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    route_name VARCHAR(100) NOT NULL COMMENT '路线名称',
    handler_id BIGINT NOT NULL COMMENT '外访员ID',
    area VARCHAR(100) COMMENT '区域',
    estimated_time DECIMAL(5, 1) DEFAULT 4 COMMENT '预计时长(小时)',
    distance DECIMAL(10, 2) DEFAULT 20 COMMENT '预计距离(公里)',
    tags JSON COMMENT '标签',
    status TINYINT DEFAULT 0 COMMENT '状态: 0-待执行 1-进行中 2-已完成',
    visit_date DATE COMMENT '外访日期',
    start_time DATETIME COMMENT '开始时间',
    end_time DATETIME COMMENT '结束时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_handler_status (handler_id, status),
    INDEX idx_visit_date (visit_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='外访路线表';

-- 外访客户表
CREATE TABLE IF NOT EXISTS visit_customer (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    route_id BIGINT COMMENT '所属路线ID',
    handler_id BIGINT NOT NULL COMMENT '外访员ID',
    case_id BIGINT COMMENT '关联案件ID',
    customer_name VARCHAR(100) NOT NULL COMMENT '客户姓名',
    phone VARCHAR(50) COMMENT '联系电话',
    address VARCHAR(500) COMMENT '地址',
    latitude DECIMAL(10, 7) COMMENT '纬度',
    longitude DECIMAL(10, 7) COMMENT '经度',
    amount DECIMAL(15, 2) COMMENT '欠款金额',
    priority TINYINT DEFAULT 2 COMMENT '优先级: 1-高 2-中 3-低',
    status TINYINT DEFAULT 0 COMMENT '状态: 0-待处理 1-进行中 2-已完成 3-已退单',
    delay_days INT DEFAULT 0 COMMENT '延迟天数',
    visit_date DATE COMMENT '计划外访日期',
    actual_visit_time DATETIME COMMENT '实际外访时间',
    visit_result TEXT COMMENT '外访结果',
    sort_order INT DEFAULT 0 COMMENT '排序',
    remark TEXT COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_handler_status (handler_id, status),
    INDEX idx_route (route_id),
    INDEX idx_visit_date (visit_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='外访客户表';

-- 排程延迟记录表
CREATE TABLE IF NOT EXISTS visit_delay (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    customer_id BIGINT NOT NULL COMMENT '客户ID',
    handler_id BIGINT NOT NULL COMMENT '外访员ID',
    delay_days VARCHAR(20) COMMENT '延迟天数',
    reason TEXT COMMENT '延迟原因',
    status TINYINT DEFAULT 0 COMMENT '状态: 0-待审批 1-已通过 2-已拒绝',
    approver_id BIGINT COMMENT '审批人ID',
    approve_time DATETIME COMMENT '审批时间',
    approve_remark VARCHAR(500) COMMENT '审批备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_customer (customer_id),
    INDEX idx_handler_status (handler_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='排程延迟记录表';

-- 退单记录表
CREATE TABLE IF NOT EXISTS visit_return (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    customer_id BIGINT NOT NULL COMMENT '客户ID',
    handler_id BIGINT NOT NULL COMMENT '外访员ID',
    reason VARCHAR(100) COMMENT '退单原因',
    detail TEXT COMMENT '详细说明',
    status TINYINT DEFAULT 0 COMMENT '状态: 0-待处理 1-已处理',
    handler_remark VARCHAR(500) COMMENT '处理备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_customer (customer_id),
    INDEX idx_handler_status (handler_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='退单记录表';

-- 外访记录表
CREATE TABLE IF NOT EXISTS visit_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    customer_id BIGINT NOT NULL COMMENT '客户ID',
    handler_id BIGINT NOT NULL COMMENT '外访员ID',
    visit_time DATETIME NOT NULL COMMENT '外访时间',
    latitude DECIMAL(10, 7) COMMENT '外访纬度',
    longitude DECIMAL(10, 7) COMMENT '外访经度',
    address VARCHAR(500) COMMENT '外访地址',
    visit_type VARCHAR(20) DEFAULT 'visit' COMMENT '外访类型',
    contact_result VARCHAR(50) COMMENT '接触结果',
    visit_result TEXT COMMENT '外访结果',
    next_action VARCHAR(200) COMMENT '下一步行动',
    photos JSON COMMENT '照片',
    audio VARCHAR(500) COMMENT '录音',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_customer (customer_id),
    INDEX idx_handler_time (handler_id, visit_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='外访记录表';

-- 插入测试数据
INSERT INTO visit_route (route_name, handler_id, area, estimated_time, distance, tags, status) VALUES
('朝阳区外访路线', 1, '朝阳区', 4, 25, '["重点区域", "高优先级"]', 0),
('海淀区外访路线', 1, '海淀区', 3, 18, '["普通区域"]', 0),
('丰台区外访路线', 1, '丰台区', 5, 30, '["远距离"]', 0);

INSERT INTO visit_customer (route_id, handler_id, customer_name, phone, address, latitude, longitude, amount, priority, status, visit_date) VALUES
(1, 1, '张三', '13800138001', '北京市朝阳区建国路88号', 39.9087, 116.4716, 15000.00, 1, 0, CURDATE()),
(1, 1, '李四', '13800138002', '北京市朝阳区望京街道', 39.9942, 116.4735, 8500.00, 2, 0, CURDATE()),
(1, 1, '王五', '13800138003', '北京市朝阳区三里屯', 39.9323, 116.4537, 22000.00, 1, 0, CURDATE()),
(2, 1, '赵六', '13800138004', '北京市海淀区中关村', 39.9841, 116.3074, 12000.00, 2, 0, CURDATE()),
(2, 1, '钱七', '13800138005', '北京市海淀区五道口', 39.9929, 116.3388, 6800.00, 3, 0, CURDATE()),
(3, 1, '孙八', '13800138006', '北京市丰台区方庄', 39.8721, 116.4292, 35000.00, 1, 0, CURDATE());
