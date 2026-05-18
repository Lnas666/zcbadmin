-- =============================================
-- 数据库索引优化脚本
-- 创建时间: 2026-04-21
-- 说明: 为提升查询性能添加的索引
-- =============================================

USE case_management;

-- =============================================
-- 一、案件池表索引优化
-- =============================================

-- 处理人索引（用于"我的案件"查询）
ALTER TABLE case_pool ADD INDEX idx_current_handler (current_handler_id);

-- 外访处理人索引
ALTER TABLE case_pool ADD INDEX idx_visit_handler (visit_handler_id);

-- 项目索引（用于按项目筛选）
ALTER TABLE case_pool ADD INDEX idx_project (project_id);

-- 案件状态索引（用于状态筛选）
ALTER TABLE case_pool ADD INDEX idx_case_status (case_status);

-- 案件阶段索引
ALTER TABLE case_pool ADD INDEX idx_case_stage (case_stage);

-- 逾期天数索引（用于逾期筛选）
ALTER TABLE case_pool ADD INDEX idx_overdue_days (overdue_days);

-- 债务人姓名索引（用于搜索）
ALTER TABLE case_pool ADD INDEX idx_debtor_name (debtor_name);

-- 债务人电话索引（用于搜索）
ALTER TABLE case_pool ADD INDEX idx_debtor_phone (debtor_phone(100));

-- 创建时间索引（用于排序）
ALTER TABLE case_pool ADD INDEX idx_created_at (created_at);

-- 最后跟进时间索引
ALTER TABLE case_pool ADD INDEX idx_last_follow_time (last_follow_time);

-- 案件编号索引（唯一索引已存在，添加普通索引用于LIKE查询）
ALTER TABLE case_pool ADD INDEX idx_case_no (case_no);

-- 债务人ID索引
ALTER TABLE case_pool ADD INDEX idx_debtor_id (debtor_id);

-- 起诉状态索引
ALTER TABLE case_pool ADD INDEX idx_lawsuit_status (lawsuit_status);

-- 案件分类索引
ALTER TABLE case_pool ADD INDEX idx_case_category (case_category);

-- 案件区域索引
ALTER TABLE case_pool ADD INDEX idx_case_area (case_area);

-- =============================================
-- 二、催收记录表索引优化
-- =============================================

-- 案件ID索引（用于查询某案件的跟进记录）
ALTER TABLE collection_record ADD INDEX idx_case_id (case_id);

-- 处理人索引（用于查询某人的跟进记录）
ALTER TABLE collection_record ADD INDEX idx_handler_id (handler_id);

-- 跟进类型索引
ALTER TABLE collection_record ADD INDEX idx_follow_type (follow_type);

-- 跟进结果索引
ALTER TABLE collection_record ADD INDEX idx_follow_result (follow_result);

-- 创建时间索引（用于排序和日期范围查询）
ALTER TABLE collection_record ADD INDEX idx_created_at (created_at);

-- 案件编号索引
ALTER TABLE collection_record ADD INDEX idx_case_no (case_no);

-- 下次跟进时间索引（用于提醒查询）
ALTER TABLE collection_record ADD INDEX idx_next_follow_time (next_follow_time);

-- =============================================
-- 三、还款记录表索引优化
-- =============================================

-- 案件ID索引
ALTER TABLE payment_record ADD INDEX idx_case_id (case_id);

-- 回款人索引
ALTER TABLE payment_record ADD INDEX idx_collector_id (collector_id);

-- 审核状态索引
ALTER TABLE payment_record ADD INDEX idx_verify_status (verify_status);

-- 回款日期索引
ALTER TABLE payment_record ADD INDEX idx_payment_date (payment_date);

-- 创建时间索引
ALTER TABLE payment_record ADD INDEX idx_created_at (created_at);

-- 案件编号索引
ALTER TABLE payment_record ADD INDEX idx_case_no (case_no);

-- 回款类型索引
ALTER TABLE payment_record ADD INDEX idx_payment_type (payment_type);

-- 回款方式索引
ALTER TABLE payment_record ADD INDEX idx_payment_method (payment_method);

-- =============================================
-- 四、项目表索引优化
-- =============================================

-- 项目经理索引
ALTER TABLE project ADD INDEX idx_manager_id (manager_id);

-- 项目状态索引
ALTER TABLE project ADD INDEX idx_project_status (project_status);

-- 项目类型索引
ALTER TABLE project ADD INDEX idx_project_type (project_type);

-- 创建时间索引
ALTER TABLE project ADD INDEX idx_created_at (created_at);

-- =============================================
-- 五、债务人主表索引优化
-- =============================================

-- 债务人姓名索引
ALTER TABLE debtor_master ADD INDEX idx_debtor_name (debtor_name);

-- 债务人身份证号索引
ALTER TABLE debtor_master ADD INDEX idx_debtor_id_card (debtor_id_card);

-- 风险等级索引
ALTER TABLE debtor_master ADD INDEX idx_risk_level (risk_level);

-- =============================================
-- 六、案件联系人表索引优化
-- =============================================

-- 案件ID索引
ALTER TABLE case_contact ADD INDEX idx_case_id (case_id);

-- 联系人姓名索引
ALTER TABLE case_contact ADD INDEX idx_contact_name (contact_name);

-- 联系人电话索引
ALTER TABLE case_contact ADD INDEX idx_contact_phone (contact_phone);

-- =============================================
-- 七、案件地址表索引优化
-- =============================================

-- 案件ID索引
ALTER TABLE case_address ADD INDEX idx_case_id (case_id);

-- =============================================
-- 八、案件日志表索引优化
-- =============================================

-- 案件ID索引
ALTER TABLE case_log ADD INDEX idx_case_id (case_id);

-- 操作人索引
ALTER TABLE case_log ADD INDEX idx_operator_id (operator_id);

-- 操作时间索引
ALTER TABLE case_log ADD INDEX idx_created_at (created_at);

-- =============================================
-- 九、系统用户表索引优化
-- =============================================

-- 部门索引
ALTER TABLE sys_user ADD INDEX idx_dept_id (dept_id);

-- 岗位索引
ALTER TABLE sys_user ADD INDEX idx_post_id (post_id);

-- 手机号索引
ALTER TABLE sys_user ADD INDEX idx_phone (phone);

-- 用户名索引（唯一索引已存在）
ALTER TABLE sys_user ADD INDEX idx_user_name (user_name);

-- =============================================
-- 十、组合索引优化（针对常用查询）
-- =============================================

-- 案件池：处理人+状态组合索引（我的案件查询）
ALTER TABLE case_pool ADD INDEX idx_handler_status (current_handler_id, case_status);

-- 案件池：项目+状态组合索引
ALTER TABLE case_pool ADD INDEX idx_project_status (project_id, case_status);

-- 催收记录：案件+时间组合索引
ALTER TABLE collection_record ADD INDEX idx_case_time (case_id, created_at);

-- 还款记录：案件+审核状态组合索引
ALTER TABLE payment_record ADD INDEX idx_case_verify (case_id, verify_status);

-- 还款记录：日期+审核状态组合索引
ALTER TABLE payment_record ADD INDEX idx_date_verify (payment_date, verify_status);

-- =============================================
-- 完成提示
-- =============================================
SELECT '索引优化完成！' AS message;
