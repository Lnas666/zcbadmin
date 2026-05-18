USE case_management;

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(706, 7, '字典管理', 'dict', 2, '/system/dict', 'system/Dict', 'dict:list', 'BookOutlined', 6, 1, 1)
ON DUPLICATE KEY UPDATE menu_name = '字典管理';

INSERT INTO sys_role_menu (role_id, menu_id) VALUES (1, 706)
ON DUPLICATE KEY UPDATE role_id = role_id;

CREATE TABLE IF NOT EXISTS sys_dict_type (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '字典类型ID',
    dict_name VARCHAR(100) NOT NULL COMMENT '字典名称',
    dict_type VARCHAR(100) NOT NULL COMMENT '字典类型',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_dict_type (dict_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='字典类型表';

CREATE TABLE IF NOT EXISTS sys_dict_data (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '字典数据ID',
    dict_type VARCHAR(100) NOT NULL COMMENT '字典类型',
    dict_label VARCHAR(100) NOT NULL COMMENT '字典标签',
    dict_value VARCHAR(100) NOT NULL COMMENT '字典键值',
    dict_sort INT DEFAULT 0 COMMENT '字典排序',
    css_class VARCHAR(100) DEFAULT '' COMMENT '样式属性',
    list_class VARCHAR(100) DEFAULT '' COMMENT '表格回显样式',
    is_default TINYINT DEFAULT 0 COMMENT '是否默认：0-否 1-是',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_dict_type (dict_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='字典数据表';

INSERT INTO sys_dict_type (dict_name, dict_type, status, remark) VALUES
('案件状态', 'case_status', 1, '案件状态字典'),
('跟进方式', 'follow_type', 1, '跟进方式字典'),
('跟进结果', 'follow_result', 1, '跟进结果字典'),
('在职状态', 'work_status', 1, '员工在职状态字典'),
('用户状态', 'user_status', 1, '用户状态字典'),
('性别', 'gender', 1, '性别字典'),
('回款方式', 'payment_method', 1, '回款方式字典'),
('案件阶段', 'case_stage', 1, '案件阶段字典')
ON DUPLICATE KEY UPDATE dict_name = VALUES(dict_name);

INSERT INTO sys_dict_data (dict_type, dict_label, dict_value, dict_sort, is_default, status) VALUES
('case_status', '待分配', '0', 1, 0, 1),
('case_status', '催收中', '1', 2, 0, 1),
('case_status', '已结案', '2', 3, 0, 1),
('case_status', '已核销', '3', 4, 0, 1),
('follow_type', '电话', '电话', 1, 1, 1),
('follow_type', '短信', '短信', 2, 0, 1),
('follow_type', '外访', '外访', 3, 0, 1),
('follow_type', '微信', '微信', 4, 0, 1),
('follow_result', '承诺还款', '承诺还款', 1, 0, 1),
('follow_result', '部分还款', '部分还款', 2, 0, 1),
('follow_result', '拒绝还款', '拒绝还款', 3, 0, 1),
('follow_result', '无人接听', '无人接听', 4, 0, 1),
('follow_result', '空号', '空号', 5, 0, 1),
('follow_result', '其他', '其他', 6, 0, 1),
('work_status', '在职', '1', 1, 0, 1),
('work_status', '试用期', '2', 2, 1, 1),
('work_status', '实习', '3', 3, 0, 1),
('work_status', '离职', '4', 4, 0, 1),
('user_status', '正常', '1', 1, 1, 1),
('user_status', '禁用', '0', 2, 0, 1),
('gender', '未知', '0', 1, 1, 1),
('gender', '男', '1', 2, 0, 1),
('gender', '女', '2', 3, 0, 1),
('payment_method', '银行转账', '银行转账', 1, 1, 1),
('payment_method', '微信', '微信', 2, 0, 1),
('payment_method', '支付宝', '支付宝', 3, 0, 1),
('payment_method', '现金', '现金', 4, 0, 1),
('case_stage', '初级催收', '初级催收', 1, 1, 1),
('case_stage', '中级催收', '中级催收', 2, 0, 1),
('case_stage', '高级催收', '高级催收', 3, 0, 1),
('case_stage', '法务催收', '法务催收', 4, 0, 1)
ON DUPLICATE KEY UPDATE dict_label = VALUES(dict_label);
