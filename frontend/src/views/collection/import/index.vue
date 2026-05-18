<template>
  <div class="import-page">
    <div class="page-header">
      <div class="header-content">
        <div class="title-area">
          <h2 class="page-title">案件数据导入</h2>
          <p class="page-desc">支持Excel批量导入案件数据，智能字段匹配，一键完成数据迁移</p>
        </div>
        <div class="header-actions">
          <el-button @click="openFieldConfig">
            <el-icon><Setting /></el-icon>
            字段管理
          </el-button>
          <el-button @click="showNoRuleConfig = true">
            <el-icon><Stamp /></el-icon>
            编号规则
          </el-button>
        </div>
      </div>
      
      <div class="steps-container">
        <div class="step-item" :class="{ active: currentStep >= 0, completed: currentStep > 0 }">
          <div class="step-icon">
            <el-icon v-if="currentStep > 0"><Check /></el-icon>
            <span v-else>1</span>
          </div>
          <div class="step-content">
            <span class="step-title">选择项目</span>
            <span class="step-desc">选择目标项目</span>
          </div>
        </div>
        <div class="step-line" :class="{ active: currentStep > 0 }"></div>
        <div class="step-item" :class="{ active: currentStep >= 1, completed: currentStep > 1 }">
          <div class="step-icon">
            <el-icon v-if="currentStep > 1"><Check /></el-icon>
            <span v-else>2</span>
          </div>
          <div class="step-content">
            <span class="step-title">上传文件</span>
            <span class="step-desc">上传Excel文件</span>
          </div>
        </div>
        <div class="step-line" :class="{ active: currentStep > 1 }"></div>
        <div class="step-item" :class="{ active: currentStep >= 2, completed: currentStep > 2 }">
          <div class="step-icon">
            <el-icon v-if="currentStep > 2"><Check /></el-icon>
            <span v-else>3</span>
          </div>
          <div class="step-content">
            <span class="step-title">字段映射</span>
            <span class="step-desc">匹配字段关系</span>
          </div>
        </div>
        <div class="step-line" :class="{ active: currentStep > 2 }"></div>
        <div class="step-item" :class="{ active: currentStep >= 3 }">
          <div class="step-icon">
            <el-icon v-if="currentStep >= 3"><Check /></el-icon>
            <span v-else>4</span>
          </div>
          <div class="step-content">
            <span class="step-title">开始导入</span>
            <span class="step-desc">执行导入操作</span>
          </div>
        </div>
      </div>
    </div>
    
    <div class="import-content">
      <div class="left-panel">
        <div class="panel-card upload-section">
          <div class="card-header">
            <span class="card-title">
              <el-icon class="title-icon"><FolderOpened /></el-icon>
              项目与文件
            </span>
          </div>
          
          <div class="project-select">
            <div class="select-row">
              <div class="select-item">
                <label class="select-label">
                  <span class="label-text">目标项目</span>
                  <span class="required-mark">*</span>
                </label>
                <el-select v-model="selectedProject" placeholder="请选择项目" @change="handleProjectChange">
                  <el-option v-for="item in projectList" :key="item.id" :label="item.projectName" :value="item.id" />
                </el-select>
              </div>
              <div class="select-item">
                <label class="select-label">
                  <span class="label-text">编号规则</span>
                </label>
                <el-select v-model="selectedNoRule" placeholder="自动生成" clearable>
                  <el-option v-for="item in noRuleList" :key="item.id" :label="item.ruleName" :value="item.id">
                    <div style="display: flex; justify-content: space-between;">
                      <span>{{ item.ruleName }}</span>
                      <el-tag size="small" type="info">{{ item.prefix || '无前缀' }}</el-tag>
                    </div>
                  </el-option>
                </el-select>
              </div>
              <div class="select-item">
                <label class="select-label">
                  <span class="label-text">批次号</span>
                </label>
                <el-input v-model="batchNo" placeholder="例: 20260516批次" clearable>
                  <template #suffix>
                    <el-tooltip content="用于区分不同批次的导入数据" placement="top">
                      <el-icon><QuestionFilled /></el-icon>
                    </el-tooltip>
                  </template>
                </el-input>
              </div>
              <el-button type="primary" plain @click="downloadTemplate">
                <el-icon><Download /></el-icon>
                下载模板
              </el-button>
            </div>
            <div v-if="selectedNoRule && currentNoRule" class="rule-preview">
              <el-icon><InfoFilled /></el-icon>
              <span>编号规则：<strong>{{ currentNoRule.ruleName }}</strong></span>
              <el-tag size="small" type="success">{{ noRulePreview }}</el-tag>
            </div>
          </div>
          
          <div class="upload-area" :class="{ 'has-file': uploadedFile }">
            <el-upload
              :key="uploadKey"
              drag
              :auto-upload="false"
              :show-file-list="false"
              accept=".xlsx,.xls"
              :limit="1"
              :on-change="handleFileChange">
              <div class="upload-content">
                <div class="upload-icon">
                  <el-icon><UploadFilled /></el-icon>
                </div>
                <div class="upload-text">
                  <p class="main-text">拖拽文件到此处或 <em>点击上传</em></p>
                  <p class="sub-text">支持 .xlsx, .xls 格式，最大 10MB</p>
                </div>
              </div>
            </el-upload>
            
            <div v-if="uploadedFile" class="file-preview">
              <div class="file-icon">
                <el-icon><Document /></el-icon>
              </div>
              <div class="file-info">
                <span class="file-name">{{ uploadedFile.name }}</span>
                <span class="file-size">{{ formatFileSize(uploadedFile.size) }}</span>
              </div>
              <el-button type="danger" circle size="small" @click="clearFile">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
          </div>
        </div>
        
        <div class="panel-card mapping-section" v-if="excelHeaders.length > 0">
          <div class="card-header">
            <span class="card-title">
              <el-icon class="title-icon"><Connection /></el-icon>
              字段映射
            </span>
            <div class="mapping-stats">
              <span class="stat-badge success">
                <el-icon><CircleCheckFilled /></el-icon>
                {{ mappedCount }} 已映射
              </span>
              <span class="stat-badge warning" v-if="unmappedCount > 0">
                <el-icon><WarningFilled /></el-icon>
                {{ unmappedCount }} 未映射
              </span>
              <span class="stat-badge danger" v-if="requiredUnmappedCount > 0">
                <el-icon><CircleCloseFilled /></el-icon>
                {{ requiredUnmappedCount }} 必填
              </span>
            </div>
          </div>
          
          <div class="mapping-toolbar">
            <el-button type="primary" size="small" @click="autoMatch">
              <el-icon><MagicStick /></el-icon>
              智能匹配
            </el-button>
            <el-button size="small" @click="clearMapping">
              <el-icon><Refresh /></el-icon>
              清除映射
            </el-button>
            <el-button type="success" size="small" @click="saveMappingConfig">
              <el-icon><FolderChecked /></el-icon>
              保存配置
            </el-button>
            <el-divider direction="vertical" />
            <el-checkbox v-model="showOnlyUnmapped" size="small">仅显示未映射</el-checkbox>
          </div>
          
          <div class="mapping-table-wrapper">
            <el-table 
              :data="filteredMappingTable" 
              border 
              stripe 
              size="small" 
              max-height="350"
              :row-class-name="getRowClassName">
              <el-table-column label="Excel表头" width="160">
                <template #default="{ row }">
                  <div class="excel-cell">
                    <el-icon class="excel-icon"><Document /></el-icon>
                    <span>{{ row.excelHeader }}</span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column label="" width="50" align="center">
                <template #default="{ row }">
                  <div class="arrow-icon" :class="{ active: row.systemField }">
                    <el-icon><Right /></el-icon>
                  </div>
                </template>
              </el-table-column>
              <el-table-column label="系统字段" min-width="140">
                <template #default="{ row }">
                  <el-select 
                    v-model="row.systemField" 
                    placeholder="选择字段" 
                    clearable
                    filterable
                    size="small"
                    @change="handleMappingChange(row)">
                    <el-option-group label="必填字段">
                      <el-option 
                        v-for="field in requiredFields" 
                        :key="field.field"
                        :label="field.name"
                        :value="field.field"
                        :disabled="isFieldMapped(field.field, row)">
                        <div class="field-option">
                          <span>{{ field.name }}</span>
                          <el-tag type="danger" size="small">必填</el-tag>
                        </div>
                      </el-option>
                    </el-option-group>
                    <el-option-group label="可选字段">
                      <el-option 
                        v-for="field in optionalFields" 
                        :key="field.field"
                        :label="field.name"
                        :value="field.field"
                        :disabled="isFieldMapped(field.field, row)">
                        <span>{{ field.name }}</span>
                      </el-option>
                    </el-option-group>
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column label="状态" width="80" align="center">
                <template #default="{ row }">
                  <el-tag v-if="row.systemField" type="success" size="small">已映射</el-tag>
                  <el-tag v-else type="info" size="small">未映射</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="数据预览" min-width="100">
                <template #default="{ row }">
                  <span v-if="row.systemField && previewData.length > 0" class="preview-text">
                    {{ getPreviewValue(row.excelHeader) }}
                  </span>
                  <span v-else class="no-data">-</span>
                </template>
              </el-table-column>
            </el-table>
          </div>
          
          <div class="import-actions">
            <el-button 
              type="primary" 
              size="large" 
              class="import-btn"
              :disabled="!canImport" 
              :loading="importing" 
              @click="startImport">
              <el-icon><Upload /></el-icon>
              开始导入
            </el-button>
            <div class="import-tip" :class="{ success: canImport }">
              <el-icon v-if="!canImport"><WarningFilled /></el-icon>
              <el-icon v-else><CircleCheckFilled /></el-icon>
              <span v-if="!selectedProject">请先选择目标项目</span>
              <span v-else-if="requiredUnmappedCount > 0">请完成必填字段映射（剩余 {{ requiredUnmappedCount }} 个）</span>
              <span v-else>准备就绪，共 {{ excelHeaders.length }} 个字段</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="right-panel">
        <div class="panel-card result-section">
          <div class="card-header">
            <span class="card-title">
              <el-icon class="title-icon"><DataAnalysis /></el-icon>
              导入结果
            </span>
            <el-tag v-if="importResult.total !== undefined" :type="importResult.fail > 0 ? 'warning' : 'success'" size="small">
              {{ importResult.fail > 0 ? '部分成功' : '完成' }}
            </el-tag>
          </div>
          
          <div v-if="importResult.total !== undefined" class="result-content">
            <div class="result-stats">
              <div class="stat-card total">
                <div class="stat-value">{{ importResult.total }}</div>
                <div class="stat-label">总条数</div>
              </div>
              <div class="stat-card success">
                <div class="stat-value">{{ importResult.insert || importResult.success || 0 }}</div>
                <div class="stat-label">新增</div>
              </div>
              <div class="stat-card update">
                <div class="stat-value">{{ importResult.update || 0 }}</div>
                <div class="stat-label">更新</div>
              </div>
              <div class="stat-card fail">
                <div class="stat-value">{{ importResult.fail }}</div>
                <div class="stat-label">失败</div>
              </div>
            </div>
            
            <div class="progress-wrapper">
              <el-progress 
                :percentage="importResult.total > 0 ? Math.round(importResult.success / importResult.total * 100) : 0"
                :status="importResult.fail > 0 ? 'warning' : 'success'"
                :stroke-width="10" />
            </div>
            
            <el-button v-if="importResult.errorList?.length" type="primary" size="small" plain @click="downloadErrorFile">
              <el-icon><Download /></el-icon>
              下载错误数据 ({{ importResult.errorList.length }}条)
            </el-button>
            
            <div v-if="importResult.errorList?.length" class="error-list">
              <div class="error-header">
                <span>错误详情（前5条）</span>
                <el-button type="primary" link size="small" @click="showErrorDetail = true">
                  查看全部 ({{ importResult.errorList.length }}条)
                </el-button>
              </div>
              <div class="error-items">
                <div v-for="(err, idx) in importResult.errorList.slice(0, 5)" :key="idx" class="error-item">
                  <span class="error-row">第{{ err.row }}行</span>
                  <span class="error-name">{{ err.name }}</span>
                  <span class="error-msg">{{ err.error }}</span>
                </div>
              </div>
              <div v-if="importResult.errorList.length > 5" class="error-more">
                还有 {{ importResult.errorList.length - 5 }} 条错误...
              </div>
            </div>
          </div>
          
          <el-empty v-else description="暂无导入结果" :image-size="80" />
        </div>
        
        <div class="panel-card history-section">
          <div class="card-header">
            <span class="card-title">
              <el-icon class="title-icon"><Clock /></el-icon>
              导入历史
            </span>
            <el-button type="primary" link size="small" @click="fetchImportHistory">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          
          <div v-if="importHistoryList.length" class="history-list">
            <div v-for="item in importHistoryList.slice(0, 5)" :key="item.id" class="history-item">
              <div class="history-main">
                <span class="history-project">{{ item.projectName }}</span>
                <span class="history-file">{{ item.fileName }}</span>
              </div>
              <div class="history-meta">
                <span class="history-result">
                  <span class="success">{{ item.successCount }}成功</span>
                  <span v-if="item.failCount > 0" class="fail">{{ item.failCount }}失败</span>
                </span>
                <span class="history-time">{{ formatDateTime(item.createdAt) }}</span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无导入记录" :image-size="60" />
        </div>
      </div>
    </div>
    
    <el-dialog v-model="showSaveConfig" title="保存映射配置" width="400px">
      <el-form :model="configForm" label-width="80px">
        <el-form-item label="配置名称" required>
          <el-input v-model="configForm.name" placeholder="请输入配置名称" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="configForm.remark" type="textarea" :rows="2" placeholder="可选，描述该配置的用途" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSaveConfig = false">取消</el-button>
        <el-button type="primary" @click="confirmSaveConfig">保存</el-button>
      </template>
    </el-dialog>
    
    <el-dialog 
      v-model="showProgress" 
      title="导入进度" 
      width="500px" 
      :close-on-click-modal="false"
      :close-on-press-escape="false"
      :show-close="progressData.status === 'completed'">
      <div class="progress-content">
        <div class="progress-info">
          <span class="progress-text">{{ progressData.message }}</span>
          <span class="progress-count">{{ progressData.current }} / {{ progressData.total }}</span>
        </div>
        <el-progress 
          :percentage="progressData.percent" 
          :status="progressData.status === 'completed' ? 'success' : undefined"
          :stroke-width="20"
          :text-inside="true" />
        <div class="progress-stats" v-if="progressData.current > 0">
          <div class="stat-item">
            <span class="stat-label">新增</span>
            <span class="stat-value success">{{ progressData.insertCount }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">更新</span>
            <span class="stat-value warning">{{ progressData.updateCount }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">失败</span>
            <span class="stat-value fail">{{ progressData.fail }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">进度</span>
            <span class="stat-value">{{ progressData.percent }}%</span>
          </div>
        </div>
      </div>
      <template #footer v-if="progressData.status === 'completed'">
        <el-button type="primary" @click="closeProgressDialog">关闭</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showFieldConfig" title="字段管理" width="700px" destroy-on-close>
      <div class="field-config-toolbar">
        <el-button type="primary" size="small" @click="handleAddField">
          <el-icon><Plus /></el-icon>
          新增字段
        </el-button>
        <el-button type="success" size="small" @click="downloadTemplate">
          <el-icon><Download /></el-icon>
          下载模板
        </el-button>
      </div>
      <el-table :data="fieldConfigList" border stripe size="small" v-loading="fieldConfigLoading" max-height="400">
        <el-table-column prop="fieldName" label="字段名称" width="120" />
        <el-table-column prop="fieldCode" label="字段编码" width="130" />
        <el-table-column label="必填" width="60" align="center">
          <template #default="{ row }">
            <el-tag :type="row.isRequired ? 'danger' : 'info'" size="small">
              {{ row.isRequired ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="说明" show-overflow-tooltip />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEditField(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDeleteField(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
    
    <el-dialog v-model="showFieldForm" :title="fieldFormTitle" width="450px" destroy-on-close>
      <el-form :model="fieldForm" :rules="fieldRules" ref="fieldFormRef" label-width="80px">
        <el-form-item label="字段名称" prop="fieldName">
          <el-input v-model="fieldForm.fieldName" placeholder="如：客户姓名" @input="handleFieldNameChange" />
        </el-form-item>
        <el-form-item label="字段编码">
          <el-tag type="info">{{ fieldForm.fieldCode || '自动生成' }}</el-tag>
        </el-form-item>
        <el-form-item label="是否必填">
          <el-switch v-model="fieldForm.isRequired" />
        </el-form-item>
        <el-form-item label="字段说明">
          <el-input v-model="fieldForm.remark" type="textarea" :rows="2" placeholder="请输入字段说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showFieldForm = false">取消</el-button>
        <el-button type="primary" @click="handleSaveField" :loading="fieldSaving">保存</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showNoRuleConfig" title="案件编号规则配置" width="900px" destroy-on-close>
      <div class="no-rule-toolbar">
        <el-button type="primary" size="small" @click="handleAddNoRule">
          <el-icon><Plus /></el-icon>
          新增规则
        </el-button>
        <el-button size="small" @click="fetchNoRules">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
      <el-table :data="noRuleList" border stripe size="small" v-loading="noRuleLoading">
        <el-table-column prop="ruleName" label="规则名称" width="120" />
        <el-table-column prop="ruleCode" label="规则编码" width="100" />
        <el-table-column label="编号格式" min-width="180">
          <template #default="{ row }">
            <span>{{ buildNoRuleFormat(row) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="重置周期" width="90" align="center">
          <template #default="{ row }">
            <el-tag size="small">{{ getResetCycleText(row.resetCycle) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="说明" show-overflow-tooltip />
        <el-table-column label="默认" width="60" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.isDefault" type="success" size="small">是</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEditNoRule(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDeleteNoRule(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
    
    <el-dialog v-model="showNoRuleForm" :title="noRuleFormTitle" width="600px" destroy-on-close>
      <el-form :model="noRuleForm" :rules="noRuleRules" ref="noRuleFormRef" label-width="100px">
        <el-form-item label="规则名称" prop="ruleName">
          <el-input v-model="noRuleForm.ruleName" placeholder="如：默认编号规则" />
        </el-form-item>
        <el-form-item label="规则编码" prop="ruleCode">
          <el-input v-model="noRuleForm.ruleCode" placeholder="如：default" :disabled="!!noRuleForm.id" />
        </el-form-item>
        <el-form-item label="编号前缀">
          <el-input v-model="noRuleForm.prefix" placeholder="如：AJ、CASE" maxlength="10" />
        </el-form-item>
        <el-form-item label="日期格式">
          <el-select v-model="noRuleForm.dateFormat" placeholder="不包含日期" clearable style="width: 100%">
            <el-option label="年月日 (YYYYMMDD)" value="YYYYMMDD" />
            <el-option label="年月 (YYYYMM)" value="YYYYMM" />
            <el-option label="月日 (MMDD)" value="MMDD" />
          </el-select>
        </el-form-item>
        <el-form-item label="分隔符">
          <el-input v-model="noRuleForm.sepChar" placeholder="如：-、_" maxlength="3" style="width: 100px" />
        </el-form-item>
        <el-form-item label="序号位数">
          <el-input-number v-model="noRuleForm.seqLength" :min="1" :max="10" />
          <span style="margin-left: 8px; color: #909399; font-size: 12px;">如4位：0001</span>
        </el-form-item>
        <el-form-item label="起始序号">
          <el-input-number v-model="noRuleForm.startSeq" :min="1" />
        </el-form-item>
        <el-form-item label="重置周期">
          <el-select v-model="noRuleForm.resetCycle" style="width: 100%">
            <el-option label="不重置" value="none" />
            <el-option label="每日重置" value="daily" />
            <el-option label="每月重置" value="monthly" />
            <el-option label="每年重置" value="yearly" />
          </el-select>
        </el-form-item>
        <el-form-item label="设为默认">
          <el-switch v-model="noRuleForm.isDefault" />
        </el-form-item>
        <el-form-item label="规则说明">
          <el-input v-model="noRuleForm.description" type="textarea" :rows="2" placeholder="请输入规则说明" />
        </el-form-item>
        <el-form-item label="编号预览">
          <div class="no-rule-preview-box">
            <div class="preview-main">{{ noRulePreviewExample }}</div>
            <div class="preview-examples">
              <span>示例：</span>
              <el-tag v-for="(ex, idx) in noRulePreviewExamples" :key="idx" size="small" style="margin-right: 4px">{{ ex }}</el-tag>
            </div>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showNoRuleForm = false">取消</el-button>
        <el-button type="primary" @click="handleSaveNoRule" :loading="noRuleSaving">保存</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showErrorDetail" title="导入失败详情" width="800px" destroy-on-close>
      <div class="error-detail-header">
        <el-alert type="error" :closable="false" show-icon>
          <template #title>
            共 <strong>{{ importResult.errorList?.length || 0 }}</strong> 条数据导入失败，请检查数据格式后重新导入
          </template>
        </el-alert>
      </div>
      <el-table :data="importResult.errorList" border stripe max-height="400" style="margin-top: 16px">
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="row" label="Excel行号" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="warning" size="small">第{{ row.row }}行</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="客户姓名" width="120">
          <template #default="{ row }">
            {{ row.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="联系电话" width="130">
          <template #default="{ row }">
            {{ row.phone || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="error" label="失败原因" min-width="200">
          <template #default="{ row }">
            <el-text type="danger">{{ row.error }}</el-text>
          </template>
        </el-table-column>
        <el-table-column prop="detail" label="详细说明" min-width="300">
          <template #default="{ row }">
            <el-text>{{ row.detail || row.error }}</el-text>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="showErrorDetail = false">关闭</el-button>
        <el-button type="primary" @click="downloadErrorFile">
          <el-icon><Download /></el-icon>
          下载错误数据
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  UploadFilled, Document, Download, Upload, Setting, MagicStick, 
  Refresh, FolderChecked, Right, Minus, WarningFilled, Connection,
  CircleCheckFilled, CircleCloseFilled, FolderOpened, Search, Check, Delete,
  Plus, Edit, Stamp
} from '@element-plus/icons-vue'
import { getToken } from '@/utils/auth'
import request from '@/utils/request'
import * as XLSX from 'xlsx'

const projectList = ref([])
const currentStep = computed(() => {
  if (!selectedProject.value) return 0
  if (!uploadedFile.value) return 1
  if (excelHeaders.value.length === 0) return 1
  if (requiredUnmappedCount.value > 0) return 2
  return 3
})

const selectedProject = ref(null)
const projectFieldTemplate = ref([])
const uploadedFile = ref(null)
const uploadKey = ref(0)
const excelHeaders = ref([])
const mappingTable = ref([])
const previewData = ref([])
const importResult = ref({})
const importing = ref(false)
const showProgress = ref(false)
const progressData = ref({
  total: 0,
  current: 0,
  insertCount: 0,
  updateCount: 0,
  fail: 0,
  percent: 0,
  status: 'processing',
  message: ''
})
let progressTimer = null
const showSaveConfig = ref(false)
const savedConfigs = ref([])
const showOnlyUnmapped = ref(false)
const importHistoryList = ref([])
const configForm = reactive({
  name: '',
  remark: ''
})

const showFieldConfig = ref(false)
const showFieldForm = ref(false)
const fieldConfigLoading = ref(false)
const fieldSaving = ref(false)
const fieldConfigList = ref([])
const fieldFormRef = ref(null)
const fieldFormTitle = ref('新增字段')
const fieldForm = reactive({
  id: null,
  fieldCode: '',
  fieldName: '',
  isRequired: false,
  remark: ''
})
const fieldRules = {
  fieldName: [{ required: true, message: '请输入字段名称', trigger: 'blur' }]
}

const showNoRuleConfig = ref(false)
const showNoRuleForm = ref(false)
const noRuleLoading = ref(false)
const noRuleSaving = ref(false)
const showErrorDetail = ref(false)
const noRuleList = ref([])
const selectedNoRule = ref(null)
const batchNo = ref('')
const noRuleFormRef = ref(null)
const noRuleFormTitle = ref('新增编号规则')
const noRuleForm = reactive({
  id: null,
  ruleName: '',
  ruleCode: '',
  prefix: '',
  dateFormat: '',
  sepChar: '-',
  seqLength: 4,
  startSeq: 1,
  resetCycle: 'none',
  isDefault: false,
  description: ''
})
const noRuleRules = {
  ruleName: [{ required: true, message: '请输入规则名称', trigger: 'blur' }],
  ruleCode: [{ required: true, message: '请输入规则编码', trigger: 'blur' }]
}

const currentNoRule = computed(() => noRuleList.value.find(r => r.id === selectedNoRule.value))

const noRulePreview = computed(() => {
  if (!currentNoRule.value) return ''
  return buildNoRuleExample(currentNoRule.value)
})

const noRulePreviewExample = computed(() => buildNoRuleExample(noRuleForm))

const noRulePreviewExamples = computed(() => {
  const examples = []
  for (let i = 0; i < 3; i++) {
    examples.push(buildNoRuleExample(noRuleForm, noRuleForm.startSeq + i))
  }
  return examples
})

const systemFields = ref([])

const requiredFields = computed(() => systemFields.value.filter(f => f.required))
const optionalFields = computed(() => systemFields.value.filter(f => !f.required))

const mappedCount = computed(() => mappingTable.value.filter(m => m.systemField).length)
const unmappedCount = computed(() => mappingTable.value.filter(m => !m.systemField).length)
const requiredUnmappedCount = computed(() => {
  const mappedRequired = new Set(
    mappingTable.value.filter(m => m.systemField && requiredFields.value.find(f => f.field === m.systemField)).map(m => m.systemField)
  )
  return requiredFields.value.filter(f => !mappedRequired.has(f.field)).length
})

const filteredMappingTable = computed(() => {
  if (!showOnlyUnmapped.value) return mappingTable.value
  return mappingTable.value.filter(m => !m.systemField)
})

const canImport = computed(() => {
  return selectedProject.value && uploadedFile.value && requiredUnmappedCount.value === 0
})

const isFieldMapped = (field, currentRow) => {
  return mappingTable.value.some(m => m.systemField === field && m !== currentRow)
}

const getRowClassName = ({ row }) => {
  if (!row.systemField) {
    const field = systemFields.value.find(f => f.field === row.systemField)
    if (field?.required) return 'row-required-unmapped'
    return 'row-unmapped'
  }
  const field = systemFields.value.find(f => f.field === row.systemField)
  if (field?.required) return 'row-required-mapped'
  return 'row-mapped'
}

const getCellClassName = ({ row, column }) => {
  if (column.property === 'status') {
    if (!row.systemField) return 'cell-unmapped'
    const field = systemFields.value.find(f => f.field === row.systemField)
    return field?.required ? 'cell-required-mapped' : 'cell-mapped'
  }
  return ''
}

const getFieldRemark = (fieldCode) => {
  const field = systemFields.value.find(f => f.field === fieldCode)
  return field?.remark || '-'
}

const getStatusClass = (row) => {
  if (!row.systemField) return 'status-unmapped'
  const field = systemFields.value.find(f => f.field === row.systemField)
  return field?.required ? 'status-required' : 'status-optional'
}

const getStatusText = (row) => {
  if (!row.systemField) return '未映射'
  const field = systemFields.value.find(f => f.field === row.systemField)
  return field?.required ? '已映射(必填)' : '已映射'
}

const getPreviewValue = (excelHeader) => {
  if (previewData.value.length === 0) return '-'
  const value = previewData.value[0]?.[excelHeader]
  if (value === undefined || value === null) return '-'
  const strValue = String(value)
  return strValue.length > 15 ? strValue.substring(0, 15) + '...' : strValue
}

const formatFileSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

const fetchProjectList = async () => {
  try {
    const res = await request({ url: '/project/all', method: 'get' })
    if (res.code === 0) {
      projectList.value = res.data || []
    }
  } catch (e) {}
}

const fetchSavedConfigs = async () => {
  try {
    const res = await request({ url: '/case/import-config', method: 'get' })
    if (res.code === 0) {
      savedConfigs.value = res.data || []
    }
  } catch (e) {}
}

const handleFileChange = async (file) => {
  if (!file || !file.raw) {
    return
  }
  
  uploadedFile.value = file.raw
  
  try {
    const data = await file.raw.arrayBuffer()
    const workbook = XLSX.read(data, { type: 'array' })
    const firstSheet = workbook.Sheets[workbook.SheetNames[0]]
    const jsonData = XLSX.utils.sheet_to_json(firstSheet, { header: 1 })
    
    if (jsonData.length > 0) {
      excelHeaders.value = jsonData[0].filter(h => h).map(h => String(h).trim())
      
      mappingTable.value = excelHeaders.value.map(header => ({
        excelHeader: header,
        systemField: null
      }))
      
      if (jsonData.length > 1) {
        previewData.value = jsonData.slice(1, 6).map(row => {
          const obj = {}
          jsonData[0].forEach((header, index) => {
            if (header) {
              obj[String(header).trim()] = row[index]
            }
          })
          return obj
        })
      }
      
      autoMatch()
      
      tryAutoApplyConfig()
    }
  } catch (e) {
    console.error('读取Excel失败:', e)
    ElMessage.error('读取Excel文件失败')
  }
}

const tryAutoApplyConfig = () => {
  if (savedConfigs.value.length === 0) return
  
  const currentHeaders = excelHeaders.value.slice().sort().join(',')
  
  for (const config of savedConfigs.value) {
    const configHeaders = Object.keys(config.mapping || {}).sort().join(',')
    if (configHeaders === currentHeaders) {
      applyConfig(config, true)
      ElMessage.success(`已自动应用配置：${config.name}`)
      return
    }
  }
  
  let bestMatch = null
  let bestMatchCount = 0
  
  for (const config of savedConfigs.value) {
    const configHeaders = Object.keys(config.mapping || {})
    const matchCount = configHeaders.filter(h => excelHeaders.value.includes(h)).length
    if (matchCount > bestMatchCount) {
      bestMatchCount = matchCount
      bestMatch = config
    }
  }
  
  if (bestMatch && bestMatchCount >= Math.ceil(excelHeaders.value.length * 0.5)) {
    applyConfig(bestMatch, true)
    ElMessage.info(`已应用相似配置：${bestMatch.name}，请检查映射是否正确`)
  }
}

const applyConfig = (config, silent = false) => {
  clearMapping()
  
  mappingTable.value.forEach(item => {
    if (config.mapping[item.excelHeader]) {
      const targetField = config.mapping[item.excelHeader]
      if (!isFieldMapped(targetField, item)) {
        item.systemField = targetField
      }
    }
  })
  
  if (!silent) {
    ElMessage.success('配置已应用')
  }
}

const openFieldConfig = () => {
  showFieldConfig.value = true
  fetchFieldConfigs()
}

const fetchFieldConfigs = async () => {
  fieldConfigLoading.value = true
  try {
    const res = await request({ url: '/case/field-config', method: 'get' })
    if (res.code === 0 && res.data && res.data.length > 0) {
      fieldConfigList.value = res.data
      systemFields.value = res.data.map(item => ({
        field: item.fieldCode,
        name: item.fieldName,
        required: item.isRequired,
        remark: item.remark || ''
      }))
    } else {
      fieldConfigList.value = []
      systemFields.value = []
    }
  } catch (e) {
    console.error('获取字段配置失败', e)
    systemFields.value = []
  } finally {
    fieldConfigLoading.value = false
  }
}

const handleAddField = () => {
  fieldFormTitle.value = '新增字段'
  fieldForm.id = null
  fieldForm.fieldCode = ''
  fieldForm.fieldName = ''
  fieldForm.isRequired = false
  fieldForm.remark = ''
  showFieldForm.value = true
}

const handleEditField = (row) => {
  fieldFormTitle.value = '编辑字段'
  Object.assign(fieldForm, {
    id: row.id,
    fieldCode: row.fieldCode,
    fieldName: row.fieldName,
    isRequired: row.isRequired,
    remark: row.remark
  })
  showFieldForm.value = true
}

const handleDeleteField = (row) => {
  ElMessageBox.confirm('确定要删除该字段配置吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      const res = await request({
        url: `/case/field-config/${row.id}`,
        method: 'delete'
      })
      if (res.code === 0) {
        ElMessage.success('删除成功')
        fetchFieldConfigs()
      } else {
        ElMessage.error(res.message || '删除失败')
      }
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleFieldNameChange = async () => {
  if (!fieldForm.fieldName || fieldForm.id) return
  
  try {
    const res = await request({
      url: '/case/field-config/preview',
      method: 'post',
      data: { fieldName: fieldForm.fieldName }
    })
    if (res.code === 0) {
      fieldForm.fieldCode = res.data.fieldCode
    }
  } catch (e) {
    console.error(e)
  }
}

const handleSaveField = async () => {
  if (!fieldFormRef.value) return
  await fieldFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    fieldSaving.value = true
    try {
      const url = fieldForm.id ? `/case/field-config/${fieldForm.id}` : '/case/field-config'
      const method = fieldForm.id ? 'put' : 'post'
      
      const data = {
        fieldName: fieldForm.fieldName,
        isRequired: fieldForm.isRequired,
        remark: fieldForm.remark
      }
      
      const res = await request({ url, method, data })
      
      if (res.code === 0) {
        ElMessage.success(fieldForm.id ? '更新成功' : '创建成功')
        showFieldForm.value = false
        fetchFieldConfigs()
      } else {
        ElMessage.error(res.message || '操作失败')
      }
    } catch (e) {
      ElMessage.error('操作失败')
    } finally {
      fieldSaving.value = false
    }
  })
}

const downloadTemplate = () => {
  if (systemFields.value.length === 0) {
    ElMessage.warning('暂无字段配置，请先在字段管理中添加字段')
    return
  }
  
  const headers = systemFields.value.map(field => field.name)
  const remarks = systemFields.value.map(field => field.remark || '')
  
  const wb = XLSX.utils.book_new()
  
  const wsData = [headers, remarks]
  const ws = XLSX.utils.aoa_to_sheet(wsData)
  
  ws['!cols'] = headers.map(() => ({ wch: 15 }))
  
  XLSX.utils.book_append_sheet(wb, ws, '案件导入模板')
  
  const wbout = XLSX.write(wb, { bookType: 'xlsx', type: 'array' })
  const blob = new Blob([wbout], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
  
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `案件导入模板_${new Date().toISOString().slice(0, 10)}.xlsx`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  
  ElMessage.success('模板下载成功')
}

const clearFile = () => {
  uploadedFile.value = null
  excelHeaders.value = []
  mappingTable.value = []
  previewData.value = []
  importResult.value = {}
  uploadKey.value++
}

const autoMatch = () => {
  if (systemFields.value.length === 0) return
  
  mappingTable.value.forEach(item => {
    const excelHeader = item.excelHeader.trim()
    
    for (const field of systemFields.value) {
      if (isFieldMapped(field.field, item)) continue
      
      if (excelHeader === field.name || excelHeader.includes(field.name)) {
        item.systemField = field.field
        break
      }
      
      const fieldCode = field.field
      const fieldName = field.name.toLowerCase()
      const excelLower = excelHeader.toLowerCase()
      
      if (excelLower === fieldName || excelLower === fieldCode) {
        item.systemField = field.field
        break
      }
    }
  })
}

const clearMapping = () => {
  mappingTable.value.forEach(item => {
    item.systemField = null
  })
}

const handleMappingChange = (row) => {
  mappingTable.value.forEach(item => {
    if (item !== row && item.systemField === row.systemField) {
      item.systemField = null
    }
  })
}

const saveMappingConfig = () => {
  if (mappedCount.value === 0) {
    ElMessage.warning('请先完成至少一个字段的映射')
    return
  }
  configForm.name = ''
  configForm.remark = ''
  showSaveConfig.value = true
}

const confirmSaveConfig = async () => {
  if (!configForm.name.trim()) {
    ElMessage.warning('请输入配置名称')
    return
  }
  
  const mapping = {}
  mappingTable.value.forEach(item => {
    if (item.systemField) {
      mapping[item.excelHeader] = item.systemField
    }
  })
  
  try {
    const res = await request({
      url: '/case/import-config',
      method: 'post',
      data: {
        name: configForm.name,
        mapping: mapping,
        remark: configForm.remark
      }
    })
    if (res.code === 0) {
      ElMessage.success('配置保存成功')
      showSaveConfig.value = false
      fetchSavedConfigs()
    }
  } catch (e) {
    console.error(e)
  }
}

const startImport = async () => {
  if (!canImport.value) return
  
  importing.value = true
  showProgress.value = true
  progressData.value = {
    total: 0,
    current: 0,
    insertCount: 0,
    updateCount: 0,
    fail: 0,
    percent: 0,
    status: 'processing',
    message: '正在准备导入...'
  }
  
  try {
    const formData = new FormData()
    formData.append('file', uploadedFile.value)
    formData.append('project_id', selectedProject.value)
    
    if (selectedNoRule.value) {
      formData.append('no_rule_id', selectedNoRule.value)
    }
    
    if (batchNo.value) {
      formData.append('batch_no', batchNo.value)
    }
    
    const mapping = {}
    mappingTable.value.forEach(item => {
      if (item.systemField) {
        mapping[item.excelHeader] = item.systemField
      }
    })
    formData.append('mapping', JSON.stringify(mapping))
    
    const res = await request({
      url: '/case/import',
      method: 'post',
      data: formData,
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 600000
    })
    
    if (res.code === 0) {
      importResult.value = res.data
      
      if (res.data.taskId) {
        startProgressPolling(res.data.taskId)
      } else {
        progressData.value.status = 'completed'
        progressData.value.percent = 100
        progressData.value.message = `导入完成，新增${res.data.insert || res.data.success || 0}条，更新${res.data.update || 0}条，失败${res.data.fail}条`
        ElMessage.success(`导入完成，新增${res.data.insert || res.data.success || 0}条，更新${res.data.update || 0}条，失败${res.data.fail}条`)
      }
    } else {
      showProgress.value = false
      ElMessage.error(res.message || '导入失败')
    }
  } catch (e) {
    console.error(e)
    showProgress.value = false
    ElMessage.error('导入失败')
  } finally {
    importing.value = false
  }
}

const startProgressPolling = (taskId) => {
  if (progressTimer) {
    clearInterval(progressTimer)
  }
  
  progressTimer = setInterval(async () => {
    try {
      const res = await request({
        url: `/case/import-progress/${taskId}`,
        method: 'get'
      })
      
      if (res.code === 0) {
        progressData.value = {
          ...res.data,
          insertCount: res.data.insert_count || res.data.insertCount || 0,
          updateCount: res.data.update_count || res.data.updateCount || 0
        }
        
        if (res.data.status === 'completed') {
          stopProgressPolling()
          ElMessage.success(`导入完成，新增${progressData.value.insertCount}条，更新${progressData.value.updateCount}条，失败${res.data.fail}条`)
        }
      }
    } catch (e) {
      console.error('获取进度失败', e)
    }
  }, 500)
}

const stopProgressPolling = () => {
  if (progressTimer) {
    clearInterval(progressTimer)
    progressTimer = null
  }
}

const closeProgressDialog = () => {
  if (progressData.value.status === 'completed') {
    showProgress.value = false
    stopProgressPolling()
  }
}

const downloadErrorFile = async () => {
  try {
    const response = await fetch(`/api/case/import-error?project_id=${selectedProject.value}`, {
      headers: {
        'Authorization': `Bearer ${getToken()}`
      }
    })
    
    if (!response.ok) {
      ElMessage.error('请求失败')
      return
    }
    
    const contentType = response.headers.get('content-type')
    
    if (contentType && contentType.includes('application/json')) {
      const data = await response.json()
      ElMessage.warning(data.message || '没有错误数据')
      return
    }
    
    if (contentType && contentType.includes('spreadsheetml')) {
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `导入错误数据_${new Date().toISOString().slice(0, 10)}.xlsx`
      link.click()
      window.URL.revokeObjectURL(url)
      ElMessage.success('下载成功')
    } else {
      const text = await response.text()
      try {
        const data = JSON.parse(text)
        ElMessage.warning(data.message || '没有错误数据')
      } catch {
        ElMessage.error('下载失败，响应格式异常')
      }
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('下载错误数据失败')
  }
}

const fetchImportHistory = async () => {
  try {
    const res = await request({ url: '/case/import-history', method: 'get', params: { perPage: 10 } })
    if (res.code === 0) {
      importHistoryList.value = res.data.list || []
    }
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  fetchProjectList()
  fetchSavedConfigs()
  fetchFieldConfigs()
  fetchNoRules()
  fetchImportHistory()
})

const fetchNoRules = async () => {
  noRuleLoading.value = true
  try {
    const res = await request({
      url: '/case/no-rule',
      method: 'get',
      params: { project_id: selectedProject.value }
    })
    if (res.code === 0) {
      noRuleList.value = res.data || []
      const defaultRule = noRuleList.value.find(r => r.isDefault)
      if (defaultRule && !selectedNoRule.value) {
        selectedNoRule.value = defaultRule.id
      }
    }
  } catch (e) {
    console.error('获取编号规则失败', e)
  } finally {
    noRuleLoading.value = false
  }
}

const buildNoRuleExample = (rule, seq = null) => {
  if (!rule) return ''
  
  const now = new Date()
  const seqNum = seq || rule.startSeq || 1
  const seqStr = String(seqNum).padStart(rule.seqLength || 4, '0')
  
  let dateStr = ''
  if (rule.dateFormat) {
    const format = rule.dateFormat
      .replace('YYYY', String(now.getFullYear()))
      .replace('MM', String(now.getMonth() + 1).padStart(2, '0'))
      .replace('DD', String(now.getDate()).padStart(2, '0'))
    dateStr = format
  }
  
  const parts = []
  if (rule.prefix) parts.push(rule.prefix)
  if (dateStr) parts.push(dateStr)
  parts.push(seqStr)
  
  return rule.sepChar ? parts.join(rule.sepChar) : parts.join('')
}

const buildNoRuleFormat = (rule) => {
  if (!rule) return ''
  
  const parts = []
  if (rule.prefix) parts.push(rule.prefix)
  if (rule.dateFormat) parts.push(rule.dateFormat)
  parts.push('X'.repeat(rule.seqLength || 4))
  
  return rule.sepChar ? parts.join(rule.sepChar) : parts.join('')
}

const getResetCycleText = (cycle) => {
  const texts = { none: '不重置', daily: '每日', monthly: '每月', yearly: '每年' }
  return texts[cycle] || '不重置'
}

const handleAddNoRule = () => {
  noRuleFormTitle.value = '新增编号规则'
  noRuleForm.id = null
  noRuleForm.ruleName = ''
  noRuleForm.ruleCode = ''
  noRuleForm.prefix = 'AJ'
  noRuleForm.dateFormat = 'YYYYMMDD'
  noRuleForm.sepChar = '-'
  noRuleForm.seqLength = 4
  noRuleForm.startSeq = 1
  noRuleForm.resetCycle = 'daily'
  noRuleForm.isDefault = false
  noRuleForm.description = ''
  showNoRuleForm.value = true
}

const handleEditNoRule = (row) => {
  noRuleFormTitle.value = '编辑编号规则'
  Object.assign(noRuleForm, {
    id: row.id,
    ruleName: row.ruleName,
    ruleCode: row.ruleCode,
    prefix: row.prefix || '',
    dateFormat: row.dateFormat || '',
    sepChar: row.sepChar || '',
    seqLength: row.seqLength,
    startSeq: row.startSeq,
    resetCycle: row.resetCycle || 'none',
    isDefault: row.isDefault,
    description: row.description || ''
  })
  showNoRuleForm.value = true
}

const handleDeleteNoRule = (row) => {
  ElMessageBox.confirm('确定要删除该编号规则吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      const res = await request({
        url: `/case/no-rule/${row.id}`,
        method: 'delete'
      })
      if (res.code === 0) {
        ElMessage.success('删除成功')
        fetchNoRules()
      } else {
        ElMessage.error(res.message || '删除失败')
      }
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleSaveNoRule = async () => {
  if (!noRuleFormRef.value) return
  await noRuleFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    noRuleSaving.value = true
    try {
      const url = noRuleForm.id ? `/case/no-rule/${noRuleForm.id}` : '/case/no-rule'
      const method = noRuleForm.id ? 'put' : 'post'
      
      const res = await request({
        url,
        method,
        data: {
          ruleName: noRuleForm.ruleName,
          ruleCode: noRuleForm.ruleCode,
          prefix: noRuleForm.prefix,
          dateFormat: noRuleForm.dateFormat,
          sepChar: noRuleForm.sepChar,
          seqLength: noRuleForm.seqLength,
          startSeq: noRuleForm.startSeq,
          resetCycle: noRuleForm.resetCycle,
          isDefault: noRuleForm.isDefault,
          description: noRuleForm.description
        }
      })
      
      if (res.code === 0) {
        ElMessage.success(noRuleForm.id ? '更新成功' : '创建成功')
        showNoRuleForm.value = false
        fetchNoRules()
      } else {
        ElMessage.error(res.message || '操作失败')
      }
    } catch (e) {
      ElMessage.error('操作失败')
    } finally {
      noRuleSaving.value = false
    }
  })
}

const handleProjectChange = async () => {
  fetchNoRules()
  if (selectedProject.value) {
    try {
      const res = await request({ url: `/project/${selectedProject.value}`, method: 'get' })
      if (res.code === 0 && res.data.fieldTemplate) {
        projectFieldTemplate.value = res.data.fieldTemplate
      } else {
        projectFieldTemplate.value = []
      }
    } catch (e) {
      console.error(e)
      projectFieldTemplate.value = []
    }
  } else {
    projectFieldTemplate.value = []
  }
}
</script>

<style scoped>
.import-page {
  min-height: 100%;
  background: #f5f7fa;
}

.page-header {
  background: #1e3a5f;
  padding: 24px 32px;
  color: #fff;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.title-area {
  flex: 1;
}

.page-title {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
  letter-spacing: 1px;
}

.page-desc {
  margin: 0;
  font-size: 14px;
  opacity: 0.85;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.header-actions .el-button {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 255, 255, 0.3);
  color: #fff;
}

.header-actions .el-button:hover {
  background: rgba(255, 255, 255, 0.25);
  border-color: rgba(255, 255, 255, 0.5);
}

.steps-container {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px 0;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.step-icon {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  transition: all 0.3s;
}

.step-item.active .step-icon {
  background: #fff;
  color: #667eea;
}

.step-item.completed .step-icon {
  background: #67c23a;
  color: #fff;
}

.step-content {
  display: flex;
  flex-direction: column;
}

.step-title {
  font-size: 14px;
  font-weight: 500;
}

.step-desc {
  font-size: 12px;
  opacity: 0.7;
}

.step-line {
  width: 60px;
  height: 2px;
  background: rgba(255, 255, 255, 0.3);
  margin: 0 16px;
  transition: all 0.3s;
}

.step-line.active {
  background: #fff;
}

.import-content {
  display: flex;
  gap: 20px;
  padding: 20px;
}

.left-panel {
  flex: 1;
  min-width: 0;
}

.right-panel {
  width: 360px;
  flex-shrink: 0;
}

.panel-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.title-icon {
  font-size: 18px;
  color: #409eff;
}

.project-select {
  margin-bottom: 16px;
}

.select-row {
  display: flex;
  align-items: flex-end;
  gap: 16px;
  flex-wrap: wrap;
}

.select-item {
  flex: 1;
  min-width: 150px;
}

.select-label {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 8px;
  font-size: 13px;
  color: #606266;
}

.required-mark {
  color: #f56c6c;
}

.select-item .el-select {
  width: 100%;
}

.rule-preview {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  background: #f0f9eb;
  border-radius: 8px;
  font-size: 13px;
  color: #67c23a;
  margin-top: 12px;
}

.upload-area {
  border: 2px dashed #dcdfe6;
  border-radius: 12px;
  transition: all 0.3s;
  overflow: hidden;
}

.upload-area:hover {
  border-color: #409eff;
}

.upload-area.has-file {
  border-style: solid;
  border-color: #67c23a;
}

.upload-area :deep(.el-upload) {
  width: 100%;
}

.upload-area :deep(.el-upload-dragger) {
  width: 100%;
  height: auto;
  min-height: 120px;
  border: none;
  background: transparent;
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 32px 20px;
}

.upload-icon {
  font-size: 48px;
  color: #c0c4cc;
  margin-bottom: 16px;
}

.upload-area:hover .upload-icon {
  color: #409eff;
}

.upload-text {
  text-align: center;
}

.main-text {
  margin: 0 0 8px 0;
  font-size: 15px;
  color: #606266;
}

.main-text em {
  color: #409eff;
  font-style: normal;
}

.sub-text {
  margin: 0;
  font-size: 12px;
  color: #909399;
}

.file-preview {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f0f9eb;
  border-radius: 8px;
  margin-top: 16px;
}

.file-preview .file-icon {
  width: 40px;
  height: 40px;
  background: #67c23a;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 20px;
}

.file-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.file-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.file-size {
  font-size: 12px;
  color: #909399;
}

.mapping-stats {
  display: flex;
  gap: 12px;
}

.stat-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 16px;
  font-size: 12px;
}

.stat-badge.success {
  background: #f0f9eb;
  color: #67c23a;
}

.stat-badge.warning {
  background: #fdf6ec;
  color: #e6a23c;
}

.stat-badge.danger {
  background: #fef0f0;
  color: #f56c6c;
}

.mapping-toolbar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 16px;
}

.mapping-table-wrapper {
  margin-bottom: 16px;
}

.excel-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}

.excel-icon {
  color: #409eff;
  font-size: 14px;
}

.arrow-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #f0f0f0;
  color: #c0c4cc;
  transition: all 0.3s;
}

.arrow-icon.active {
  background: #52c41a;
  color: #fff;
}

.field-option {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
}

.preview-text {
  font-size: 12px;
  color: #606266;
  background: #f5f7fa;
  padding: 2px 8px;
  border-radius: 4px;
}

.no-data {
  color: #c0c4cc;
}

.import-actions {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 10px;
}

.import-btn {
  min-width: 200px;
  height: 44px;
  font-size: 15px;
}

.import-tip {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #e6a23c;
}

.import-tip.success {
  color: #67c23a;
}

.result-content {
  padding: 8px 0;
}

.result-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.stat-card {
  text-align: center;
  padding: 16px 8px;
  background: #f5f7fa;
  border-radius: 8px;
}

.stat-card .stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  line-height: 1.2;
}

.stat-card.total .stat-value {
  color: #409eff;
}

.stat-card.success .stat-value {
  color: #67c23a;
}

.stat-card.fail .stat-value {
  color: #f56c6c;
}

.stat-card.update .stat-value {
  color: #e6a23c;
}

.stat-card .stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.stat-value.success {
  color: #67c23a;
}

.stat-value.warning {
  color: #e6a23c;
}

.stat-value.fail {
  color: #f56c6c;
}

.progress-wrapper {
  margin-bottom: 16px;
}

.error-list {
  margin-top: 16px;
}

.error-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  font-weight: 500;
  color: #606266;
  margin-bottom: 10px;
}

.error-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.error-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #fef0f0;
  border-radius: 6px;
  font-size: 12px;
}

.error-row {
  color: #f56c6c;
  font-weight: 500;
}

.error-name {
  color: #606266;
}

.error-msg {
  flex: 1;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.error-more {
  text-align: center;
  padding: 8px;
  color: #909399;
  font-size: 12px;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.history-item {
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
  transition: all 0.2s;
}

.history-item:hover {
  background: #ecf5ff;
}

.history-main {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.history-project {
  font-size: 13px;
  font-weight: 500;
  color: #303133;
}

.history-file {
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.history-result {
  font-size: 12px;
}

.history-result .success {
  color: #67c23a;
}

.history-result .fail {
  color: #f56c6c;
  margin-left: 8px;
}

.history-time {
  font-size: 11px;
  color: #c0c4cc;
}

:deep(.row-required-mapped) {
  background-color: #f0f9eb !important;
}

:deep(.row-mapped) {
  background-color: #fafafa !important;
}

:deep(.row-unmapped) {
  background-color: #fff !important;
}

:deep(.row-required-unmapped) {
  background-color: #fef0f0 !important;
}

.error-detail-header {
  margin-bottom: 0;
}

.error-detail-header :deep(.el-alert__title) {
  font-size: 14px;
}
</style>
