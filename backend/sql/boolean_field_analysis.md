# 数据库布尔字段分析与修改方案

## 一、字段分类分析

### 1. 纯布尔字段（建议修改为BOOLEAN）
这些字段只使用0和1两个值，表示是/否逻辑：

| 表名 | 字段名 | 当前类型 | 含义 | 建议 |
|------|--------|----------|------|------|
| case_address | is_valid | tinyint | 是否有效 | BOOLEAN |
| case_contact | is_primary | tinyint | 是否主要联系人 | BOOLEAN |
| case_no_rule | is_default | tinyint | 是否默认规则 | BOOLEAN |
| import_field_config | is_required | tinyint | 是否必填 | BOOLEAN |
| import_template | is_global | tinyint | 是否全局模板 | BOOLEAN |
| lawsuit_fee_detail | sync_to_debt | tinyint | 是否同步到欠款 | BOOLEAN |
| location_report | is_charging | int | 是否充电 | BOOLEAN |
| notice | is_top | tinyint | 是否置顶 | BOOLEAN |
| notification | is_read | smallint | 是否已读 | BOOLEAN |
| project_no_rule | is_default | tinyint | 是否默认 | BOOLEAN |
| project_template | is_default | tinyint | 是否默认模板 | BOOLEAN |
| sys_dict_data | is_default | tinyint | 是否默认 | BOOLEAN |
| sys_menu | visible | tinyint | 是否显示 | BOOLEAN |
| sys_menu | is_frame | tinyint | 是否外链 | BOOLEAN |
| sys_menu | is_cache | tinyint | 是否缓存 | BOOLEAN |
| sys_user | need_change_pwd | tinyint | 是否需要修改密码 | BOOLEAN |
| sys_wechat_bind | status | tinyint | 绑定状态 | BOOLEAN |
| visit_evidence | is_synced | int | 是否已同步 | BOOLEAN |
| visit_collection_record | is_offline | int | 是否离线 | BOOLEAN |

### 2. 删除标记字段（建议保持TINYINT）
这些字段使用0/1表示正常/删除状态，是标准软删除模式：

| 表名 | 字段名 | 含义 |
|------|--------|------|
| case_pool | del_flag | 删除标记 |
| import_template | del_flag | 删除标记 |
| lawsuit_case | del_flag | 删除标志 |
| lawsuit_pool | del_flag | 删除标记 |
| project | del_flag | 删除标记 |
| sys_dept | del_flag | 删除标记 |
| sys_role | del_flag | 删除标记 |
| sys_user | del_flag | 删除标记 |

### 3. 状态字段（建议保持原类型）
这些字段虽然有0/1值，但可能有更多状态值，不应改为布尔：

| 表名 | 字段名 | 状态值说明 |
|------|--------|-----------|
| case_pool | case_status | 0待分配 1进行中 2已结案 3已关闭 |
| case_pool | lawsuit_status | 诉讼状态（多值） |
| lawsuit_case | lawsuit_status | 0待立案 1已立案 2审理中... |
| lawsuit_case | execution_status | 执行状态（多值） |
| work_order | status | 0待处理 1已完成 2已驳回 |
| expense_apply | apply_status | 0待审批 1已通过 2已驳回 3已支付 |
| payment_record | verify_status | 0待审核 1已通过 2已驳回 |

### 4. 启用/禁用状态字段（可考虑改为BOOLEAN）
这些字段只有启用/禁用两种状态：

| 表名 | 字段名 | 含义 |
|------|--------|------|
| app_config | status | 状态 |
| case_no_rule | status | 0禁用 1启用 |
| doc_template | status | 状态 |
| import_field_config | status | 0禁用 1启用 |
| import_template | status | 1启用 0禁用 |
| project | status | 1正常 0禁用 |
| sys_dept | status | 1正常 0禁用 |
| sys_dict_data | status | 0禁用 1启用 |
| sys_dict_type | status | 0禁用 1启用 |
| sys_menu | status | 0禁用 1启用 |
| sys_post | status | 0禁用 1启用 |
| sys_role | status | 1正常 0禁用 |
| sys_user | status | 1正常 0禁用 |

## 二、修改方案

### 方案说明
由于MySQL中BOOLEAN类型实际上是TINYINT(1)的别名，存储方式完全相同，因此：

1. **不建议修改数据库字段类型**，原因：
   - BOOLEAN在MySQL底层仍是TINYINT(1)
   - 修改类型不会节省存储空间
   - 可能导致现有代码兼容性问题

2. **建议修改应用程序代码**：
   - 在Python模型中使用Boolean类型
   - 在前端使用布尔值处理
   - 保持数据库字段不变，仅修改应用层处理方式

### 推荐方案：应用层布尔化处理

#### 后端修改
在SQLAlchemy模型中使用property将0/1转换为布尔值：

```python
class CaseContact(Base):
    is_primary = Column(TINYINT, default=0)
    
    @property
    def is_primary_bool(self):
        return bool(self.is_primary)
    
    @is_primary_bool.setter
    def is_primary_bool(self, value):
        self.is_primary = 1 if value else 0
```

#### 前端修改
在显示和处理时转换为布尔值：

```javascript
// 显示时转换
const isPrimary = row.isPrimary === 1

// 提交时转换
formData.isPrimary = formData.isPrimaryBool ? 1 : 0
```

## 三、字段映射表

### 布尔字段映射（0=false, 1=true）

```javascript
const BOOLEAN_FIELDS = {
  // 案件相关
  'case_address': ['is_valid'],
  'case_contact': ['is_primary'],
  'case_no_rule': ['is_default'],
  
  // 导入相关
  'import_field_config': ['is_required'],
  'import_template': ['is_global'],
  
  // 诉讼相关
  'lawsuit_fee_detail': ['sync_to_debt'],
  
  // 通知相关
  'notice': ['is_top'],
  'notification': ['is_read'],
  
  // 项目相关
  'project_no_rule': ['is_default'],
  'project_template': ['is_default'],
  
  // 系统相关
  'sys_dict_data': ['is_default'],
  'sys_menu': ['visible', 'is_frame', 'is_cache'],
  'sys_user': ['need_change_pwd'],
  'sys_wechat_bind': ['status'],
  
  // 外访相关
  'visit_evidence': ['is_synced'],
  'visit_collection_record': ['is_offline'],
  'location_report': ['is_charging']
}
```

### 删除标记字段映射（0=正常, 1=已删除）

```javascript
const DEL_FLAG_FIELDS = ['del_flag']
```

### 状态字段映射（启用/禁用）

```javascript
const STATUS_FIELDS = {
  'case_no_rule': 'status',
  'doc_template': 'status',
  'import_field_config': 'status',
  'import_template': 'status',
  'project': 'status',
  'sys_dept': 'status',
  'sys_dict_data': 'status',
  'sys_dict_type': 'status',
  'sys_menu': 'status',
  'sys_post': 'status',
  'sys_role': 'status',
  'sys_user': 'status'
}
```

## 四、实施建议

### 不修改数据库的原因
1. MySQL的BOOLEAN就是TINYINT(1)，无实际区别
2. 修改类型需要迁移数据，风险较大
3. 现有代码大量使用0/1，修改成本高
4. 0/1模式在数据库层面更灵活，可扩展为多状态

### 建议优化方向
1. **统一命名规范**：布尔字段统一使用`is_`前缀
2. **添加字段注释**：明确说明0/1的含义
3. **前端封装工具函数**：统一处理布尔值转换
4. **API文档说明**：在接口文档中标注布尔字段

## 五、结论

**不建议修改数据库字段类型**，原因如下：

1. MySQL的BOOLEAN类型没有实际优势
2. 现有系统运行稳定，修改风险大于收益
3. 可通过应用层代码优化来改善开发体验
4. 保持数据库兼容性，便于后续扩展

建议采用**应用层布尔化处理方案**，在不修改数据库的情况下，通过代码层面的封装来提供布尔值的语义支持。
