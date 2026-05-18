-- 添加权限管理菜单
-- 执行时间: 2024-01-XX
-- 说明: 在系统管理下添加权限管理菜单，修改组织架构为人员架构

-- 修改组织架构为人员架构
UPDATE sys_menu SET menu_name = '人员架构' WHERE id = 91;

-- 添加权限管理菜单 (在人员架构后面)
INSERT INTO sys_menu (id, parent_id, menu_name, menu_code, menu_type, path, component, icon, sort, status) VALUES
(97, 9, '权限管理', 'role', 2, '/system/role', 'views/system/role/index.vue', 'Key', 2, 1);

-- 给超级管理员角色分配权限管理菜单权限
INSERT IGNORE INTO sys_role_menu (role_id, menu_id) VALUES (1, 97);
