-- 添加用户负责区域字段
-- 执行时间: 2024-01-XX
-- 说明: 为用户表添加省市区字段，用于分案时自动匹配案件区域

ALTER TABLE sys_user ADD COLUMN province VARCHAR(50) DEFAULT '' COMMENT '负责省份';
ALTER TABLE sys_user ADD COLUMN city VARCHAR(50) DEFAULT '' COMMENT '负责城市';
ALTER TABLE sys_user ADD COLUMN district VARCHAR(50) DEFAULT '' COMMENT '负责区县';
