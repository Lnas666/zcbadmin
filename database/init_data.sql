-- =============================================
-- 案件管理系统初始数据脚本
-- =============================================

USE case_management;

-- =============================================
-- 一、部门数据
-- =============================================

INSERT INTO sys_dept (id, parent_id, ancestors, dept_name, dept_code, dept_path, level, sort, status) VALUES
(1, 0, '0', '总公司', 'HQ', '总公司', 1, 0, 1),
(2, 1, '0,1', '催收部', 'COLL', '总公司/催收部', 2, 1, 1),
(3, 2, '0,1,2', '电催组', 'COLL_PHONE', '总公司/催收部/电催组', 3, 1, 1),
(4, 2, '0,1,2', '外访组', 'COLL_VISIT', '总公司/催收部/外访组', 3, 2, 1),
(5, 1, '0,1', '律所部', 'LAW', '总公司/律所部', 2, 2, 1),
(6, 1, '0,1', '财务部', 'FIN', '总公司/财务部', 2, 3, 1),
(7, 1, '0,1', '行政部', 'ADMIN', '总公司/行政部', 2, 4, 1);

-- =============================================
-- 二、岗位数据
-- =============================================

INSERT INTO sys_post (id, post_code, post_name, post_category, dept_id, post_level, sort, status) VALUES
(1, 'super_admin', '超级管理员', '管理', 1, 1, 0, 1),
(2, 'coll_manager', '催收主管', '管理', 2, 2, 1, 1),
(3, 'phone_collector', '电催员', '业务', 3, 3, 1, 1),
(4, 'visit_collector', '外访员', '业务', 4, 3, 2, 1),
(5, 'phone_visit_collector', '电催+外访', '业务', 2, 3, 3, 1),
(6, 'law_manager', '律所主管', '管理', 5, 2, 1, 1),
(7, 'lawyer', '律师', '业务', 5, 3, 2, 1),
(8, 'lawyer_assistant', '律师助理', '业务', 5, 4, 3, 1),
(9, 'fin_manager', '财务主管', '管理', 6, 2, 1, 1),
(10, 'fin_staff', '财务人员', '业务', 6, 3, 2, 1),
(11, 'admin_manager', '行政主管', '管理', 7, 2, 1, 1),
(12, 'admin_staff', '行政人员', '业务', 7, 3, 2, 1);

-- =============================================
-- 三、角色数据
-- =============================================

INSERT INTO sys_role (id, role_name, role_code, role_type, data_scope, status, remark) VALUES
(1, '超级管理员', 'super_admin', 1, 4, 1, '拥有所有权限'),
(2, '催收主管', 'collection_manager', 2, 3, 1, '催收部门管理权限'),
(3, '电催员', 'phone_collector', 2, 1, 1, '电催业务权限'),
(4, '外访员', 'visit_collector', 2, 1, 1, '外访业务权限'),
(5, '电催+外访', 'phone_visit_collector', 2, 1, 1, '电催和外访业务权限'),
(6, '律所主管', 'lawyer_manager', 2, 3, 1, '律所部门管理权限'),
(7, '律师', 'lawyer', 2, 1, 1, '律师业务权限'),
(8, '律师助理', 'lawyer_assistant', 2, 1, 1, '律师助理权限'),
(9, '财务主管', 'finance_manager', 2, 3, 1, '财务部门管理权限'),
(10, '财务人员', 'finance_staff', 2, 2, 1, '财务业务权限'),
(11, '行政主管', 'admin_manager', 2, 4, 1, '行政部门管理权限'),
(12, '行政人员', 'admin_staff', 2, 2, 1, '行政业务权限');

-- =============================================
-- 四、菜单数据
-- =============================================

-- 一级菜单
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, visible, status) VALUES
(1, 0, '工作台', 'dashboard', 1, '/dashboard', 'dashboard/index', 'HomeOutlined', 0, 1, 1),
(2, 0, '案件管理', 'case', 1, '/case', NULL, 'FolderOutlined', 1, 1, 1),
(3, 0, '催收管理', 'collection', 1, '/collection', NULL, 'PhoneOutlined', 2, 1, 1),
(4, 0, '律所管理', 'lawyer', 1, '/lawyer', NULL, 'AuditOutlined', 3, 1, 1),
(5, 0, '财务管理', 'finance', 1, '/finance', NULL, 'AccountBookOutlined', 4, 1, 1),
(6, 0, '行政管理', 'admin', 1, '/admin', NULL, 'SettingOutlined', 5, 1, 1),
(7, 0, '系统管理', 'system', 1, '/system', NULL, 'ToolOutlined', 6, 1, 1);

-- 二级菜单 - 工作台
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(101, 1, '首页', 'dashboard_home', 2, '/dashboard/home', 'dashboard/Home', '', 'HomeOutlined', 1, 1, 1);

-- 二级菜单 - 案件管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(201, 2, '案件库', 'case_pool', 2, '/case/pool', 'case/Pool', 'case:list', 'DatabaseOutlined', 1, 1, 1),
(202, 2, '案件分配', 'case_assign', 2, '/case/assign', 'case/Assign', 'case:assign', 'ApartmentOutlined', 2, 1, 1),
(203, 2, '案件导入', 'case_import', 2, '/case/import', 'case/Import', 'case:import', 'ImportOutlined', 3, 1, 1),
(204, 2, '项目管理', 'project', 2, '/case/project', 'case/Project', 'project:list', 'ProjectOutlined', 4, 1, 1);

-- 二级菜单 - 催收管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(301, 3, '我的案件', 'my_case', 2, '/collection/my-case', 'collection/MyCase', 'case:view', 'FileOutlined', 1, 1, 1),
(302, 3, '跟进管理', 'follow', 2, '/collection/follow', 'collection/Follow', 'follow:list', 'MessageOutlined', 2, 1, 1),
(303, 3, '回款登记', 'payment', 2, '/collection/payment', 'collection/Payment', 'payment:list', 'PayCircleOutlined', 3, 1, 1),
(304, 3, '外访申请', 'visit_apply', 2, '/collection/visit-apply', 'collection/VisitApply', 'visit:apply', 'CarOutlined', 4, 1, 1),
(305, 3, '提成管理', 'commission', 2, '/collection/commission', 'collection/Commission', 'commission:list', 'RiseOutlined', 5, 1, 1);

-- 二级菜单 - 律所管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(401, 4, '诉讼案件', 'lawsuit', 2, '/lawyer/lawsuit', 'lawyer/Lawsuit', 'lawsuit:list', 'FileSearchOutlined', 1, 1, 1),
(402, 4, '诉讼进展', 'lawsuit_progress', 2, '/lawyer/progress', 'lawyer/Progress', 'lawsuit:progress', 'SyncOutlined', 2, 1, 1),
(403, 4, '诉讼费用', 'lawsuit_fee', 2, '/lawyer/fee', 'lawyer/Fee', 'lawsuit:fee', 'DollarOutlined', 3, 1, 1);

-- 二级菜单 - 财务管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(501, 5, '回款审核', 'payment_audit', 2, '/finance/payment-audit', 'finance/PaymentAudit', 'payment:audit', 'CheckOutlined', 1, 1, 1),
(502, 5, '费用管理', 'expense', 2, '/finance/expense', 'finance/Expense', 'expense:list', 'WalletOutlined', 2, 1, 1),
(503, 5, '工资管理', 'salary', 2, '/finance/salary', 'finance/Salary', 'salary:list', 'MoneyCollectOutlined', 3, 1, 1),
(504, 5, '财务报表', 'finance_report', 2, '/finance/report', 'finance/Report', 'report:view', 'BarChartOutlined', 4, 1, 1);

-- 二级菜单 - 行政管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(601, 6, '公告管理', 'notice', 2, '/admin/notice', 'admin/Notice', 'notice:list', 'NotificationOutlined', 1, 1, 1);

-- 二级菜单 - 系统管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, permission, icon, sort, visible, status) VALUES
(701, 7, '员工管理', 'user', 2, '/system/user', 'system/User', 'user:list', 'UserOutlined', 1, 1, 1),
(702, 7, '部门管理', 'dept', 2, '/system/dept', 'system/Dept', 'dept:list', 'ApartmentOutlined', 2, 1, 1),
(703, 7, '岗位管理', 'post', 2, '/system/post', 'system/Post', 'post:list', 'IdcardOutlined', 3, 1, 1),
(704, 7, '角色管理', 'role', 2, '/system/role', 'system/Role', 'role:list', 'TeamOutlined', 4, 1, 1),
(705, 7, '菜单管理', 'menu', 2, '/system/menu', 'system/Menu', 'menu:list', 'MenuOutlined', 5, 1, 1),
(706, 7, '字典管理', 'dict', 2, '/system/dict', 'system/Dict', 'dict:list', 'BookOutlined', 6, 1, 1),
(707, 7, '登录日志', 'login_log', 2, '/system/login-log', 'system/LoginLog', 'log:list', 'FileTextOutlined', 7, 1, 1);

-- 三级按钮权限 - 案件管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, permission, sort, visible, status) VALUES
(20101, 201, '查看', 'case_view', 3, 'case:view', 1, 1, 1),
(20102, 201, '新增', 'case_add', 3, 'case:add', 2, 1, 1),
(20103, 201, '编辑', 'case_edit', 3, 'case:edit', 3, 1, 1),
(20104, 201, '删除', 'case_delete', 3, 'case:delete', 4, 1, 1),
(20105, 201, '导出', 'case_export', 3, 'case:export', 5, 1, 1),
(20201, 202, '分配', 'case_assign_btn', 3, 'case:assign', 1, 1, 1),
(20301, 203, '导入', 'case_import_btn', 3, 'case:import', 1, 1, 1),
(20302, 203, '下载模板', 'case_template', 3, 'case:template', 2, 1, 1);

-- 三级按钮权限 - 催收管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, permission, sort, visible, status) VALUES
(30101, 301, '跟进', 'case_follow', 3, 'case:follow', 1, 1, 1),
(30301, 303, '登记回款', 'payment_register', 3, 'payment:register', 1, 1, 1),
(30401, 304, '申请外访', 'visit_apply_btn', 3, 'visit:apply', 1, 1, 1),
(30501, 305, '确认提成', 'commission_confirm', 3, 'commission:confirm', 1, 1, 1);

-- 三级按钮权限 - 财务管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, permission, sort, visible, status) VALUES
(50101, 501, '审核', 'payment_audit_btn', 3, 'payment:audit', 1, 1, 1),
(50201, 502, '支付', 'expense_pay', 3, 'expense:pay', 1, 1, 1),
(50301, 503, '生成工资单', 'salary_generate', 3, 'salary:generate', 1, 1, 1);

-- 三级按钮权限 - 系统管理
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, permission, sort, visible, status) VALUES
(70101, 701, '新增', 'user_add', 3, 'user:add', 1, 1, 1),
(70102, 701, '编辑', 'user_edit', 3, 'user:edit', 2, 1, 1),
(70103, 701, '删除', 'user_delete', 3, 'user:delete', 3, 1, 1),
(70104, 701, '重置密码', 'user_reset_pwd', 3, 'user:resetPwd', 4, 1, 1),
(70105, 701, '授权', 'user_auth', 3, 'user:auth', 5, 1, 1);

-- =============================================
-- 五、角色菜单关联
-- =============================================

-- 超级管理员拥有所有菜单
INSERT INTO sys_role_menu (role_id, menu_id)
SELECT 1, id FROM sys_menu;

-- 催收主管菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(2, 1), (2, 101),
(2, 2), (2, 201), (2, 202), (2, 203), (2, 204), (2, 20101), (2, 20102), (2, 20103), (2, 20104), (2, 20105), (2, 20201), (2, 20301), (2, 20302),
(2, 3), (2, 301), (2, 302), (2, 303), (2, 304), (2, 305), (2, 30101), (2, 30301), (2, 30401), (2, 30501);

-- 电催员菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(3, 1), (3, 101),
(3, 3), (3, 301), (3, 302), (3, 303), (3, 304), (3, 305), (3, 30101), (3, 30301), (3, 30401);

-- 外访员菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(4, 1), (4, 101),
(4, 3), (4, 301), (4, 302), (4, 303), (4, 304), (4, 305), (4, 30101), (4, 30301), (4, 30401);

-- 电催+外访菜单权限（合并电催和外访的权限）
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(5, 1), (5, 101),
(5, 3), (5, 301), (5, 302), (5, 303), (5, 304), (5, 305), (5, 30101), (5, 30301), (5, 30401);

-- 律所主管菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(6, 1), (6, 101),
(6, 4), (6, 401), (6, 402), (6, 403);

-- 律师菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(7, 1), (7, 101),
(7, 4), (7, 401), (7, 402), (7, 403);

-- 财务主管菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(9, 1), (9, 101),
(9, 5), (9, 501), (9, 502), (9, 503), (9, 504), (9, 50101), (9, 50201), (9, 50301);

-- 财务人员菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(10, 1), (10, 101),
(10, 5), (10, 501), (10, 502), (10, 503), (10, 504), (10, 50101), (10, 50201);

-- 行政主管菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(11, 1), (11, 101),
(11, 6), (11, 601),
(11, 7), (11, 701), (11, 702), (11, 703), (11, 704), (11, 705), (11, 706), (11, 70101), (11, 70102), (11, 70103), (11, 70104), (11, 70105);

-- 行政人员菜单权限
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(12, 1), (12, 101),
(12, 6), (12, 601),
(12, 7), (12, 701), (12, 702), (12, 703), (12, 704), (12, 706);

-- =============================================
-- 六、岗位角色关联
-- =============================================

INSERT INTO sys_post_role (post_id, role_id) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4),
(5, 5),
(6, 6),
(7, 7),
(8, 8),
(9, 9),
(10, 10),
(11, 11),
(12, 12);

-- =============================================
-- 七、默认管理员账号
-- =============================================

INSERT INTO sys_user (id, user_name, password, real_name, user_code, gender, phone, email, dept_id, dept_name, post_id, post_name, entry_date, work_status, user_type, status, need_change_pwd, password_strength) VALUES
(1, 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.qO.1BoWBPfGKWe', '超级管理员', 'EMP001', 1, '13800138000', 'admin@example.com', 1, '总公司', 1, '超级管理员', CURDATE(), 1, 1, 1, 0, 3);

INSERT INTO sys_user_role (user_id, role_id) VALUES (1, 1);

INSERT INTO sys_user_profile (user_id) VALUES (1);

-- =============================================
-- 八、示例项目数据
-- =============================================

INSERT INTO project (id, project_name, project_code, client_name, client_contact, client_phone, project_type, project_status, start_date, ext_fields) VALUES
(1, '某银行信用卡催收项目', 'PRJ2024001', '某银行', '张经理', '13900139000', '信用卡', 1, CURDATE(), 
'{"fields": [{"field": "card_no", "label": "卡号", "type": "text"}, {"field": "card_type", "label": "卡类型", "type": "select", "options": ["金卡", "普卡", "白金卡"]}]}'),
(2, '某消费金融贷款催收项目', 'PRJ2024002', '某消费金融公司', '李经理', '13900139001', '消费贷', 1, CURDATE(),
'{"fields": [{"field": "loan_no", "label": "贷款编号", "type": "text"}, {"field": "loan_term", "label": "贷款期限", "type": "number"}]}');

-- =============================================
-- 九、示例公告数据
-- =============================================

INSERT INTO notice (notice_title, notice_content, notice_type, status, is_top, publish_time, created_by) VALUES
('系统上线公告', '案件管理系统已正式上线，请各位同事及时登录使用。如有问题请联系管理员。', 1, 1, 1, NOW(), 1),
('操作规范通知', '请各位催收同事按照规范流程进行案件跟进，确保数据录入准确完整。', 2, 1, 0, NOW(), 1);
