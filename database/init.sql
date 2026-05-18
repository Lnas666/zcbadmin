-- =============================================
-- 案件管理系统数据库初始化脚本
-- 数据库: MySQL 8.0
-- 创建时间: 2024-01-17
-- =============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS case_management DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE case_management;

-- =============================================
-- 一、系统管理模块
-- =============================================

-- 1.1 部门表
DROP TABLE IF EXISTS sys_dept;
CREATE TABLE sys_dept (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '部门ID',
    parent_id BIGINT DEFAULT 0 COMMENT '父部门ID',
    ancestors VARCHAR(500) DEFAULT '' COMMENT '祖级列表',
    dept_name VARCHAR(50) NOT NULL COMMENT '部门名称',
    dept_code VARCHAR(50) DEFAULT '' COMMENT '部门编码',
    dept_path VARCHAR(500) DEFAULT '' COMMENT '部门路径',
    level INT DEFAULT 1 COMMENT '层级',
    sort INT DEFAULT 0 COMMENT '排序',
    leader_id BIGINT DEFAULT NULL COMMENT '部门负责人ID',
    leader_name VARCHAR(50) DEFAULT '' COMMENT '部门负责人姓名',
    phone VARCHAR(20) DEFAULT '' COMMENT '联系电话',
    email VARCHAR(100) DEFAULT '' COMMENT '邮箱',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    del_flag TINYINT DEFAULT 0 COMMENT '删除标志：0-正常 1-删除',
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_parent (parent_id),
    INDEX idx_ancestors (ancestors(191))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='部门表';

-- 1.2 岗位表
DROP TABLE IF EXISTS sys_post;
CREATE TABLE sys_post (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '岗位ID',
    post_code VARCHAR(50) NOT NULL COMMENT '岗位编码',
    post_name VARCHAR(100) NOT NULL COMMENT '岗位名称',
    post_category VARCHAR(50) DEFAULT '' COMMENT '岗位类别',
    dept_id BIGINT DEFAULT NULL COMMENT '所属部门ID',
    post_level INT DEFAULT 1 COMMENT '岗位级别',
    sort INT DEFAULT 0 COMMENT '排序',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY uk_code (post_code),
    INDEX idx_dept (dept_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='岗位表';

-- 1.3 用户/员工表
DROP TABLE IF EXISTS sys_user;
CREATE TABLE sys_user (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
    user_name VARCHAR(50) NOT NULL COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码',
    real_name VARCHAR(50) NOT NULL COMMENT '真实姓名',
    user_code VARCHAR(50) DEFAULT '' COMMENT '员工编号',
    
    -- 基本信息
    gender TINYINT DEFAULT 0 COMMENT '性别：0-未知 1-男 2-女',
    avatar VARCHAR(255) DEFAULT '' COMMENT '头像',
    id_card VARCHAR(20) DEFAULT '' COMMENT '身份证号',
    birthday DATE DEFAULT NULL COMMENT '出生日期',
    nation VARCHAR(20) DEFAULT '' COMMENT '民族',
    native_place VARCHAR(100) DEFAULT '' COMMENT '籍贯',
    political_status VARCHAR(20) DEFAULT '' COMMENT '政治面貌',
    education VARCHAR(20) DEFAULT '' COMMENT '学历',
    degree VARCHAR(20) DEFAULT '' COMMENT '学位',
    major VARCHAR(50) DEFAULT '' COMMENT '专业',
    school VARCHAR(100) DEFAULT '' COMMENT '毕业院校',
    
    -- 联系信息
    phone VARCHAR(20) DEFAULT '' COMMENT '手机号',
    email VARCHAR(100) DEFAULT '' COMMENT '邮箱',
    wechat VARCHAR(50) DEFAULT '' COMMENT '微信号',
    qq VARCHAR(20) DEFAULT '' COMMENT 'QQ号',
    address VARCHAR(500) DEFAULT '' COMMENT '家庭住址',
    emergency_contact VARCHAR(50) DEFAULT '' COMMENT '紧急联系人',
    emergency_phone VARCHAR(20) DEFAULT '' COMMENT '紧急联系人电话',
    
    -- 工作信息
    dept_id BIGINT DEFAULT NULL COMMENT '部门ID',
    dept_name VARCHAR(100) DEFAULT '' COMMENT '部门名称',
    post_id BIGINT DEFAULT NULL COMMENT '岗位ID',
    post_name VARCHAR(100) DEFAULT '' COMMENT '岗位名称',
    post_ids JSON DEFAULT NULL COMMENT '兼职岗位ID列表',
    entry_date DATE DEFAULT NULL COMMENT '入职日期',
    regular_date DATE DEFAULT NULL COMMENT '转正日期',
    work_years INT DEFAULT 0 COMMENT '工龄',
    work_status TINYINT DEFAULT 2 COMMENT '在职状态：1-在职 2-试用期 3-实习 4-离职',
    
    -- 银行信息
    bank_name VARCHAR(100) DEFAULT '' COMMENT '开户银行',
    bank_account VARCHAR(50) DEFAULT '' COMMENT '银行账号',
    
    -- 社保信息
    social_security_no VARCHAR(50) DEFAULT '' COMMENT '社保账号',
    housing_fund_no VARCHAR(50) DEFAULT '' COMMENT '公积金账号',
    
    -- 系统信息
    user_type TINYINT DEFAULT 1 COMMENT '用户类型：1-内部员工 2-外部用户',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    del_flag TINYINT DEFAULT 0 COMMENT '删除标志：0-正常 1-删除',
    
    -- 登录信息
    login_type TINYINT DEFAULT 1 COMMENT '登录方式：1-账号密码 2-微信 3-短信',
    wx_openid VARCHAR(100) DEFAULT '' COMMENT '微信OpenID',
    wx_unionid VARCHAR(100) DEFAULT '' COMMENT '微信UnionID',
    mini_openid VARCHAR(100) DEFAULT '' COMMENT '小程序OpenID',
    
    -- 密码信息
    salt VARCHAR(50) DEFAULT '' COMMENT '密码盐值',
    password_strength TINYINT DEFAULT 1 COMMENT '密码强度：1-弱 2-中 3-强',
    pwd_error_count INT DEFAULT 0 COMMENT '密码错误次数',
    pwd_lock_time DATETIME DEFAULT NULL COMMENT '密码锁定时间',
    pwd_expire_time DATETIME DEFAULT NULL COMMENT '密码过期时间',
    pwd_update_date DATE DEFAULT NULL COMMENT '密码更新时间',
    need_change_pwd TINYINT DEFAULT 1 COMMENT '是否需要修改密码',
    remember_token VARCHAR(255) DEFAULT '' COMMENT '记住密码Token',
    
    login_ip VARCHAR(50) DEFAULT '' COMMENT '最后登录IP',
    login_date DATETIME DEFAULT NULL COMMENT '最后登录时间',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_user_name (user_name),
    UNIQUE KEY uk_user_code (user_code),
    INDEX idx_dept (dept_id),
    INDEX idx_post (post_id),
    INDEX idx_phone (phone),
    INDEX idx_status (status, del_flag)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户/员工表';

-- 1.4 员工档案扩展表
DROP TABLE IF EXISTS sys_user_profile;
CREATE TABLE sys_user_profile (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '档案ID',
    user_id BIGINT NOT NULL COMMENT '员工ID',
    
    work_experience JSON DEFAULT NULL COMMENT '工作经历',
    education_experience JSON DEFAULT NULL COMMENT '教育经历',
    family_members JSON DEFAULT NULL COMMENT '家庭成员',
    certificates JSON DEFAULT NULL COMMENT '证书资质',
    contract_info JSON DEFAULT NULL COMMENT '合同信息',
    attachments JSON DEFAULT NULL COMMENT '附件列表',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='员工档案扩展表';

-- 1.5 员工状态变更记录表
DROP TABLE IF EXISTS sys_user_status_log;
CREATE TABLE sys_user_status_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    user_id BIGINT NOT NULL COMMENT '员工ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '员工姓名',
    
    change_type VARCHAR(50) NOT NULL COMMENT '变更类型',
    before_status VARCHAR(50) DEFAULT '' COMMENT '变更前状态',
    after_status VARCHAR(50) DEFAULT '' COMMENT '变更后状态',
    before_dept VARCHAR(100) DEFAULT '' COMMENT '变更前部门',
    after_dept VARCHAR(100) DEFAULT '' COMMENT '变更后部门',
    before_post VARCHAR(100) DEFAULT '' COMMENT '变更前岗位',
    after_post VARCHAR(100) DEFAULT '' COMMENT '变更后岗位',
    before_salary DECIMAL(10,2) DEFAULT NULL COMMENT '变更前薪资',
    after_salary DECIMAL(10,2) DEFAULT NULL COMMENT '变更后薪资',
    
    reason VARCHAR(500) DEFAULT '' COMMENT '变更原因',
    remark TEXT COMMENT '备注',
    
    operator_id BIGINT DEFAULT NULL COMMENT '操作人ID',
    operator_name VARCHAR(50) DEFAULT '' COMMENT '操作人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_user (user_id),
    INDEX idx_type (change_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='员工状态变更记录表';

-- 1.6 角色表
DROP TABLE IF EXISTS sys_role;
CREATE TABLE sys_role (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '角色ID',
    role_name VARCHAR(50) NOT NULL COMMENT '角色名称',
    role_code VARCHAR(50) NOT NULL COMMENT '角色编码',
    role_type TINYINT DEFAULT 1 COMMENT '角色类型：1-系统角色 2-业务角色 3-自定义角色',
    
    data_scope TINYINT DEFAULT 1 COMMENT '数据范围：1-本人 2-本部门 3-本部门及下级 4-全部 5-自定义',
    custom_dept_ids JSON DEFAULT NULL COMMENT '自定义数据权限部门ID列表',
    
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    del_flag TINYINT DEFAULT 0 COMMENT '删除标志',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_code (role_code),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色表';

-- 1.7 菜单表
DROP TABLE IF EXISTS sys_menu;
CREATE TABLE sys_menu (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '菜单ID',
    parent_id BIGINT DEFAULT 0 COMMENT '父菜单ID',
    menu_name VARCHAR(50) NOT NULL COMMENT '菜单名称',
    menu_code VARCHAR(50) DEFAULT '' COMMENT '菜单编码',
    menu_type TINYINT NOT NULL COMMENT '类型：1-目录 2-菜单 3-按钮',
    
    path VARCHAR(255) DEFAULT '' COMMENT '路由地址',
    component VARCHAR(255) DEFAULT '' COMMENT '组件路径',
    redirect VARCHAR(255) DEFAULT '' COMMENT '重定向地址',
    permission VARCHAR(100) DEFAULT '' COMMENT '权限标识',
    
    icon VARCHAR(100) DEFAULT '' COMMENT '菜单图标',
    sort INT DEFAULT 0 COMMENT '排序',
    visible TINYINT DEFAULT 1 COMMENT '是否显示：0-隐藏 1-显示',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    
    is_frame TINYINT DEFAULT 0 COMMENT '是否外链：0-否 1-是',
    is_cache TINYINT DEFAULT 0 COMMENT '是否缓存：0-否 1-是',
    
    menu_path VARCHAR(500) DEFAULT '' COMMENT '菜单路径',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_parent (parent_id),
    INDEX idx_type (menu_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='菜单表';

-- 1.8 用户角色关联表
DROP TABLE IF EXISTS sys_user_role;
CREATE TABLE sys_user_role (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    role_id BIGINT NOT NULL COMMENT '角色ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    UNIQUE KEY uk_user_role (user_id, role_id),
    INDEX idx_user (user_id),
    INDEX idx_role (role_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户角色关联表';

-- 1.9 角色菜单关联表
DROP TABLE IF EXISTS sys_role_menu;
CREATE TABLE sys_role_menu (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    role_id BIGINT NOT NULL COMMENT '角色ID',
    menu_id BIGINT NOT NULL COMMENT '菜单ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    UNIQUE KEY uk_role_menu (role_id, menu_id),
    INDEX idx_role (role_id),
    INDEX idx_menu (menu_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色菜单关联表';

-- 1.10 角色部门关联表
DROP TABLE IF EXISTS sys_role_dept;
CREATE TABLE sys_role_dept (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    role_id BIGINT NOT NULL COMMENT '角色ID',
    dept_id BIGINT NOT NULL COMMENT '部门ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    UNIQUE KEY uk_role_dept (role_id, dept_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色部门关联表';

-- 1.11 岗位角色关联表
DROP TABLE IF EXISTS sys_post_role;
CREATE TABLE sys_post_role (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    post_id BIGINT NOT NULL COMMENT '岗位ID',
    role_id BIGINT NOT NULL COMMENT '角色ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    UNIQUE KEY uk_post_role (post_id, role_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='岗位角色关联表';

-- 1.12 登录日志表
DROP TABLE IF EXISTS sys_login_log;
CREATE TABLE sys_login_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    user_id BIGINT DEFAULT NULL COMMENT '用户ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '用户名',
    real_name VARCHAR(50) DEFAULT '' COMMENT '真实姓名',
    
    login_type TINYINT DEFAULT 1 COMMENT '登录方式：1-账号密码 2-微信 3-短信',
    login_ip VARCHAR(50) DEFAULT '' COMMENT '登录IP',
    login_location VARCHAR(200) DEFAULT '' COMMENT '登录地点',
    login_device VARCHAR(200) DEFAULT '' COMMENT '登录设备',
    login_browser VARCHAR(100) DEFAULT '' COMMENT '浏览器',
    login_os VARCHAR(100) DEFAULT '' COMMENT '操作系统',
    
    login_status TINYINT DEFAULT 1 COMMENT '登录状态：1-成功 2-失败',
    login_msg VARCHAR(500) DEFAULT '' COMMENT '登录消息',
    login_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '登录时间',
    
    token VARCHAR(500) DEFAULT '' COMMENT '登录Token',
    token_expire_time DATETIME DEFAULT NULL COMMENT 'Token过期时间',
    
    INDEX idx_user (user_id),
    INDEX idx_user_name (user_name),
    INDEX idx_login_time (login_time),
    INDEX idx_status (login_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='登录日志表';

-- 1.13 在线用户表
DROP TABLE IF EXISTS sys_user_online;
CREATE TABLE sys_user_online (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    session_id VARCHAR(100) NOT NULL COMMENT '会话ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '用户名',
    real_name VARCHAR(50) DEFAULT '' COMMENT '真实姓名',
    
    login_ip VARCHAR(50) DEFAULT '' COMMENT '登录IP',
    login_location VARCHAR(200) DEFAULT '' COMMENT '登录地点',
    login_device VARCHAR(200) DEFAULT '' COMMENT '登录设备',
    login_browser VARCHAR(100) DEFAULT '' COMMENT '浏览器',
    login_os VARCHAR(100) DEFAULT '' COMMENT '操作系统',
    login_time DATETIME DEFAULT NULL COMMENT '登录时间',
    
    token VARCHAR(500) DEFAULT '' COMMENT 'Token',
    expire_time DATETIME DEFAULT NULL COMMENT '过期时间',
    
    status TINYINT DEFAULT 1 COMMENT '状态：1-在线 0-离线',
    last_access_time DATETIME DEFAULT NULL COMMENT '最后访问时间',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_session (session_id),
    INDEX idx_user (user_id),
    INDEX idx_expire (expire_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='在线用户表';

-- 1.14 密码修改记录表
DROP TABLE IF EXISTS sys_password_log;
CREATE TABLE sys_password_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '用户名',
    
    old_password VARCHAR(255) DEFAULT '' COMMENT '旧密码',
    new_password VARCHAR(255) DEFAULT '' COMMENT '新密码',
    password_strength TINYINT DEFAULT 1 COMMENT '密码强度',
    
    change_type TINYINT DEFAULT 1 COMMENT '修改类型：1-主动修改 2-强制修改 3-重置密码',
    change_ip VARCHAR(50) DEFAULT '' COMMENT '修改IP',
    operator_id BIGINT DEFAULT NULL COMMENT '操作人ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='密码修改记录表';

-- 1.15 微信绑定表
DROP TABLE IF EXISTS sys_wechat_bind;
CREATE TABLE sys_wechat_bind (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    
    wx_openid VARCHAR(100) DEFAULT '' COMMENT '微信公众号OpenID',
    wx_unionid VARCHAR(100) DEFAULT '' COMMENT '微信UnionID',
    mini_openid VARCHAR(100) DEFAULT '' COMMENT '小程序OpenID',
    
    nickname VARCHAR(100) DEFAULT '' COMMENT '微信昵称',
    avatar VARCHAR(500) DEFAULT '' COMMENT '微信头像',
    gender TINYINT DEFAULT 0 COMMENT '性别',
    
    bind_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '绑定时间',
    bind_ip VARCHAR(50) DEFAULT '' COMMENT '绑定IP',
    status TINYINT DEFAULT 1 COMMENT '状态：1-已绑定 0-已解绑',
    
    UNIQUE KEY uk_user (user_id),
    INDEX idx_openid (wx_openid),
    INDEX idx_mini_openid (mini_openid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='微信绑定表';

-- 1.16 操作日志表
DROP TABLE IF EXISTS sys_oper_log;
CREATE TABLE sys_oper_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    module VARCHAR(50) DEFAULT '' COMMENT '模块名称',
    action VARCHAR(100) DEFAULT '' COMMENT '操作名称',
    method VARCHAR(200) DEFAULT '' COMMENT '方法名称',
    request_url VARCHAR(500) DEFAULT '' COMMENT '请求URL',
    request_method VARCHAR(20) DEFAULT '' COMMENT '请求方式',
    request_params TEXT COMMENT '请求参数',
    response_result TEXT COMMENT '响应结果',
    
    oper_ip VARCHAR(50) DEFAULT '' COMMENT '操作IP',
    oper_location VARCHAR(200) DEFAULT '' COMMENT '操作地点',
    oper_name VARCHAR(50) DEFAULT '' COMMENT '操作人姓名',
    oper_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    cost_time INT DEFAULT 0 COMMENT '耗时(毫秒)',
    
    status TINYINT DEFAULT 1 COMMENT '状态：1-成功 2-失败',
    error_msg TEXT COMMENT '错误信息',
    
    INDEX idx_module (module),
    INDEX idx_oper_name (oper_name),
    INDEX idx_oper_time (oper_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- =============================================
-- 二、案件管理模块
-- =============================================

-- 2.1 项目表
DROP TABLE IF EXISTS project;
CREATE TABLE project (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '项目ID',
    project_name VARCHAR(100) NOT NULL COMMENT '项目名称',
    project_code VARCHAR(50) DEFAULT '' COMMENT '项目编码',
    client_name VARCHAR(100) DEFAULT '' COMMENT '委托方名称',
    client_contact VARCHAR(50) DEFAULT '' COMMENT '委托方联系人',
    client_phone VARCHAR(20) DEFAULT '' COMMENT '委托方电话',
    
    project_type VARCHAR(50) DEFAULT '' COMMENT '项目类型',
    project_status TINYINT DEFAULT 1 COMMENT '项目状态：1-进行中 2-已完成 3-已暂停',
    
    start_date DATE DEFAULT NULL COMMENT '开始日期',
    end_date DATE DEFAULT NULL COMMENT '结束日期',
    
    ext_fields JSON DEFAULT NULL COMMENT '扩展字段配置',
    
    total_cases INT DEFAULT 0 COMMENT '总案件数',
    total_amount DECIMAL(18,2) DEFAULT 0 COMMENT '总金额',
    collected_amount DECIMAL(18,2) DEFAULT 0 COMMENT '已回款金额',
    
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    status TINYINT DEFAULT 1 COMMENT '状态',
    del_flag TINYINT DEFAULT 0 COMMENT '删除标志',
    
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_code (project_code),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='项目表';

-- 2.2 案件库主表
DROP TABLE IF EXISTS case_pool;
CREATE TABLE case_pool (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '案件ID',
    case_no VARCHAR(50) NOT NULL COMMENT '案件编号',
    project_id BIGINT NOT NULL COMMENT '项目ID',
    project_name VARCHAR(100) DEFAULT '' COMMENT '项目名称',
    
    -- 债务人信息（案件入库快照）
    debtor_name VARCHAR(100) NOT NULL COMMENT '债务人姓名（案件入库快照）',
    debtor_id_card VARCHAR(20) DEFAULT '' COMMENT '身份证号（案件入库快照）',
    debtor_phone VARCHAR(500) DEFAULT '' COMMENT '联系电话（案件入库快照）',
    debtor_address VARCHAR(500) DEFAULT '' COMMENT '地址（案件入库快照）',
    
    -- 债务信息
    debt_amount DECIMAL(15,2) NOT NULL COMMENT '欠款金额',
    debt_principal DECIMAL(15,2) DEFAULT 0 COMMENT '本金',
    debt_interest DECIMAL(15,2) DEFAULT 0 COMMENT '利息',
    debt_penalty DECIMAL(15,2) DEFAULT 0 COMMENT '违约金',
    debt_other DECIMAL(15,2) DEFAULT 0 COMMENT '其他费用',
    
    overdue_days INT DEFAULT 0 COMMENT '逾期天数',
    overdue_start_date DATE DEFAULT NULL COMMENT '开始逾期日期',
    debt_start_date DATE DEFAULT NULL COMMENT '欠款开始日期',
    debt_end_date DATE DEFAULT NULL COMMENT '欠款结束日期',
    
    -- 利率信息
    annual_rate DECIMAL(10,4) DEFAULT 0 COMMENT '年化利率(%)',
    overdue_rate DECIMAL(10,4) DEFAULT 0 COMMENT '逾期利率(%)',
    loan_date DATE DEFAULT NULL COMMENT '贷款日期',
    due_date DATE DEFAULT NULL COMMENT '到期日期',
    
    -- 案件状态
    case_status TINYINT DEFAULT 0 COMMENT '案件状态：0-待分配 1-催收中 2-已回款 3-诉讼中 4-已结案 5-坏账',
    case_stage VARCHAR(50) DEFAULT '' COMMENT '案件阶段：电催/外访/诉讼',
    
    current_handler_id BIGINT DEFAULT NULL COMMENT '当前处理人ID',
    current_handler_name VARCHAR(50) DEFAULT '' COMMENT '当前处理人姓名',
    assign_time DATETIME DEFAULT NULL COMMENT '分配时间',
    
    -- 催收统计
    total_collected DECIMAL(15,2) DEFAULT 0 COMMENT '累计回款金额',
    total_visit INT DEFAULT 0 COMMENT '外访次数',
    total_call INT DEFAULT 0 COMMENT '通话次数',
    last_follow_time DATETIME DEFAULT NULL COMMENT '最后跟进时间',
    
    -- 扩展字段
    ext_fields JSON DEFAULT NULL COMMENT '扩展字段',
    
    -- 关联债务人
    debtor_id BIGINT DEFAULT NULL COMMENT '债务人主表ID',
    
    -- 律所信息
    lawsuit_id BIGINT DEFAULT NULL COMMENT '诉讼案件ID',
    lawsuit_status TINYINT DEFAULT 0 COMMENT '诉讼状态：0-未诉讼 1-诉讼中 2-已结案',
    
    remark TEXT COMMENT '备注',
    status TINYINT DEFAULT 1 COMMENT '状态',
    del_flag TINYINT DEFAULT 0 COMMENT '删除标志',
    
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_case_no (case_no),
    INDEX idx_project (project_id),
    INDEX idx_debtor_name (debtor_name),
    INDEX idx_debtor_id_card (debtor_id_card),
    INDEX idx_handler (current_handler_id),
    INDEX idx_status (case_status),
    INDEX idx_debtor_id (debtor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='案件库主表';

-- 2.3 债务人主表（维护债务人最新信息）
DROP TABLE IF EXISTS debtor_master;
CREATE TABLE debtor_master (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '债务人ID',
    debtor_no VARCHAR(50) NOT NULL COMMENT '债务人编号',
    debtor_name VARCHAR(100) NOT NULL COMMENT '债务人姓名（最新）',
    debtor_id_card VARCHAR(20) DEFAULT '' COMMENT '身份证号（最新）',
    
    gender TINYINT DEFAULT 0 COMMENT '性别',
    birthday DATE DEFAULT NULL COMMENT '出生日期',
    
    phones JSON DEFAULT NULL COMMENT '联系电话列表（最新，JSON数组）',
    addresses JSON DEFAULT NULL COMMENT '地址列表（最新，JSON数组）',
    
    total_cases INT DEFAULT 0 COMMENT '关联案件总数',
    total_debt DECIMAL(18,2) DEFAULT 0 COMMENT '总欠款金额',
    total_collected DECIMAL(18,2) DEFAULT 0 COMMENT '总回款金额',
    
    risk_level TINYINT DEFAULT 0 COMMENT '风险等级：0-未知 1-低 2-中 3-高',
    
    remark TEXT COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_debtor_no (debtor_no),
    INDEX idx_id_card (debtor_id_card),
    INDEX idx_name (debtor_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='债务人主表（维护债务人最新信息）';

-- 2.4 案件分配记录表
DROP TABLE IF EXISTS case_assign_record;
CREATE TABLE case_assign_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    
    from_handler_id BIGINT DEFAULT NULL COMMENT '原处理人ID',
    from_handler_name VARCHAR(50) DEFAULT '' COMMENT '原处理人姓名',
    to_handler_id BIGINT NOT NULL COMMENT '新处理人ID',
    to_handler_name VARCHAR(50) DEFAULT '' COMMENT '新处理人姓名',
    
    assign_type VARCHAR(50) DEFAULT '' COMMENT '分配类型：系统分配/手动分配/调岗回收',
    assign_reason VARCHAR(500) DEFAULT '' COMMENT '分配原因',
    
    operator_id BIGINT DEFAULT NULL COMMENT '操作人ID',
    operator_name VARCHAR(50) DEFAULT '' COMMENT '操作人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_case (case_id),
    INDEX idx_handler (to_handler_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='案件分配记录表';

-- 2.5 案件转移记录表
DROP TABLE IF EXISTS case_transfer_record;
CREATE TABLE case_transfer_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    
    transfer_type VARCHAR(50) NOT NULL COMMENT '转移类型：催收转诉讼/诉讼转催收',
    from_stage VARCHAR(50) DEFAULT '' COMMENT '原阶段',
    to_stage VARCHAR(50) DEFAULT '' COMMENT '新阶段',
    
    from_handler_id BIGINT DEFAULT NULL COMMENT '原处理人ID',
    to_handler_id BIGINT DEFAULT NULL COMMENT '新处理人ID',
    
    transfer_reason VARCHAR(500) DEFAULT '' COMMENT '转移原因',
    
    operator_id BIGINT DEFAULT NULL COMMENT '操作人ID',
    operator_name VARCHAR(50) DEFAULT '' COMMENT '操作人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_case (case_id),
    INDEX idx_type (transfer_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='案件转移记录表';

-- =============================================
-- 三、催收管理模块
-- =============================================

-- 3.1 催收跟进记录表
DROP TABLE IF EXISTS collection_record;
CREATE TABLE collection_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    
    follow_type VARCHAR(50) DEFAULT '' COMMENT '跟进类型：电话/外访/短信/其他',
    follow_result VARCHAR(50) DEFAULT '' COMMENT '跟进结果',
    
    contact_name VARCHAR(50) DEFAULT '' COMMENT '联系人姓名',
    contact_relation VARCHAR(50) DEFAULT '' COMMENT '与债务人关系',
    contact_phone VARCHAR(20) DEFAULT '' COMMENT '联系电话',
    
    call_duration INT DEFAULT 0 COMMENT '通话时长(秒)',
    call_status TINYINT DEFAULT 0 COMMENT '通话状态：0-未接通 1-已接通',
    
    promise_amount DECIMAL(15,2) DEFAULT 0 COMMENT '承诺还款金额',
    promise_date DATE DEFAULT NULL COMMENT '承诺还款日期',
    
    follow_content TEXT COMMENT '跟进内容',
    next_follow_time DATETIME DEFAULT NULL COMMENT '下次跟进时间',
    
    location VARCHAR(200) DEFAULT '' COMMENT '外访地点',
    visit_photos JSON DEFAULT NULL COMMENT '外访照片',
    
    handler_id BIGINT NOT NULL COMMENT '处理人ID',
    handler_name VARCHAR(50) DEFAULT '' COMMENT '处理人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_case (case_id),
    INDEX idx_handler (handler_id),
    INDEX idx_follow_time (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='催收跟进记录表';

-- 3.2 回款登记表
DROP TABLE IF EXISTS payment_record;
CREATE TABLE payment_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '回款ID',
    payment_no VARCHAR(50) NOT NULL COMMENT '回款编号',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    
    payment_amount DECIMAL(15,2) NOT NULL COMMENT '回款金额',
    payment_type VARCHAR(50) DEFAULT '' COMMENT '还款类型：本金/利息/违约金',
    payment_method VARCHAR(50) DEFAULT '' COMMENT '还款方式：银行转账/微信/支付宝/现金',
    
    payment_date DATE NOT NULL COMMENT '还款日期',
    payment_account VARCHAR(100) DEFAULT '' COMMENT '还款账号',
    payment_voucher VARCHAR(500) DEFAULT '' COMMENT '还款凭证',
    
    verify_status TINYINT DEFAULT 0 COMMENT '审核状态：0-待审核 1-已通过 2-已驳回',
    verify_time DATETIME DEFAULT NULL COMMENT '审核时间',
    verify_user_id BIGINT DEFAULT NULL COMMENT '审核人ID',
    verify_user_name VARCHAR(50) DEFAULT '' COMMENT '审核人姓名',
    verify_remark VARCHAR(500) DEFAULT '' COMMENT '审核备注',
    
    collector_id BIGINT NOT NULL COMMENT '催收员ID',
    collector_name VARCHAR(50) DEFAULT '' COMMENT '催收员姓名',
    
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_payment_no (payment_no),
    INDEX idx_case (case_id),
    INDEX idx_collector (collector_id),
    INDEX idx_verify_status (verify_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='回款登记表';

-- 3.3 外访申请表
DROP TABLE IF EXISTS visit_apply;
CREATE TABLE visit_apply (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '申请ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    
    visit_address VARCHAR(500) NOT NULL COMMENT '外访地址',
    visit_reason VARCHAR(500) DEFAULT '' COMMENT '外访原因',
    plan_visit_date DATE NOT NULL COMMENT '计划外访日期',
    
    apply_status TINYINT DEFAULT 0 COMMENT '申请状态：0-待审批 1-已通过 2-已驳回',
    apply_user_id BIGINT NOT NULL COMMENT '申请人ID',
    apply_user_name VARCHAR(50) DEFAULT '' COMMENT '申请人姓名',
    apply_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
    
    approve_user_id BIGINT DEFAULT NULL COMMENT '审批人ID',
    approve_user_name VARCHAR(50) DEFAULT '' COMMENT '审批人姓名',
    approve_time DATETIME DEFAULT NULL COMMENT '审批时间',
    approve_remark VARCHAR(500) DEFAULT '' COMMENT '审批备注',
    
    -- 外访结果
    visit_status TINYINT DEFAULT 0 COMMENT '外访状态：0-未开始 1-进行中 2-已完成',
    actual_visit_time DATETIME DEFAULT NULL COMMENT '实际外访时间',
    visit_result TEXT COMMENT '外访结果',
    visit_photos JSON DEFAULT NULL COMMENT '外访照片',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_case (case_id),
    INDEX idx_apply_user (apply_user_id),
    INDEX idx_status (apply_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='外访申请表';

-- 3.4 提成记录表
DROP TABLE IF EXISTS commission_record;
CREATE TABLE commission_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '提成ID',
    commission_no VARCHAR(50) NOT NULL COMMENT '提成编号',
    
    user_id BIGINT NOT NULL COMMENT '员工ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '员工姓名',
    
    payment_id BIGINT NOT NULL COMMENT '回款ID',
    payment_no VARCHAR(50) DEFAULT '' COMMENT '回款编号',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    
    payment_amount DECIMAL(15,2) NOT NULL COMMENT '回款金额',
    commission_rate DECIMAL(5,4) DEFAULT 0 COMMENT '提成比例',
    commission_amount DECIMAL(15,2) NOT NULL COMMENT '提成金额',
    
    commission_type VARCHAR(50) DEFAULT '' COMMENT '提成类型：电催提成/外访提成',
    
    confirm_status TINYINT DEFAULT 0 COMMENT '确认状态：0-待确认 1-已确认',
    confirm_time DATETIME DEFAULT NULL COMMENT '确认时间',
    confirm_user_id BIGINT DEFAULT NULL COMMENT '确认人ID',
    
    salary_month VARCHAR(20) DEFAULT '' COMMENT '工资月份',
    salary_id BIGINT DEFAULT NULL COMMENT '工资单ID',
    
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_commission_no (commission_no),
    INDEX idx_user (user_id),
    INDEX idx_payment (payment_id),
    INDEX idx_salary_month (salary_month)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='提成记录表';

-- =============================================
-- 四、律所管理模块
-- =============================================

-- 4.1 诉讼案件表
DROP TABLE IF EXISTS lawsuit_case;
CREATE TABLE lawsuit_case (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '诉讼ID',
    lawsuit_no VARCHAR(50) NOT NULL COMMENT '诉讼编号',
    case_id BIGINT NOT NULL COMMENT '催收案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '催收案件编号',
    
    -- 诉讼信息
    court_name VARCHAR(100) DEFAULT '' COMMENT '受理法院',
    case_type VARCHAR(50) DEFAULT '' COMMENT '案件类型',
    lawsuit_amount DECIMAL(15,2) DEFAULT 0 COMMENT '诉讼金额',
    
    lawsuit_status TINYINT DEFAULT 0 COMMENT '诉讼状态：0-待立案 1-已立案 2-审理中 3-已判决 4-执行中 5-已结案',
    lawsuit_stage VARCHAR(50) DEFAULT '' COMMENT '诉讼阶段',
    
    filing_date DATE DEFAULT NULL COMMENT '立案日期',
    hearing_date DATE DEFAULT NULL COMMENT '开庭日期',
    judgment_date DATE DEFAULT NULL COMMENT '判决日期',
    
    judgment_result TEXT COMMENT '判决结果',
    execution_status TINYINT DEFAULT 0 COMMENT '执行状态',
    
    -- 律师信息
    lawyer_id BIGINT DEFAULT NULL COMMENT '主办律师ID',
    lawyer_name VARCHAR(50) DEFAULT '' COMMENT '主办律师姓名',
    assistant_id BIGINT DEFAULT NULL COMMENT '律师助理ID',
    assistant_name VARCHAR(50) DEFAULT '' COMMENT '律师助理姓名',
    
    -- 费用信息
    court_fee DECIMAL(15,2) DEFAULT 0 COMMENT '诉讼费',
    lawyer_fee DECIMAL(15,2) DEFAULT 0 COMMENT '律师费',
    other_fee DECIMAL(15,2) DEFAULT 0 COMMENT '其他费用',
    
    remark TEXT COMMENT '备注',
    status TINYINT DEFAULT 1 COMMENT '状态',
    del_flag TINYINT DEFAULT 0 COMMENT '删除标志',
    
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_lawsuit_no (lawsuit_no),
    INDEX idx_case (case_id),
    INDEX idx_lawyer (lawyer_id),
    INDEX idx_status (lawsuit_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='诉讼案件表';

-- 4.2 诉讼费用明细表
DROP TABLE IF EXISTS lawsuit_fee_detail;
CREATE TABLE lawsuit_fee_detail (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '费用ID',
    lawsuit_id BIGINT NOT NULL COMMENT '诉讼ID',
    lawsuit_no VARCHAR(50) DEFAULT '' COMMENT '诉讼编号',
    
    fee_type VARCHAR(50) NOT NULL COMMENT '费用类型：诉讼费/律师费/保全费/执行费/其他',
    fee_amount DECIMAL(15,2) NOT NULL COMMENT '费用金额',
    fee_date DATE DEFAULT NULL COMMENT '费用日期',
    
    pay_status TINYINT DEFAULT 0 COMMENT '支付状态：0-待支付 1-已支付',
    pay_time DATETIME DEFAULT NULL COMMENT '支付时间',
    
    sync_to_debt TINYINT DEFAULT 0 COMMENT '是否同步到欠款：0-否 1-是',
    sync_time DATETIME DEFAULT NULL COMMENT '同步时间',
    sync_debt_detail_id BIGINT DEFAULT NULL COMMENT '同步的债务明细ID',
    
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_lawsuit (lawsuit_id),
    INDEX idx_type (fee_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='诉讼费用明细表';

-- 4.3 诉讼进展记录表
DROP TABLE IF EXISTS lawsuit_progress;
CREATE TABLE lawsuit_progress (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '进展ID',
    lawsuit_id BIGINT NOT NULL COMMENT '诉讼ID',
    lawsuit_no VARCHAR(50) DEFAULT '' COMMENT '诉讼编号',
    
    progress_type VARCHAR(50) DEFAULT '' COMMENT '进展类型',
    progress_content TEXT COMMENT '进展内容',
    progress_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '进展时间',
    
    attachments JSON DEFAULT NULL COMMENT '附件',
    
    handler_id BIGINT DEFAULT NULL COMMENT '处理人ID',
    handler_name VARCHAR(50) DEFAULT '' COMMENT '处理人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_lawsuit (lawsuit_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='诉讼进展记录表';

-- =============================================
-- 五、财务管理模块
-- =============================================

-- 5.1 费用申请表
DROP TABLE IF EXISTS expense_apply;
CREATE TABLE expense_apply (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '申请ID',
    apply_no VARCHAR(50) NOT NULL COMMENT '申请编号',
    
    expense_type VARCHAR(50) NOT NULL COMMENT '费用类型',
    expense_amount DECIMAL(15,2) NOT NULL COMMENT '费用金额',
    expense_date DATE DEFAULT NULL COMMENT '费用日期',
    
    apply_reason VARCHAR(500) DEFAULT '' COMMENT '申请原因',
    attachments JSON DEFAULT NULL COMMENT '附件',
    
    apply_status TINYINT DEFAULT 0 COMMENT '申请状态：0-待审批 1-已通过 2-已驳回 3-已支付',
    
    apply_user_id BIGINT NOT NULL COMMENT '申请人ID',
    apply_user_name VARCHAR(50) DEFAULT '' COMMENT '申请人姓名',
    apply_dept_id BIGINT DEFAULT NULL COMMENT '申请部门ID',
    apply_dept_name VARCHAR(100) DEFAULT '' COMMENT '申请部门名称',
    apply_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
    
    approve_user_id BIGINT DEFAULT NULL COMMENT '审批人ID',
    approve_user_name VARCHAR(50) DEFAULT '' COMMENT '审批人姓名',
    approve_time DATETIME DEFAULT NULL COMMENT '审批时间',
    approve_remark VARCHAR(500) DEFAULT '' COMMENT '审批备注',
    
    pay_user_id BIGINT DEFAULT NULL COMMENT '支付人ID',
    pay_user_name VARCHAR(50) DEFAULT '' COMMENT '支付人姓名',
    pay_time DATETIME DEFAULT NULL COMMENT '支付时间',
    pay_voucher VARCHAR(500) DEFAULT '' COMMENT '支付凭证',
    
    invoice_status TINYINT DEFAULT 0 COMMENT '发票状态：0-未开票 1-已开票',
    invoice_no VARCHAR(100) DEFAULT '' COMMENT '发票号码',
    invoice_time DATETIME DEFAULT NULL COMMENT '开票时间',
    invoice_file VARCHAR(500) DEFAULT '' COMMENT '发票文件',
    
    reimburse_status TINYINT DEFAULT 0 COMMENT '报销状态：0-未报销 1-已报销',
    reimburse_time DATETIME DEFAULT NULL COMMENT '报销时间',
    
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_apply_no (apply_no),
    INDEX idx_apply_user (apply_user_id),
    INDEX idx_status (apply_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='费用申请表';

-- 5.2 工资单表
DROP TABLE IF EXISTS salary_sheet;
CREATE TABLE salary_sheet (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '工资单ID',
    salary_month VARCHAR(20) NOT NULL COMMENT '工资月份',
    user_id BIGINT NOT NULL COMMENT '员工ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '员工姓名',
    dept_id BIGINT DEFAULT NULL COMMENT '部门ID',
    dept_name VARCHAR(100) DEFAULT '' COMMENT '部门名称',
    
    base_salary DECIMAL(10,2) DEFAULT 0 COMMENT '基本工资',
    performance_salary DECIMAL(10,2) DEFAULT 0 COMMENT '绩效工资',
    commission_amount DECIMAL(10,2) DEFAULT 0 COMMENT '提成金额',
    bonus DECIMAL(10,2) DEFAULT 0 COMMENT '奖金',
    subsidy DECIMAL(10,2) DEFAULT 0 COMMENT '补贴',
    
    social_deduction DECIMAL(10,2) DEFAULT 0 COMMENT '社保扣款',
    housing_deduction DECIMAL(10,2) DEFAULT 0 COMMENT '公积金扣款',
    tax_deduction DECIMAL(10,2) DEFAULT 0 COMMENT '个税扣款',
    other_deduction DECIMAL(10,2) DEFAULT 0 COMMENT '其他扣款',
    
    actual_salary DECIMAL(10,2) DEFAULT 0 COMMENT '实发工资',
    
    confirm_status TINYINT DEFAULT 0 COMMENT '确认状态：0-待确认 1-已确认',
    confirm_time DATETIME DEFAULT NULL COMMENT '确认时间',
    
    pay_status TINYINT DEFAULT 0 COMMENT '发放状态：0-未发放 1-已发放',
    pay_time DATETIME DEFAULT NULL COMMENT '发放时间',
    
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_month_user (salary_month, user_id),
    INDEX idx_month (salary_month),
    INDEX idx_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工资单表';

-- =============================================
-- 六、行政管理模块
-- =============================================

-- 6.1 公告表
DROP TABLE IF EXISTS notice;
CREATE TABLE notice (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '公告ID',
    notice_title VARCHAR(200) NOT NULL COMMENT '公告标题',
    notice_content TEXT COMMENT '公告内容',
    notice_type TINYINT DEFAULT 1 COMMENT '公告类型：1-通知 2-公告',
    
    status TINYINT DEFAULT 1 COMMENT '状态：0-关闭 1-正常',
    is_top TINYINT DEFAULT 0 COMMENT '是否置顶',
    
    publish_time DATETIME DEFAULT NULL COMMENT '发布时间',
    
    created_by BIGINT DEFAULT NULL COMMENT '创建人',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='公告表';

-- 6.2 案件导入记录表
DROP TABLE IF EXISTS case_import_record;
CREATE TABLE case_import_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    import_no VARCHAR(50) NOT NULL COMMENT '导入编号',
    project_id BIGINT NOT NULL COMMENT '项目ID',
    project_name VARCHAR(100) DEFAULT '' COMMENT '项目名称',
    
    file_name VARCHAR(200) DEFAULT '' COMMENT '文件名称',
    file_path VARCHAR(500) DEFAULT '' COMMENT '文件路径',
    
    total_count INT DEFAULT 0 COMMENT '总条数',
    success_count INT DEFAULT 0 COMMENT '成功条数',
    fail_count INT DEFAULT 0 COMMENT '失败条数',
    
    import_status TINYINT DEFAULT 0 COMMENT '导入状态：0-进行中 1-完成 2-失败',
    error_file VARCHAR(500) DEFAULT '' COMMENT '错误文件路径',
    
    operator_id BIGINT DEFAULT NULL COMMENT '操作人ID',
    operator_name VARCHAR(50) DEFAULT '' COMMENT '操作人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    UNIQUE KEY uk_import_no (import_no),
    INDEX idx_project (project_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT='案件导入记录表';

-- 5.2 案件联系人表
DROP TABLE IF EXISTS case_contact;
CREATE TABLE case_contact (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '联系人ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    contact_name VARCHAR(50) DEFAULT '' COMMENT '联系人姓名',
    contact_relation VARCHAR(50) DEFAULT '' COMMENT '与债务人关系',
    contact_phone VARCHAR(100) DEFAULT '' COMMENT '联系电话',
    contact_address VARCHAR(500) DEFAULT '' COMMENT '联系地址',
    is_primary TINYINT DEFAULT 0 COMMENT '是否主要联系人：0-否 1-是',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_case (case_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT='案件联系人表';

-- 5.3 案件地址表
DROP TABLE IF EXISTS case_address;
CREATE TABLE case_address (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '地址ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    address_type VARCHAR(50) DEFAULT '' COMMENT '地址类型：家庭/单位/其他',
    address VARCHAR(500) DEFAULT '' COMMENT '详细地址',
    province VARCHAR(50) DEFAULT '' COMMENT '省份',
    city VARCHAR(50) DEFAULT '' COMMENT '城市',
    district VARCHAR(50) DEFAULT '' COMMENT '区县',
    is_valid TINYINT DEFAULT 1 COMMENT '是否有效：0-无效 1-有效',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_case (case_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT='案件地址表';

-- 5.4 案件日志表
DROP TABLE IF EXISTS case_log;
CREATE TABLE case_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    log_type VARCHAR(50) DEFAULT '' COMMENT '日志类型',
    log_content TEXT COMMENT '日志内容',
    operator_id BIGINT DEFAULT NULL COMMENT '操作人ID',
    operator_name VARCHAR(50) DEFAULT '' COMMENT '操作人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_case (case_id),
    INDEX idx_type (log_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='案件日志表';

-- 5.5 官费明细表
DROP TABLE IF EXISTS case_official_fee;
CREATE TABLE case_official_fee (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    case_id BIGINT NOT NULL COMMENT '案件ID',
    fee_type VARCHAR(50) DEFAULT '' COMMENT '费用类型',
    fee_amount DECIMAL(15,2) DEFAULT 0 COMMENT '费用金额',
    apply_date DATE DEFAULT NULL COMMENT '申请日期',
    pay_date DATE DEFAULT NULL COMMENT '缴费日期',
    status VARCHAR(20) DEFAULT 'applied' COMMENT '状态：applied-已申请 paid-已缴费',
    remark VARCHAR(500) DEFAULT '' COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_case (case_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='官费明细表';

-- =============================================
-- 六、文书管理模块
-- =============================================

-- 6.1 文书模板表
DROP TABLE IF EXISTS doc_template;
CREATE TABLE doc_template (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    template_name VARCHAR(100) NOT NULL COMMENT '模板名称',
    template_code VARCHAR(50) DEFAULT '' COMMENT '模板编码',
    template_type VARCHAR(50) NOT NULL COMMENT '模板类型：催收函/律师函/调解协议/还款协议/起诉状/其他',
    template_content LONGTEXT COMMENT '模板内容(HTML)',
    variables JSON DEFAULT NULL COMMENT '变量定义',
    description VARCHAR(500) DEFAULT '' COMMENT '模板说明',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用 1-启用',
    sort INT DEFAULT 0 COMMENT '排序',
    created_by BIGINT DEFAULT NULL COMMENT '创建人ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_type (template_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文书模板表';

-- 6.2 文书生成记录表
DROP TABLE IF EXISTS doc_record;
CREATE TABLE doc_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    doc_no VARCHAR(50) DEFAULT '' COMMENT '文书编号',
    template_id BIGINT NOT NULL COMMENT '模板ID',
    template_name VARCHAR(100) DEFAULT '' COMMENT '模板名称',
    template_type VARCHAR(50) DEFAULT '' COMMENT '模板类型',
    
    case_id BIGINT DEFAULT NULL COMMENT '关联案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    debtor_name VARCHAR(100) DEFAULT '' COMMENT '债务人姓名',
    
    doc_name VARCHAR(200) DEFAULT '' COMMENT '文书名称',
    doc_content LONGTEXT COMMENT '文书内容',
    doc_url VARCHAR(500) DEFAULT '' COMMENT '文书文件URL',
    doc_format VARCHAR(20) DEFAULT 'docx' COMMENT '文件格式：docx/pdf',
    
    variables_data JSON DEFAULT NULL COMMENT '变量数据快照',
    
    created_by BIGINT DEFAULT NULL COMMENT '创建人ID',
    created_by_name VARCHAR(50) DEFAULT '' COMMENT '创建人姓名',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_template (template_id),
    INDEX idx_case (case_id),
    INDEX idx_type (template_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文书生成记录表';

-- =============================================
-- 七、通话记录模块
-- =============================================

-- 7.1 通话记录表
DROP TABLE IF EXISTS call_record;
CREATE TABLE call_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    call_no VARCHAR(50) DEFAULT '' COMMENT '通话编号',
    
    case_id BIGINT DEFAULT NULL COMMENT '案件ID',
    case_no VARCHAR(50) DEFAULT '' COMMENT '案件编号',
    
    user_id BIGINT DEFAULT NULL COMMENT '催收员ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '催收员姓名',
    
    phone VARCHAR(20) DEFAULT '' COMMENT '拨打号码',
    phone_owner VARCHAR(50) DEFAULT '' COMMENT '号码归属人',
    
    call_type TINYINT DEFAULT 1 COMMENT '类型：1-呼出 2-呼入',
    call_status TINYINT DEFAULT 0 COMMENT '状态：0-未接通 1-已接通 2-无人接听 3-忙线 4-关机',
    
    duration INT DEFAULT 0 COMMENT '通话时长(秒)',
    recording_url VARCHAR(500) DEFAULT '' COMMENT '录音URL',
    
    call_result VARCHAR(500) DEFAULT '' COMMENT '通话结果',
    next_action VARCHAR(200) DEFAULT '' COMMENT '下一步行动',
    
    called_at DATETIME DEFAULT NULL COMMENT '通话时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_case (case_id),
    INDEX idx_user (user_id),
    INDEX idx_phone (phone),
    INDEX idx_called_at (called_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='通话记录表';

-- =============================================
-- 八、操作日志模块
-- =============================================

-- 8.1 操作日志表
DROP TABLE IF EXISTS sys_oper_log;
CREATE TABLE sys_oper_log (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    user_id BIGINT DEFAULT NULL COMMENT '操作用户ID',
    user_name VARCHAR(50) DEFAULT '' COMMENT '操作用户名',
    dept_id BIGINT DEFAULT NULL COMMENT '部门ID',
    dept_name VARCHAR(100) DEFAULT '' COMMENT '部门名称',
    
    module VARCHAR(50) DEFAULT '' COMMENT '模块名称',
    action VARCHAR(50) DEFAULT '' COMMENT '操作类型',
    method VARCHAR(200) DEFAULT '' COMMENT '请求方法',
    
    target_type VARCHAR(50) DEFAULT '' COMMENT '目标类型',
    target_id BIGINT DEFAULT NULL COMMENT '目标ID',
    
    content TEXT COMMENT '操作内容',
    before_data JSON DEFAULT NULL COMMENT '修改前数据',
    after_data JSON DEFAULT NULL COMMENT '修改后数据',
    
    ip VARCHAR(50) DEFAULT '' COMMENT 'IP地址',
    location VARCHAR(200) DEFAULT '' COMMENT '操作地点',
    browser VARCHAR(100) DEFAULT '' COMMENT '浏览器',
    os VARCHAR(100) DEFAULT '' COMMENT '操作系统',
    
    status TINYINT DEFAULT 1 COMMENT '状态：0-失败 1-成功',
    error_msg TEXT COMMENT '错误信息',
    
    cost_time INT DEFAULT 0 COMMENT '耗时(毫秒)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_user (user_id),
    INDEX idx_module (module),
    INDEX idx_target (target_type, target_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';
