SET NAMES utf8mb4;

DROP TABLE IF EXISTS sys_role_menu;
DROP TABLE IF EXISTS sys_user_history;

TRUNCATE TABLE sys_menu;

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(1, 0, '工作台', 'dashboard', 2, '/dashboard', 'views/dashboard/index.vue', 'HomeFilled', 1, 1),
(2, 0, '案件管理', 'case', 2, '/case', 'views/collection/case/index.vue', 'Folder', 2, 1),
(3, 0, '催收管理', 'collection', 1, '/collection', '', 'Phone', 3, 1),
(4, 0, '诉讼管理', 'lawsuit', 1, '/lawsuit', '', 'Stamp', 4, 1),
(5, 0, '文书管理', 'document', 1, '/document', '', 'Tickets', 5, 1),
(6, 0, '项目管理', 'project', 2, '/project', 'views/collection/project/index.vue', 'DataBoard', 6, 1),
(7, 0, '财务管理', 'finance', 1, '/finance', '', 'Money', 7, 1),
(8, 0, '工作流', 'workflow', 1, '/workflow', '', 'Bell', 8, 1),
(9, 0, '系统管理', 'system', 1, '/system', '', 'Setting', 9, 1);

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(31, 3, '我的案件', 'my-case', 2, '/collection/my-case', 'views/collection/my-case/index.vue', 'Document', 1, 1),
(32, 3, '跟进管理', 'follow', 2, '/collection/follow', 'views/collection/follow/index.vue', 'ChatDotRound', 2, 1),
(33, 3, '外访管理', 'visit', 2, '/collection/visit', 'views/collection/visit/index.vue', 'Location', 3, 1),
(34, 3, '案件导入', 'import', 2, '/collection/import', 'views/collection/import/index.vue', 'Upload', 4, 1),
(35, 3, '案件导出', 'export', 2, '/collection/export', 'views/collection/export/index.vue', 'Download', 5, 1),
(36, 3, '提成管理', 'commission', 2, '/finance/commission', 'views/finance/commission/index.vue', 'Money', 6, 1);

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(41, 4, '起诉公海', 'lawsuit-pool', 2, '/lawsuit/pool', 'views/lawsuit/pool.vue', 'FolderOpened', 1, 1),
(42, 4, '诉讼案件', 'lawsuit-case', 2, '/lawsuit/case', 'views/lawsuit/index.vue', 'Document', 2, 1);

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(51, 5, '文书模板', 'doc-template', 2, '/document/template', 'views/document/template.vue', 'DocumentCopy', 1, 1),
(52, 5, '文书记录', 'doc-record', 2, '/document/record', 'views/document/record.vue', 'List', 2, 1);

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(71, 7, '回款登记', 'payment', 2, '/finance/payment', 'views/collection/payment/index.vue', 'Money', 1, 1),
(72, 7, '回款记录', 'repayment', 2, '/finance/repayment', 'views/collection/repayment/index.vue', 'List', 2, 1),
(73, 7, '财务报表', 'finance-report', 2, '/finance/report', 'views/finance/report/index.vue', 'DataAnalysis', 3, 1);

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(81, 8, '我的待办', 'todo', 2, '/workflow/todo', 'views/workflow/todo.vue', 'Document', 1, 1),
(82, 8, '工单管理', 'order', 2, '/workflow/order', 'views/workflow/order.vue', 'Files', 2, 1);

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(91, 9, '组织架构', 'org', 2, '/system/org', 'views/system/org-manage/index.vue', 'OfficeBuilding', 1, 1),
(92, 9, '字典管理', 'dict', 2, '/system/dict', 'views/system/dict/index.vue', 'Notebook', 2, 1),
(93, 9, '操作日志', 'log', 2, '/system/log/operation', 'views/system/log/operation.vue', 'List', 3, 1),
(94, 9, '消息通知', 'notification', 2, '/system/notification', 'views/system/notification/index.vue', 'Bell', 4, 1),
(95, 9, '定时任务', 'scheduler', 2, '/system/scheduler', 'views/system/scheduler/index.vue', 'Calendar', 5, 1),
(96, 9, '缓存管理', 'cache', 2, '/system/cache', 'views/system/cache/index.vue', 'PieChart', 6, 1);

INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, permission, sort, status) VALUES
(201, 2, '查看', 'case:view', 3, '', 'case:view', 1, 1),
(202, 2, '新增', 'case:add', 3, '', 'case:add', 2, 1),
(203, 2, '编辑', 'case:edit', 3, '', 'case:edit', 3, 1),
(204, 2, '删除', 'case:delete', 3, '', 'case:delete', 4, 1),
(205, 2, '分配', 'case:assign', 3, '', 'case:assign', 5, 1),
(301, 91, '查看', 'user:view', 3, '', 'user:view', 1, 1),
(302, 91, '新增', 'user:add', 3, '', 'user:add', 2, 1),
(303, 91, '编辑', 'user:edit', 3, '', 'user:edit', 3, 1),
(304, 91, '删除', 'user:delete', 3, '', 'user:delete', 4, 1);

CREATE TABLE IF NOT EXISTS sys_role_menu (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    role_id BIGINT NOT NULL,
    menu_id BIGINT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_role_menu (role_id, menu_id),
    INDEX idx_role_id (role_id),
    INDEX idx_menu_id (menu_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO sys_role_menu (role_id, menu_id) SELECT 1, id FROM sys_menu;

CREATE TABLE IF NOT EXISTS sys_user_history (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    field_name VARCHAR(50) NOT NULL,
    old_value VARCHAR(500) DEFAULT '',
    new_value VARCHAR(500) DEFAULT '',
    operator_id BIGINT,
    operator_name VARCHAR(50) DEFAULT '',
    remark VARCHAR(500) DEFAULT '',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
