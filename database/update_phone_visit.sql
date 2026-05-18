USE case_management;

INSERT INTO sys_post (id, post_code, post_name, post_category, dept_id, post_level, sort, status) VALUES
(5, 'phone_visit_collector', '电催+外访', '业务', 2, 3, 3, 1)
ON DUPLICATE KEY UPDATE post_name = '电催+外访';

INSERT INTO sys_role (id, role_name, role_code, role_type, data_scope, status, remark) VALUES
(5, '电催+外访', 'phone_visit_collector', 2, 1, 1, '电催和外访业务权限')
ON DUPLICATE KEY UPDATE role_name = '电催+外访', remark = '电催和外访业务权限';

INSERT INTO sys_post_role (post_id, role_id) VALUES (5, 5)
ON DUPLICATE KEY UPDATE role_id = 5;

INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(5, 1), (5, 101),
(5, 3), (5, 301), (5, 302), (5, 303), (5, 304), (5, 305), (5, 30101), (5, 30301), (5, 30401)
ON DUPLICATE KEY UPDATE role_id = role_id;
