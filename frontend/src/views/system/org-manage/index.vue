<template>
  <div class="org-manage">
    <el-tabs v-model="activeTab" type="border-card" class="main-tabs">
      <el-tab-pane name="staff" label="人员架构">
        <el-row :gutter="16">
          <el-col :span="6">
            <el-card class="tree-card" shadow="never">
              <template #header>
                <div class="card-header">
                  <span class="header-title">
                    <el-icon><OfficeBuilding /></el-icon>
                    部门架构
                  </span>
                  <el-button type="primary" size="small" @click="handleAddDept(null)">
                    <el-icon><Plus /></el-icon>
                  </el-button>
                </div>
              </template>
              
              <el-input v-model="filterText" placeholder="搜索部门" clearable class="search-input">
                <template #prefix><el-icon><Search /></el-icon></template>
              </el-input>
              
              <el-scrollbar class="tree-scrollbar">
                <el-tree
                  ref="treeRef"
                  :data="treeData"
                  :props="treeProps"
                  :filter-node-method="filterNode"
                  node-key="key"
                  highlight-current
                  :expand-on-click-node="false"
                  :default-expand-all="true"
                  draggable
                  :allow-drop="allowDrop"
                  :allow-drag="allowDrag"
                  @node-click="handleNodeClick"
                  @node-drop="handleNodeDrop">
                  <template #default="{ node, data }">
                    <div class="tree-node">
                      <div class="node-content">
                        <el-icon class="node-icon dept"><Folder /></el-icon>
                        <span class="node-label">{{ node.label }}</span>
                      </div>
                      <div class="node-actions" @click.stop>
                        <el-dropdown trigger="click" placement="bottom-end">
                          <el-button type="primary" link size="small" class="action-btn">
                            <el-icon><MoreFilled /></el-icon>
                          </el-button>
                          <template #dropdown>
                            <el-dropdown-menu>
                              <el-dropdown-item @click="handleAddDept(data)"><el-icon><FolderAdd /></el-icon>新增子部门</el-dropdown-item>
                              <el-dropdown-item @click="handleAddUser(data)"><el-icon><UserFilled /></el-icon>新增员工</el-dropdown-item>
                              <el-dropdown-item divided @click="handleEditDept(data)"><el-icon><Edit /></el-icon>编辑部门</el-dropdown-item>
                              <el-dropdown-item @click="handleDeleteDept(data)"><el-icon><Delete /></el-icon>删除部门</el-dropdown-item>
                            </el-dropdown-menu>
                          </template>
                        </el-dropdown>
                      </div>
                    </div>
                  </template>
                </el-tree>
              </el-scrollbar>
            </el-card>
          </el-col>
          
          <el-col :span="18">
            <el-card class="detail-card" shadow="never">
              <div v-if="!currentNode" class="empty-container">
                <el-empty description="请在左侧选择部门查看详情">
                  <template #image><el-icon :size="80" color="#c0c4cc"><OfficeBuilding /></el-icon></template>
                </el-empty>
              </div>
              
              <template v-else>
                <div class="dept-detail">
                  <div class="detail-header">
                    <div class="header-info">
                      <el-icon class="header-icon"><Folder /></el-icon>
                      <div class="header-text">
                        <h3>{{ currentNode.deptName }}</h3>
                        <span class="header-desc">部门编码：{{ currentNode.deptCode || '-' }}</span>
                      </div>
                    </div>
                    <div class="header-actions">
                      <el-button type="primary" @click="handleAddUser(currentNode)"><el-icon><Plus /></el-icon>新增员工</el-button>
                      <el-button @click="handleEditDept(currentNode)"><el-icon><Edit /></el-icon>编辑</el-button>
                    </div>
                  </div>
                  
                  <div class="info-cards">
                    <div class="info-card"><div class="info-label">负责人</div><div class="info-value">{{ currentNode.leaderName || '未设置' }}</div></div>
                    <div class="info-card"><div class="info-label">联系电话</div><div class="info-value">{{ currentNode.phone || '-' }}</div></div>
                    <div class="info-card"><div class="info-label">邮箱</div><div class="info-value">{{ currentNode.email || '-' }}</div></div>
                    <div class="info-card"><div class="info-label">状态</div><div class="info-value"><el-tag :type="currentNode.status === 1 ? 'success' : 'danger'" size="small">{{ currentNode.status === 1 ? '正常' : '停用' }}</el-tag></div></div>
                  </div>
                  
                  <div class="section-header">
                    <span class="section-title"><el-icon><UserFilled /></el-icon>部门员工</span>
                    <div class="section-actions">
                      <span class="section-count">共 {{ deptUsers.length }} 人</span>
                      <el-input v-model="userSearchKeyword" placeholder="搜索员工" clearable style="width: 150px; margin-left: 10px;" size="small">
                        <template #prefix><el-icon><Search /></el-icon></template>
                      </el-input>
                      <el-select v-model="userStatusFilter" placeholder="状态" clearable style="width: 100px; margin-left: 10px;" size="small">
                        <el-option label="全部" value="" />
                        <el-option label="在职" :value="1" />
                        <el-option label="离职" :value="0" />
                      </el-select>
                    </div>
                  </div>
              
              <el-table 
                :data="filteredDeptUsers" 
                v-loading="userLoading" 
                border 
                stripe 
                size="small"
                @selection-change="handleSelectionChange"
              >
                <el-table-column type="selection" width="50" />
                <el-table-column prop="userCode" label="工号" width="100" />
                <el-table-column prop="realName" label="姓名" width="100">
                  <template #default="{ row }">
                    <span class="user-name-link" @click="handleViewUserDetail(row)">{{ row.realName }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="phone" label="手机号" width="130" />
                <el-table-column label="负责区域" min-width="150" show-overflow-tooltip>
                  <template #default="{ row }">
                    <span>{{ formatArea(row.province, row.city, row.district) }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="status" label="状态" width="80" align="center">
                  <template #default="{ row }">
                    <el-switch 
                      v-model="row.status" 
                      :active-value="1" 
                      :inactive-value="0"
                      size="small"
                      @change="handleStatusChange(row)"
                    />
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="200" fixed="right" align="center">
                  <template #default="{ row }">
                    <el-button type="primary" link size="small" @click="handleEditUser(row)">编辑</el-button>
                    <el-button type="warning" link size="small" @click="handleResetPassword(row)">重置密码</el-button>
                    <el-button type="danger" link size="small" @click="handleDeleteUser(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
                </div>
              </template>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>
      
      <el-tab-pane name="role" label="权限管理">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>角色列表</span>
              <el-button type="primary" @click="handleAddRole">
                <el-icon><Plus /></el-icon>
                新增角色
              </el-button>
            </div>
          </template>
          
          <div v-loading="roleLoading" class="role-list">
            <div v-for="group in groupedRoles" :key="group.deptId" class="dept-group">
              <div class="dept-group-header">
                <el-icon><OfficeBuilding /></el-icon>
                <span>{{ group.deptName }}</span>
                <el-tag size="small" type="info">{{ group.roles.length }}个角色</el-tag>
              </div>
              
              <div class="role-cards">
                <div 
                  v-for="role in group.roles" 
                  :key="role.id" 
                  class="role-card"
                  @click="handlePermission(role)">
                  <div class="role-icon">
                    <el-icon :size="28"><Avatar /></el-icon>
                  </div>
                  <div class="role-info">
                    <div class="role-name">{{ role.roleName }}</div>
                    <div class="role-code">{{ role.roleCode }}</div>
                  </div>
                  <div class="role-status">
                    <el-tag :type="role.status === 1 ? 'success' : 'danger'" size="small">
                      {{ role.status === 1 ? '正常' : '停用' }}
                    </el-tag>
                  </div>
                  <div class="role-actions" @click.stop>
                    <el-button type="primary" link size="small" @click="handleEditRole(role, group.deptId)">编辑</el-button>
                    <el-button type="danger" link size="small" @click="handleDeleteRole(role)" :disabled="role.roleCode === 'admin'">删除</el-button>
                  </div>
                </div>
              </div>
            </div>
            
            <el-empty v-if="!groupedRoles.length" description="暂无角色数据" />
          </div>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="deptDialogVisible" :title="deptDialogTitle" width="520px" destroy-on-close>
      <el-form ref="deptFormRef" :model="deptForm" :rules="deptRules" label-width="100px">
        <el-form-item label="上级部门">
          <el-tree-select v-model="deptForm.parentId" :data="deptTreeSelectData" :props="{ label: 'deptName', value: 'id', children: 'children' }" placeholder="请选择上级部门" check-strictly clearable style="width: 100%" />
        </el-form-item>
        <el-form-item label="部门名称" prop="deptName">
          <el-input v-model="deptForm.deptName" placeholder="请输入部门名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="负责人">
          <el-select v-model="deptForm.leaderId" placeholder="请选择负责人" filterable clearable style="width: 100%">
            <el-option v-for="u in userList" :key="u.id" :label="u.realName" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话"><el-input v-model="deptForm.phone" placeholder="请输入联系电话" maxlength="20" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="deptForm.email" placeholder="请输入邮箱" maxlength="100" /></el-form-item>
        <el-row :gutter="20">
          <el-col :span="12"><el-form-item label="排序"><el-input-number v-model="deptForm.sort" :min="0" :max="999" style="width: 100%" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="状态"><el-radio-group v-model="deptForm.status"><el-radio :value="1">正常</el-radio><el-radio :value="0">停用</el-radio></el-radio-group></el-form-item></el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="deptDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitDept" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="roleDialogVisible" :title="roleDialogTitle" width="650px" destroy-on-close>
      <el-form ref="roleFormRef" :model="roleForm" :rules="roleRules" label-width="100px">
        <el-form-item label="所属部门"><el-input :value="roleForm.deptName" disabled /></el-form-item>
        <el-form-item label="角色名称" prop="roleName">
          <el-input v-model="roleForm.roleName" placeholder="请输入角色名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="权限字符">
          <el-input v-model="roleForm.roleCode" placeholder="自动生成" disabled />
          <div class="form-tip">权限字符根据部门编码自动生成</div>
        </el-form-item>
        <el-form-item label="菜单权限">
          <div class="perm-actions-inline">
            <el-button size="small" @click="handleTreeAction(roleMenuTreeRef, 'expand')">展开</el-button>
            <el-button size="small" @click="handleTreeAction(roleMenuTreeRef, 'collapse')">收起</el-button>
            <el-button size="small" @click="handleTreeAction(roleMenuTreeRef, 'checkAll')">全选</el-button>
            <el-button size="small" @click="handleTreeAction(roleMenuTreeRef, 'uncheckAll')">取消</el-button>
          </div>
          <el-scrollbar class="role-perm-scrollbar">
            <el-tree ref="roleMenuTreeRef" :data="menuTree" :props="{ label: 'menuName', children: 'children' }" show-checkbox node-key="id" :default-checked-keys="roleForm.menuIds" :default-expand-all="false" :check-strictly="false">
              <template #default="{ data }">
                <span class="menu-node">
                  <el-icon v-if="!data.children || data.children.length === 0"><Document /></el-icon>
                  <span>{{ data.menuName }}</span>
                  <el-tag v-if="data.permission" size="small" type="info" effect="plain">{{ data.permission }}</el-tag>
                </span>
              </template>
            </el-tree>
          </el-scrollbar>
        </el-form-item>
        <el-form-item label="状态"><el-radio-group v-model="roleForm.status"><el-radio :value="1">正常</el-radio><el-radio :value="0">停用</el-radio></el-radio-group></el-form-item>
        <el-form-item label="备注"><el-input v-model="roleForm.remark" type="textarea" :rows="3" placeholder="请输入备注" maxlength="200" show-word-limit /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitRole" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="userDialogVisible" :title="userDialogTitle" width="640px" destroy-on-close>
      <el-form ref="userFormRef" :model="userForm" :rules="userRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12"><el-form-item label="登录账号" prop="userName"><el-input v-model="userForm.userName" placeholder="请输入登录账号" maxlength="50" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="员工姓名" prop="realName"><el-input v-model="userForm.realName" placeholder="请输入员工姓名" maxlength="50" /></el-form-item></el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="所属部门">
              <el-tree-select v-model="userForm.deptId" :data="deptTreeSelectData" :props="{ label: 'deptName', value: 'id', children: 'children' }" placeholder="请选择部门" check-strictly style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="分配角色">
              <el-select v-model="userForm.roleIds" multiple placeholder="请选择角色" style="width: 100%" collapse-tags collapse-tags-tooltip>
                <el-option v-for="r in roleList" :key="r.id" :label="r.roleName" :value="r.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="负责省份">
              <el-select v-model="userForm.province" placeholder="请选择省份" style="width: 100%" @change="handleProvinceChange">
                <el-option v-for="p in provinces" :key="p.code" :label="p.name" :value="p.name" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="负责城市">
              <el-select v-model="userForm.city" placeholder="请选择城市" style="width: 100%" @change="handleCityChange" :disabled="!userForm.province">
                <el-option v-for="c in cities" :key="c.code" :label="c.name" :value="c.name" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="负责区县">
              <el-select v-model="userForm.district" placeholder="请选择区县" style="width: 100%" :disabled="!userForm.city" clearable>
                <el-option v-for="d in districts" :key="d.code" :label="d.name" :value="d.name" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12"><el-form-item label="手机号码" prop="phone"><el-input v-model="userForm.phone" placeholder="请输入手机号码" maxlength="11" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="员工状态"><el-radio-group v-model="userForm.status"><el-radio :value="1">在职</el-radio><el-radio :value="0">离职</el-radio></el-radio-group></el-form-item></el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12"><el-form-item label="身份证号"><el-input v-model="userForm.idCard" placeholder="请输入身份证号" maxlength="18" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="电子邮箱"><el-input v-model="userForm.email" placeholder="请输入电子邮箱" maxlength="100" /></el-form-item></el-col>
        </el-row>
        <el-form-item label="备注"><el-input v-model="userForm.remark" type="textarea" :rows="2" placeholder="请输入备注" maxlength="200" show-word-limit /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="userDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitUser" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="permDialogVisible" title="分配权限" width="560px" destroy-on-close>
      <div class="perm-header">
        <div class="perm-role-info">
          <el-icon><Avatar /></el-icon>
          <span>{{ currentRole.roleName }}</span>
          <el-tag size="small" type="info">{{ currentRole.roleCode }}</el-tag>
        </div>
        <div class="perm-actions">
          <el-button size="small" @click="handleTreeAction(menuTreeRef, 'expand')">展开全部</el-button>
          <el-button size="small" @click="handleTreeAction(menuTreeRef, 'collapse')">收起全部</el-button>
          <el-button size="small" @click="handleTreeAction(menuTreeRef, 'checkAll')">全选</el-button>
          <el-button size="small" @click="handleTreeAction(menuTreeRef, 'uncheckAll')">取消全选</el-button>
        </div>
      </div>
      <el-scrollbar class="perm-scrollbar">
        <el-tree ref="menuTreeRef" :data="menuTree" :props="{ label: 'menuName', children: 'children' }" show-checkbox node-key="id" :default-checked-keys="checkedMenuIds" :default-expand-all="false" :check-strictly="false">
          <template #default="{ data }">
            <span class="menu-node">
              <el-icon v-if="!data.children || data.children.length === 0"><Document /></el-icon>
              <span>{{ data.menuName }}</span>
              <el-tag v-if="data.permission" size="small" type="info" effect="plain">{{ data.permission }}</el-tag>
            </span>
          </template>
        </el-tree>
      </el-scrollbar>
      <template #footer>
        <el-button @click="permDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitPermission" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="batchRoleDialogVisible" title="批量分配角色" width="500px">
      <div class="batch-info">
        <el-alert :title="`已选择 ${selectedUsers.length} 名员工`" type="info" :closable="false" />
      </div>
      <el-form label-width="100px" style="margin-top: 20px;">
        <el-form-item label="分配角色">
          <el-select v-model="batchRoleIds" multiple placeholder="请选择角色" style="width: 100%" collapse-tags collapse-tags-tooltip>
            <el-option v-for="r in roleList" :key="r.id" :label="r.roleName" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="分配模式">
          <el-radio-group v-model="batchRoleMode">
            <el-radio value="replace">替换原有角色</el-radio>
            <el-radio value="append">追加到原有角色</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="batchRoleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBatchRole" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="batchImportDialogVisible" title="批量导入员工" width="600px">
      <el-alert type="info" :closable="false" style="margin-bottom: 16px;">
        <template #title>
          <div>请按以下格式准备Excel文件：</div>
          <div style="margin-top: 8px; font-size: 12px;">
            登录账号 | 员工姓名 | 手机号码 | 身份证号 | 邮箱
          </div>
        </template>
      </el-alert>
      <el-upload
        ref="importUploadRef"
        :auto-upload="false"
        :limit="1"
        accept=".xlsx,.xls"
        :on-change="handleImportFileChange"
        :on-exceed="handleImportExceed"
        drag
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">只能上传 xlsx/xls 文件</div>
        </template>
      </el-upload>
      <div v-if="importPreview.length > 0" style="margin-top: 16px;">
        <div class="import-preview-title">预览数据（共 {{ importPreview.length }} 条）</div>
        <el-table :data="importPreview.slice(0, 5)" border size="small" max-height="200">
          <el-table-column prop="userName" label="账号" width="100" />
          <el-table-column prop="realName" label="姓名" width="100" />
          <el-table-column prop="phone" label="手机号" width="120" />
          <el-table-column prop="status" label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.valid ? 'success' : 'danger'" size="small">{{ row.valid ? '有效' : '无效' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="message" label="说明" />
        </el-table>
        <div v-if="importPreview.length > 5" style="color: #909399; font-size: 12px; margin-top: 8px;">
          还有 {{ importPreview.length - 5 }} 条数据未显示...
        </div>
      </div>
      <template #footer>
        <el-button @click="batchImportDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBatchImport" :loading="submitLoading" :disabled="importPreview.length === 0">确定导入</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="userDetailDialogVisible" title="员工详情" width="700px">
      <el-descriptions :column="2" border v-if="currentUserDetail">
        <el-descriptions-item label="工号">{{ currentUserDetail.userCode }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ currentUserDetail.realName }}</el-descriptions-item>
        <el-descriptions-item label="登录账号">{{ currentUserDetail.userName }}</el-descriptions-item>
        <el-descriptions-item label="手机号码">{{ currentUserDetail.phone }}</el-descriptions-item>
        <el-descriptions-item label="所属部门">{{ currentUserDetail.deptName }}</el-descriptions-item>
        <el-descriptions-item label="角色">{{ currentUserDetail.roleNames }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ currentUserDetail.idCard || '-' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ currentUserDetail.email || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="currentUserDetail.status === 1 ? 'success' : 'danger'" size="small">{{ currentUserDetail.status === 1 ? '在职' : '离职' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ currentUserDetail.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentUserDetail.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="userDetailDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="handleEditUser(currentUserDetail)">编辑</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="userHistoryDialogVisible" title="变更记录" width="800px">
      <el-table :data="userHistoryList" v-loading="historyLoading" border stripe size="small" max-height="400">
        <el-table-column prop="fieldName" label="字段" width="120" />
        <el-table-column prop="oldValue" label="原值" width="150" show-overflow-tooltip />
        <el-table-column prop="newValue" label="新值" width="150" show-overflow-tooltip />
        <el-table-column prop="operatorName" label="操作人" width="100" />
        <el-table-column prop="createdAt" label="操作时间" width="180" />
        <el-table-column prop="remark" label="备注" show-overflow-tooltip />
      </el-table>
      <el-empty v-if="userHistoryList.length === 0 && !historyLoading" description="暂无变更记录" />
      <template #footer>
        <el-button @click="userHistoryDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="permDialogVisible" title="分配菜单权限" width="600px" destroy-on-close>
      <div class="perm-header">
        <div class="perm-role-info">
          <el-icon class="role-icon"><Avatar /></el-icon>
          <span class="role-name">{{ currentRole.roleName }}</span>
          <el-tag size="small" type="info">{{ currentRole.roleCode }}</el-tag>
        </div>
      </div>
      
      <div class="perm-actions">
        <el-button size="small" @click="handlePermTreeAction('expand')">展开全部</el-button>
        <el-button size="small" @click="handlePermTreeAction('collapse')">收起全部</el-button>
        <el-button size="small" @click="handlePermTreeAction('checkAll')">全选</el-button>
        <el-button size="small" @click="handlePermTreeAction('uncheckAll')">取消全选</el-button>
      </div>
      
      <el-scrollbar class="perm-tree-scrollbar">
        <el-tree
          ref="menuTreeRef"
          :data="menuTree"
          :props="{ label: 'menuName', children: 'children' }"
          show-checkbox
          node-key="id"
          :default-checked-keys="checkedMenuIds"
          :default-expand-all="false">
          <template #default="{ data }">
            <span class="menu-node">
              <el-icon v-if="!data.children || data.children.length === 0"><Document /></el-icon>
              <span>{{ data.menuName }}</span>
              <el-tag v-if="data.permission" size="small" type="info" effect="plain">{{ data.permission }}</el-tag>
            </span>
          </template>
        </el-tree>
      </el-scrollbar>
      
      <template #footer>
        <el-button @click="permDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitPermission" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, OfficeBuilding, UserFilled, Folder, Avatar, MoreFilled, Edit, Delete, Key, FolderAdd, Document, Upload, UploadFilled, CircleCheck, CircleClose } from '@element-plus/icons-vue'
import request from '@/utils/request'
import * as XLSX from 'xlsx'
import log from '@/utils/log'

const activeTab = ref('staff')
const treeRef = ref()
const filterText = ref('')
const treeData = ref([])
const currentNode = ref(null)
const deptUsers = ref([])
const userLoading = ref(false)
const userList = ref([])
const roleList = ref([])
const menuTree = ref([])
const checkedMenuIds = ref([])
const menuTreeRef = ref()
const roleMenuTreeRef = ref()
const submitLoading = ref(false)

const roleLoading = ref(false)
const groupedRoles = ref([])
const permDialogVisible = ref(false)
const currentRole = ref({})

const userSearchKeyword = ref('')
const userStatusFilter = ref('')
const selectedUsers = ref([])

const deptDialogVisible = ref(false)
const deptDialogTitle = ref('新增部门')
const deptFormRef = ref()
const deptForm = reactive({ id: null, parentId: null, deptName: '', leaderId: null, phone: '', email: '', sort: 0, status: 1 })

const roleDialogVisible = ref(false)
const roleDialogTitle = ref('新增角色')
const roleFormRef = ref()
const roleForm = reactive({ id: null, deptId: null, deptName: '', roleName: '', roleCode: '', status: 1, remark: '', menuIds: [] })

const userDialogVisible = ref(false)
const userDialogTitle = ref('新增员工')
const userFormRef = ref()
const userForm = reactive({ id: null, userName: '', realName: '', deptId: null, roleIds: [], province: '', city: '', district: '', phone: '', idCard: '', email: '', status: 1, remark: '' })

const provinces = ref([])
const cities = ref([])
const districts = ref([])

const formatArea = (province, city, district) => {
  if (!province && !city && !district) return '-'
  return [province, city, district].filter(Boolean).join(' ')
}

const handleProvinceChange = () => {
  userForm.city = ''
  userForm.district = ''
  if (userForm.province) {
    const province = provinces.value.find(p => p.name === userForm.province)
    if (province) {
      cities.value = province.children || []
      districts.value = []
    }
  } else {
    cities.value = []
    districts.value = []
  }
}

const handleCityChange = () => {
  userForm.district = ''
  if (userForm.city) {
    const city = cities.value.find(c => c.name === userForm.city)
    if (city) {
      districts.value = city.children || []
    }
  } else {
    districts.value = []
  }
}

const batchRoleDialogVisible = ref(false)
const batchRoleIds = ref([])
const batchRoleMode = ref('replace')

const batchImportDialogVisible = ref(false)
const importUploadRef = ref()
const importPreview = ref([])
const importFileData = ref(null)

const userDetailDialogVisible = ref(false)
const currentUserDetail = ref(null)

const userHistoryDialogVisible = ref(false)
const userHistoryList = ref([])
const historyLoading = ref(false)

const treeProps = { label: 'label', children: 'children' }

const deptRules = { deptName: [{ required: true, message: '请输入部门名称', trigger: 'blur' }] }
const roleRules = { roleName: [{ required: true, message: '请输入角色名称', trigger: 'blur' }] }
const userRules = {
  userName: [{ required: true, message: '请输入登录账号', trigger: 'blur' }],
  realName: [{ required: true, message: '请输入员工姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入手机号码', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ]
}

const deptTreeSelectData = computed(() => [{ id: 0, deptName: '顶级部门', children: buildDeptTree(treeData.value) }])

const filteredDeptUsers = computed(() => {
  let users = deptUsers.value
  if (userSearchKeyword.value) {
    const keyword = userSearchKeyword.value.toLowerCase()
    users = users.filter(u => 
      u.realName?.toLowerCase().includes(keyword) ||
      u.userCode?.toLowerCase().includes(keyword) ||
      u.phone?.includes(keyword)
    )
  }
  if (userStatusFilter.value !== '') {
    users = users.filter(u => u.status === userStatusFilter.value)
  }
  return users
})

const buildDeptTree = (data) => {
  return data.filter(item => item.type === 'dept').map(item => ({
    id: item.id,
    deptName: item.deptName,
    children: item.children ? buildDeptTree(item.children) : []
  }))
}

const getAllMenuIds = (menus) => {
  let ids = []
  menus.forEach(menu => {
    ids.push(menu.id)
    if (menu.children?.length) ids = ids.concat(getAllMenuIds(menu.children))
  })
  return ids
}

const handleTreeAction = (treeRef, action) => {
  if (!treeRef.value) return
  const nodes = treeRef.value.store?.nodesMap || {}
  switch (action) {
    case 'expand': Object.values(nodes).forEach(n => n.expanded = true); break
    case 'collapse': Object.values(nodes).forEach(n => n.expanded = false); break
    case 'checkAll': treeRef.value.setCheckedKeys(getAllMenuIds(menuTree.value)); break
    case 'uncheckAll': treeRef.value.setCheckedKeys([]); break
  }
}

const allowDrag = (draggingNode) => {
  return draggingNode.data.type === 'dept'
}

const allowDrop = (draggingNode, dropNode, type) => {
  if (dropNode.data.type === 'role') return false
  return type !== 'inner' || dropNode.data.type === 'dept'
}

const handleNodeDrop = async (draggingNode, dropNode, dropType) => {
  const dragData = draggingNode.data
  let newParentId = null
  
  if (dropType === 'inner') {
    newParentId = dropNode.data.id
  } else if (dropNode.data.parentId !== undefined) {
    newParentId = dropNode.data.parentId
  }
  
  try {
    await request({ 
      url: `/dept/${dragData.id}/move`, 
      method: 'post', 
      data: { parent_id: newParentId } 
    })
    ElMessage.success('部门移动成功')
    fetchTreeData()
  } catch (e) {
    ElMessage.error('部门移动失败')
    fetchTreeData()
  }
}

watch(filterText, (val) => treeRef.value?.filter(val))

const filterNode = (value, data) => !value || data.label.toLowerCase().includes(value.toLowerCase())

const fetchTreeData = async () => {
  try {
    const deptRes = await request({ url: '/dept/tree', method: 'get' })
    
    if (deptRes.code === 0) {
      const buildTree = (depts) => depts.map(dept => ({
        key: `dept_${dept.id}`,
        id: dept.id,
        type: 'dept',
        label: dept.deptName,
        deptName: dept.deptName,
        deptCode: dept.deptCode,
        leaderId: dept.leaderId,
        leaderName: dept.leaderName,
        phone: dept.phone,
        email: dept.email,
        sort: dept.sort,
        status: dept.status,
        createdAt: dept.createdAt,
        parentId: dept.parentId,
        children: dept.children?.length ? buildTree(dept.children) : []
      }))
      
      treeData.value = buildTree(deptRes.data || [])
    }
  } catch (e) { log.error('获取部门树失败', e) }
}

const fetchUserList = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { perPage: 1000 } })
    if (res.code === 0) userList.value = res.data.items || []
  } catch (e) { log.error('获取用户列表失败', e) }
}

const fetchMenuTree = async () => {
  try {
    const res = await request({ url: '/menu/tree', method: 'get' })
    if (res.code === 0) menuTree.value = res.data || []
  } catch (e) {}
}

const fetchRoleList = async () => {
  try {
    const res = await request({ url: '/role/list', method: 'get', params: { perPage: 1000 } })
    if (res.code === 0) roleList.value = res.data.items || []
  } catch (e) {}
}

const fetchGroupedRoles = async () => {
  roleLoading.value = true
  try {
    const res = await request({ url: '/role/group-by-dept', method: 'get' })
    if (res.code === 0) groupedRoles.value = res.data || []
  } catch (e) {
    log.error('获取角色分组失败', e)
  } finally {
    roleLoading.value = false
  }
}

const handleAddRole = () => {
  roleDialogTitle.value = '新增角色'
  Object.assign(roleForm, { id: null, deptId: null, deptName: '', roleName: '', roleCode: '', status: 1, remark: '', menuIds: [] })
  roleDialogVisible.value = true
}

const handleEditRole = (row, deptId) => {
  roleDialogTitle.value = '编辑角色'
  Object.assign(roleForm, {
    id: row.id,
    deptId: deptId || null,
    deptName: '',
    roleName: row.roleName,
    roleCode: row.roleCode,
    status: row.status,
    remark: row.remark,
    menuIds: []
  })
  roleDialogVisible.value = true
}

const handleSubmitRole = async () => {
  const valid = await roleFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  const submitData = {
    role_name: roleForm.roleName,
    dept_id: roleForm.deptId,
    status: roleForm.status,
    remark: roleForm.remark
  }
  
  try {
    let roleId = roleForm.id
    if (roleForm.id) {
      await request({ url: `/role/${roleForm.id}`, method: 'put', data: submitData })
    } else {
      const res = await request({ url: '/role', method: 'post', data: submitData })
      if (res.code === 0 && res.data?.id) roleId = res.data.id
    }
    
    if (roleId && roleMenuTreeRef.value) {
      await request({ url: `/role/${roleId}/menus`, method: 'post', data: { menuIds: roleMenuTreeRef.value.getCheckedKeys() } })
    }
    
    ElMessage.success(roleForm.id ? '更新成功' : '新增成功')
    roleDialogVisible.value = false
    fetchGroupedRoles()
    fetchRoleList()
  } catch (e) {
    log.error('保存角色失败', e)
  } finally {
    submitLoading.value = false
  }
}

const handleDeleteRole = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该角色吗？', '提示', { type: 'warning' })
    await request({ url: `/role/${row.id}`, method: 'delete' })
    ElMessage.success('删除成功')
    fetchGroupedRoles()
    fetchRoleList()
  } catch (e) {
    log.error('删除角色失败', e)
  }
}

const handlePermission = async (role) => {
  currentRole.value = role
  try {
    const res = await request({ url: `/role/${role.id}/menus`, method: 'get' })
    if (res.code === 0) {
      checkedMenuIds.value = res.data || []
    }
  } catch (e) {}
  permDialogVisible.value = true
}

const submitPermission = async () => {
  submitLoading.value = true
  const menuIds = menuTreeRef.value.getCheckedKeys()
  try {
    await request({
      url: `/role/${currentRole.value.id}/menus`,
      method: 'post',
      data: { menuIds }
    })
    ElMessage.success('分配成功')
    permDialogVisible.value = false
  } catch (e) {
    log.error('分配权限失败', e)
  } finally {
    submitLoading.value = false
  }
}

const handlePermTreeAction = (action) => {
  const tree = menuTreeRef.value
  if (!tree) return
  
  const nodes = tree.store._getAllNodes()
  
  switch (action) {
    case 'expand':
      nodes.forEach(node => node.expand())
      break
    case 'collapse':
      nodes.forEach(node => node.collapse())
      break
    case 'checkAll':
      nodes.forEach(node => {
        if (!node.data.children || node.data.children.length === 0) {
          node.setChecked(true)
        }
      })
      break
    case 'uncheckAll':
      tree.setCheckedKeys([])
      break
  }
}

import areaData from '@/data/area-data.js'

const fetchAreaData = async () => {
  try {
    const res = await request({ url: '/area/tree', method: 'get' })
    if (res.code === 0 && res.data && res.data.length > 0) {
      provinces.value = res.data
    } else {
      provinces.value = areaData
    }
  } catch (e) {
    provinces.value = areaData
  }
}

const handleNodeClick = (data) => {
  currentNode.value = data
  selectedUsers.value = []
  fetchDeptUsers(data.id)
}

const fetchDeptUsers = async (deptId) => {
  userLoading.value = true
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { deptId, perPage: 1000 } })
    if (res.code === 0) deptUsers.value = (res.data.items || []).map(u => ({ ...u, roleNames: u.roles?.map(r => r.roleName).join('、') || '-' }))
  } catch (e) { log.error('获取部门用户失败', e) }
  finally { userLoading.value = false }
}

const handleSelectionChange = (selection) => {
  selectedUsers.value = selection
}

const handleStatusChange = async (row) => {
  try {
    await request({ 
      url: `/user/${row.id}`, 
      method: 'put', 
      data: { status: row.status }
    })
    ElMessage.success(`员工已${row.status === 1 ? '启用' : '停用'}`)
  } catch (e) {
    row.status = row.status === 1 ? 0 : 1
    ElMessage.error('状态更新失败')
  }
}

const handleAddDept = (node) => {
  deptDialogTitle.value = '新增部门'
  Object.assign(deptForm, { id: null, parentId: node?.id || null, deptName: '', leaderId: null, phone: '', email: '', sort: 0, status: 1 })
  deptDialogVisible.value = true
}

const handleEditDept = (node) => {
  deptDialogTitle.value = '编辑部门'
  Object.assign(deptForm, { id: node.id, parentId: node.parentId, deptName: node.deptName, leaderId: node.leaderId, phone: node.phone, email: node.email, sort: node.sort, status: node.status })
  deptDialogVisible.value = true
}

const handleSubmitDept = async () => {
  const valid = await deptFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  const submitData = { parent_id: deptForm.parentId, dept_name: deptForm.deptName, leader_id: deptForm.leaderId, phone: deptForm.phone, email: deptForm.email, sort: deptForm.sort, status: deptForm.status }
  
  try {
    if (deptForm.id) {
      await request({ url: `/dept/${deptForm.id}`, method: 'put', data: submitData })
      ElMessage.success('更新成功')
    } else {
      await request({ url: '/dept', method: 'post', data: submitData })
      ElMessage.success('新增成功')
    }
    deptDialogVisible.value = false
    fetchTreeData()
  } catch (e) { log.error('保存部门失败', e) }
  finally { submitLoading.value = false }
}

const handleDeleteDept = async (node) => {
  if (node.children?.some(c => c.type === 'dept')) {
    ElMessage.warning('存在子部门，不能删除')
    return
  }
  
  try {
    await ElMessageBox.confirm('确定要删除该部门吗？删除后不可恢复', '提示', { type: 'warning' })
    await request({ url: `/dept/${node.id}`, method: 'delete' })
    ElMessage.success('删除成功')
    currentNode.value = null
    fetchTreeData()
  } catch (e) { if (e !== 'cancel') log.error('删除部门失败', e) }
}

const handleAddUser = (node) => {
  userDialogTitle.value = '新增员工'
  Object.assign(userForm, { id: null, userName: '', realName: '', deptId: node.id, roleIds: [], province: '', city: '', district: '', phone: '', idCard: '', email: '', status: 1, remark: '' })
  cities.value = []
  districts.value = []
  userDialogVisible.value = true
}

const handleEditUser = (row) => {
  userDialogTitle.value = '编辑员工'
  Object.assign(userForm, { 
    id: row.id, 
    userName: row.userName, 
    realName: row.realName, 
    deptId: row.deptId, 
    roleIds: row.roles?.map(r => r.id) || [], 
    province: row.province || '', 
    city: row.city || '', 
    district: row.district || '', 
    phone: row.phone, 
    idCard: row.idCard, 
    email: row.email, 
    status: row.status, 
    remark: row.remark 
  })
  if (userForm.province) {
    const province = provinces.value.find(p => p.name === userForm.province)
    if (province) {
      cities.value = province.children || []
      if (userForm.city) {
        const city = cities.value.find(c => c.name === userForm.city)
        if (city) {
          districts.value = city.children || []
        }
      }
    }
  }
  userDialogVisible.value = true
}

const handleSubmitUser = async () => {
  const valid = await userFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  const submitData = { 
    user_name: userForm.userName, 
    real_name: userForm.realName, 
    dept_id: userForm.deptId, 
    role_ids: userForm.roleIds, 
    province: userForm.province, 
    city: userForm.city, 
    district: userForm.district, 
    phone: userForm.phone, 
    id_card: userForm.idCard, 
    email: userForm.email, 
    status: userForm.status, 
    remark: userForm.remark 
  }
  
  try {
    if (userForm.id) {
      await request({ url: `/user/${userForm.id}`, method: 'put', data: submitData })
      ElMessage.success('更新成功')
    } else {
      await request({ url: '/user', method: 'post', data: submitData })
      ElMessage.success('新增成功')
    }
    userDialogVisible.value = false
    fetchTreeData()
    if (currentNode.value) fetchDeptUsers(currentNode.value.id)
    fetchUserList()
  } catch (e) { log.error('保存用户失败', e) }
  finally { submitLoading.value = false }
}

const handleDeleteUser = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该员工吗？删除后不可恢复', '提示', { type: 'warning' })
    await request({ url: `/user/${row.id}`, method: 'delete' })
    ElMessage.success('删除成功')
    if (currentNode.value?.type === 'dept') fetchDeptUsers(currentNode.value.id)
    fetchUserList()
  } catch (e) { if (e !== 'cancel') log.error('删除用户失败', e) }
}

const handleResetPassword = async (row) => {
  try {
    const { value } = await ElMessageBox.prompt('请输入新密码（留空则重置为123456）', '重置密码', {
      confirmButtonText: '确定', cancelButtonText: '取消',
      inputPattern: /^.{0,20}$/, inputErrorMessage: '密码长度不能超过20位'
    })
    const newPassword = value || '123456'
    await request({ url: `/user/${row.id}/reset-password`, method: 'post', data: { new_password: newPassword } })
    ElMessage.success(`密码已重置为: ${newPassword}`)
  } catch (e) { if (e !== 'cancel') log.error('重置密码失败', e) }
}

const handleBatchEditRole = () => {
  batchRoleIds.value = []
  batchRoleMode.value = 'replace'
  batchRoleDialogVisible.value = true
}

const submitBatchRole = async () => {
  if (batchRoleIds.value.length === 0) {
    ElMessage.warning('请选择要分配的角色')
    return
  }
  
  submitLoading.value = true
  try {
    const userIds = selectedUsers.value.map(u => u.id)
    await request({
      url: '/user/batch-assign-role',
      method: 'post',
      data: {
        user_ids: userIds,
        role_ids: batchRoleIds.value,
        mode: batchRoleMode.value
      }
    })
    ElMessage.success('批量分配角色成功')
    batchRoleDialogVisible.value = false
    selectedUsers.value = []
    if (currentNode.value?.type === 'dept') fetchDeptUsers(currentNode.value.id)
  } catch (e) {
    ElMessage.error('批量分配角色失败')
  }
  finally { submitLoading.value = false }
}

const handleBatchChangeStatus = async (status) => {
  const action = status === 1 ? '启用' : '停用'
  try {
    await ElMessageBox.confirm(`确定要批量${action}选中的 ${selectedUsers.value.length} 名员工吗？`, '提示', { type: 'warning' })
    
    const userIds = selectedUsers.value.map(u => u.id)
    await request({
      url: '/user/batch-update-status',
      method: 'post',
      data: { user_ids: userIds, status }
    })
    ElMessage.success(`批量${action}成功`)
    selectedUsers.value = []
    if (currentNode.value?.type === 'dept') fetchDeptUsers(currentNode.value.id)
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(`批量${action}失败`)
  }
}

const handleBatchDelete = async () => {
  try {
    await ElMessageBox.confirm(`确定要批量删除选中的 ${selectedUsers.value.length} 名员工吗？删除后不可恢复`, '提示', { type: 'warning' })
    
    const userIds = selectedUsers.value.map(u => u.id)
    await request({
      url: '/user/batch-delete',
      method: 'post',
      data: { user_ids: userIds }
    })
    ElMessage.success('批量删除成功')
    selectedUsers.value = []
    if (currentNode.value?.type === 'dept') fetchDeptUsers(currentNode.value.id)
    fetchUserList()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('批量删除失败')
  }
}

const handleBatchAddUser = () => {
  importPreview.value = []
  importFileData.value = null
  batchImportDialogVisible.value = true
}

const handleImportFileChange = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    try {
      const data = new Uint8Array(e.target.result)
      const workbook = XLSX.read(data, { type: 'array' })
      const firstSheet = workbook.Sheets[workbook.SheetNames[0]]
      const jsonData = XLSX.utils.sheet_to_json(firstSheet, { header: 1 })
      
      if (jsonData.length < 2) {
        ElMessage.warning('文件中没有数据')
        return
      }
      
      const preview = []
      for (let i = 1; i < jsonData.length; i++) {
        const row = jsonData[i]
        if (!row[0] && !row[1]) continue
        
        const item = {
          userName: String(row[0] || '').trim(),
          realName: String(row[1] || '').trim(),
          phone: String(row[2] || '').trim(),
          idCard: String(row[3] || '').trim(),
          email: String(row[4] || '').trim(),
          valid: true,
          message: ''
        }
        
        if (!item.userName) {
          item.valid = false
          item.message = '账号不能为空'
        } else if (!item.realName) {
          item.valid = false
          item.message = '姓名不能为空'
        } else if (!item.phone || !/^1[3-9]\d{9}$/.test(item.phone)) {
          item.valid = false
          item.message = '手机号格式不正确'
        }
        
        preview.push(item)
      }
      
      importPreview.value = preview
      importFileData.value = preview.filter(p => p.valid)
    } catch (err) {
      ElMessage.error('文件解析失败')
    }
  }
  reader.readAsArrayBuffer(file.raw)
}

const handleImportExceed = () => {
  ElMessage.warning('只能上传一个文件')
}

const submitBatchImport = async () => {
  const validData = importFileData.value
  if (validData.length === 0) {
    ElMessage.warning('没有有效数据可导入')
    return
  }
  
  submitLoading.value = true
  try {
    const deptId = currentNode.value?.id
    const users = validData.map(item => ({
      user_name: item.userName,
      real_name: item.realName,
      phone: item.phone,
      id_card: item.idCard,
      email: item.email,
      dept_id: deptId,
      status: 1
    }))
    
    await request({
      url: '/user/batch-create',
      method: 'post',
      data: { users }
    })
    
    ElMessage.success(`成功导入 ${validData.length} 名员工`)
    batchImportDialogVisible.value = false
    if (currentNode.value?.type === 'dept') fetchDeptUsers(currentNode.value.id)
    fetchUserList()
  } catch (e) {
    ElMessage.error('批量导入失败')
  }
  finally { submitLoading.value = false }
}

const handleViewUserDetail = (row) => {
  currentUserDetail.value = row
  userDetailDialogVisible.value = true
}

const handleViewUserHistory = async (row) => {
  userHistoryDialogVisible.value = true
  historyLoading.value = true
  try {
    const res = await request({ url: `/user/${row.id}/history`, method: 'get' })
    if (res.code === 0) {
      userHistoryList.value = res.data || []
    }
  } catch (e) {
    userHistoryList.value = []
  }
  finally { historyLoading.value = false }
}

onMounted(() => {
  fetchTreeData()
  fetchUserList()
  fetchMenuTree()
  fetchRoleList()
  fetchAreaData()
  fetchGroupedRoles()
})
</script>

<style scoped>
.org-manage { padding: 0; height: calc(100vh - 120px); }
.tree-card, .detail-card { height: 100%; display: flex; flex-direction: column; }
.tree-card :deep(.el-card__body), .detail-card :deep(.el-card__body) { flex: 1; overflow: hidden; display: flex; flex-direction: column; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.header-title { display: flex; align-items: center; gap: 8px; font-weight: 600; }
.search-input { margin-bottom: 12px; }
.tree-scrollbar { flex: 1; }
.tree-node { flex: 1; display: flex; align-items: center; justify-content: space-between; padding-right: 8px; }
.node-content { display: flex; align-items: center; gap: 6px; }
.node-icon { font-size: 16px; }
.node-icon.dept { color: #409eff; }
.node-icon.role { color: #67c23a; }
.node-label { font-size: 14px; }
.is-role .node-label { color: #606266; }
.action-btn { padding: 2px; }
.empty-container { display: flex; align-items: center; justify-content: center; height: 100%; }
.detail-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; padding-bottom: 16px; border-bottom: 1px solid #ebeef5; }
.header-info { display: flex; align-items: center; gap: 12px; }
.header-icon { font-size: 40px; color: #409eff; }
.header-icon.role { color: #67c23a; }
.header-text h3 { margin: 0 0 4px; font-size: 18px; }
.header-desc { font-size: 12px; color: #909399; }
.header-actions { display: flex; gap: 8px; }
.info-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
.info-card { background: #f5f7fa; border-radius: 4px; padding: 12px; }
.info-label { font-size: 12px; color: #909399; margin-bottom: 4px; }
.info-value { font-size: 14px; color: #303133; }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.section-title { display: flex; align-items: center; gap: 6px; font-weight: 600; }
.section-count { font-size: 12px; color: #909399; }
.section-actions { display: flex; align-items: center; }
.batch-actions { display: flex; align-items: center; gap: 8px; padding: 10px 16px; margin-bottom: 12px; background: #ecf5ff; border-radius: 4px; }
.selected-count { font-size: 14px; color: #409eff; font-weight: 500; }
.perm-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.perm-role-info { display: flex; align-items: center; gap: 8px; }
.perm-actions { display: flex; gap: 8px; }
.perm-scrollbar { height: 400px; border: 1px solid #dcdfe6; border-radius: 4px; padding: 8px; }
.role-perm-scrollbar { height: 300px; border: 1px solid #dcdfe6; border-radius: 4px; padding: 8px; }
.perm-actions-inline { margin-bottom: 8px; }
.menu-node { display: flex; align-items: center; gap: 6px; }
.form-tip { font-size: 12px; color: #909399; margin-top: 4px; }
.user-name-link { color: #409eff; cursor: pointer; }
.user-name-link:hover { text-decoration: underline; }
.batch-info { margin-bottom: 16px; }
.import-preview-title { font-size: 14px; font-weight: 500; margin-bottom: 8px; }
.main-tabs { height: 100%; }
.main-tabs :deep(.el-tabs__content) { height: calc(100% - 40px); overflow: auto; }
.main-tabs :deep(.el-tab-pane) { height: 100%; }
.role-list { min-height: 400px; }
.dept-group { margin-bottom: 24px; }
.dept-group-header { display: flex; align-items: center; gap: 8px; padding: 12px 16px; background: #f5f7fa; border-radius: 4px; margin-bottom: 12px; font-weight: 500; }
.role-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.role-card { display: flex; align-items: center; gap: 12px; padding: 16px; background: #fff; border: 1px solid #e4e7ed; border-radius: 8px; cursor: pointer; transition: all 0.3s; }
.role-card:hover { border-color: #67c23a; box-shadow: 0 2px 12px rgba(103, 194, 58, 0.2); }
.role-icon { width: 48px; height: 48px; display: flex; align-items: center; justify-content: center; background: #1e3a5f; border-radius: 50%; color: #fff; }
.role-info { flex: 1; }
.role-name { font-size: 15px; font-weight: 500; color: #303133; margin-bottom: 4px; }
.role-code { font-size: 12px; color: #909399; }
.role-status { margin-right: 8px; }
.role-actions { display: flex; gap: 4px; }
.perm-tree-scrollbar { height: 400px; border: 1px solid #dcdfe6; border-radius: 4px; padding: 8px; }
</style>
