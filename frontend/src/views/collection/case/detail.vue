<template>
  <div class="case-detail-page">
    <el-card v-loading="loading">
      <template v-if="caseData">
        <div class="info-row-container">
          <div class="info-card-container" :class="getCaseCardClass" ref="infoCardRef">
            <div class="info-card-content">
              <div class="info-grid-2col">
                <div class="info-item">
                  <span class="label">客户姓名</span>
                  <span class="value customer-name">{{ caseData.debtorName }}</span>
                </div>
                <div class="info-item">
                  <span class="label">联系电话</span>
                  <span class="value">{{ caseData.debtorPhone }}</span>
                </div>
                <div class="info-item">
                  <span class="label">身份证号</span>
                  <span class="value sensitive-field">
                    <span>{{ showIdCard ? caseData.debtorIdCard : maskIdCard(caseData.debtorIdCard) }}</span>
                    <el-icon class="toggle-icon" @click="showIdCard = !showIdCard">
                      <View v-if="!showIdCard" />
                      <Hide v-else />
                    </el-icon>
                    <el-icon class="copy-icon" @click="copyToClipboard(caseData.debtorIdCard, '身份证号')">
                      <DocumentCopy />
                    </el-icon>
                  </span>
                </div>
                <div class="info-item">
                  <span class="label">家庭地址</span>
                  <span class="value">{{ caseData.homeAddress || caseData.debtorAddress || '-' }}</span>
                </div>
                <div class="info-item">
                  <span class="label">案件编号</span>
                  <span class="value sensitive-field">
                    <span>{{ caseData.caseNo }}</span>
                    <el-icon class="copy-icon" @click="copyToClipboard(caseData.caseNo, '案件编号')">
                      <DocumentCopy />
                    </el-icon>
                  </span>
                </div>
                <div class="info-item">
                  <span class="label">所属项目</span>
                  <span class="value">{{ caseData.projectName }}</span>
                </div>
                <div class="info-item">
                  <span class="label">案件分类</span>
                  <span class="value"><el-tag type="primary" size="small">{{ caseData.caseCategory || '未分类' }}</el-tag></span>
                </div>
                <div class="info-item">
                  <span class="label">贷款发放地区</span>
                  <span class="value">{{ formatCaseArea(caseData.caseArea) }}</span>
                </div>
                <div class="info-item">
                  <span class="label">委托日期</span>
                  <span class="value">{{ caseData.entrustDate || '-' }}</span>
                </div>
                <div class="info-item">
                  <span class="label">案件状态</span>
                  <span class="value"><el-tag :type="getStatusType(caseData.caseStatus)" size="small">{{ getStatusText(caseData.caseStatus) }}</el-tag></span>
                </div>
                <div class="info-item">
                  <span class="label">诉讼状态</span>
                  <span class="value"><el-tag :type="getLawsuitStatusType(caseData.lawsuitStatus)" size="small">{{ getLawsuitStatusText(caseData.lawsuitStatus) }}</el-tag></span>
                </div>
                <div class="info-item">
                  <span class="label">跟进状态</span>
                  <span class="value"><el-tag :type="getFollowStatusType(caseData)" size="small">{{ getFollowStatusText(caseData) }}</el-tag></span>
                </div>
                <div class="info-item">
                  <span class="label">电催员</span>
                  <span class="value">{{ caseData.currentHandlerName || '-' }}</span>
                </div>
                <div class="info-item">
                  <span class="label">外访员</span>
                  <span class="value">{{ caseData.visitHandlerName || '-' }}</span>
                </div>
                <div class="info-item">
                  <span class="label">最后跟进</span>
                  <span class="value">{{ formatDateTime(caseData.lastFollowTime) }}</span>
                </div>
                <div class="info-item" v-if="caseData.batchNo">
                  <span class="label">批次号</span>
                  <span class="value"><el-tag type="info" size="small">{{ caseData.batchNo }}</el-tag></span>
                </div>
              </div>
              <div class="ext-field-actions">
                <el-button type="primary" size="small" @click="extFieldsDialogVisible = true">查阅案初</el-button>
                <el-button 
                  type="warning" 
                  size="small" 
                  @click="showRelatedCases = true">
                  关联案件 ({{ relatedCasesCount }})
                </el-button>
              </div>
            </div>
          </div>
          
          <div class="info-tabs-container" :style="{ height: infoCardHeight ? infoCardHeight + 'px' : 'auto' }">
            <el-tabs v-model="activeTab">
              <el-tab-pane label="联系人信息" name="contacts">
                <div class="tab-header">
                  <el-button type="primary" size="small" @click="openContactDialog()">新增联系人</el-button>
                </div>
                <el-table :data="contactList" size="small" border stripe max-height="300">
                  <el-table-column prop="contactName" label="姓名" width="100" />
                  <el-table-column prop="contactRelation" label="关系" width="100" />
                  <el-table-column prop="contactPhone" label="电话" width="140" />
                  <el-table-column prop="remark" label="备注" show-overflow-tooltip />
                  <el-table-column prop="isPrimary" label="主要" width="50" align="center">
                    <template #default="{ row }">
                      <el-tag v-if="row.isPrimary" type="success" size="small">是</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="100" fixed="right">
                    <template #default="{ row }">
                      <template v-if="!row.isSelf">
                        <el-button type="primary" link size="small" @click="openContactDialog(row)">编辑</el-button>
                        <el-button type="danger" link size="small" @click="deleteContact(row)">删除</el-button>
                      </template>
                      <span v-else class="text-muted">-</span>
                    </template>
                  </el-table-column>
                </el-table>
              </el-tab-pane>
              
              <el-tab-pane label="地址信息" name="addresses">
                <div class="tab-header">
                  <el-button type="primary" size="small" @click="openAddressDialog()">新增地址</el-button>
                </div>
                <el-table :data="addressList" size="small" border stripe max-height="300">
                  <el-table-column prop="addressType" label="类型" width="80" />
                  <el-table-column label="所在地区" width="200" show-overflow-tooltip>
                    <template #default="{ row }">
                      {{ [row.province, row.city, row.district].filter(Boolean).join('') || '-' }}
                    </template>
                  </el-table-column>
                  <el-table-column prop="address" label="详细地址" show-overflow-tooltip />
                  <el-table-column prop="isValid" label="有效" width="50" align="center">
                    <template #default="{ row }">
                      <el-tag v-if="row.isValid" type="success" size="small">是</el-tag>
                      <el-tag v-else type="info" size="small">否</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="100" fixed="right">
                    <template #default="{ row }">
                      <template v-if="!row.isSelf">
                        <el-button type="primary" link size="small" @click="openAddressDialog(row)">编辑</el-button>
                        <el-button type="danger" link size="small" @click="deleteAddress(row)">删除</el-button>
                      </template>
                      <span v-else class="text-muted">-</span>
                    </template>
                  </el-table-column>
                </el-table>
              </el-tab-pane>
              
              <el-tab-pane label="案件日志" name="logs">
                <el-table :data="logList" size="small" stripe border max-height="280" v-if="logList.length">
                  <el-table-column label="时间" width="160">
                    <template #default="{ row }">
                      {{ formatDateTime(row.createdAt) }}
                    </template>
                  </el-table-column>
                  <el-table-column prop="logType" label="类型" width="80">
                    <template #default="{ row }">
                      <el-tag size="small" :type="getLogTypeStyle(row.logType)">{{ row.logType }}</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="logContent" label="内容" show-overflow-tooltip />
                  <el-table-column prop="operatorName" label="操作人" width="80" />
                </el-table>
                <el-empty v-else description="暂无日志" :image-size="60" />
              </el-tab-pane>
              
              <el-tab-pane label="状态流转" name="statusFlow">
                <StatusFlow :case-data="caseData" :has-pending-visit="hasPendingVisit" :in-tab="true" />
              </el-tab-pane>
            </el-tabs>
          </div>
        </div>
        
        <div class="amount-card">
          <div class="amount-item">
            <span class="amount-label">欠款总额</span>
            <span class="amount-value danger">{{ formatMoney(totalDebtAmount) }}</span>
          </div>
          <div class="amount-item">
            <span class="amount-label">本金</span>
            <span class="amount-value">{{ formatMoney(caseData.debtPrincipal) }}</span>
          </div>
          <div class="amount-item">
            <span class="amount-label">利息</span>
            <span class="amount-value warning">{{ formatMoney(calculatedInterest) }}</span>
          </div>
          <div class="amount-item">
            <span class="amount-label">违约金</span>
            <span class="amount-value">{{ formatMoney(caseData.debtPenalty) }}</span>
          </div>
          <div class="amount-item">
            <span class="amount-label">官费</span>
            <span class="amount-value link" @click="showOfficialFeeDetail">{{ formatMoney(caseData.debtOther) }}</span>
          </div>
          <div class="amount-item amount-action">
            <el-button type="primary" size="small" @click="loanInfoDialogVisible = true">欠款信息</el-button>
          </div>
        </div>
      </template>
      
      <div class="quick-actions">
        <el-button-group>
          <el-button size="small" @click="prevCase" :disabled="!hasPrevCase"><el-icon><ArrowLeft /></el-icon>上一条</el-button>
          <el-button size="small" @click="closeCase">关闭</el-button>
          <el-button size="small" @click="nextCase" :disabled="!hasNextCase">下一条<el-icon><ArrowRight /></el-icon></el-button>
        </el-button-group>
        <el-button v-if="!hasPendingVisit" size="small" @click="dispatchVisit" :disabled="caseData?.caseStatus === 4">外访派单</el-button>
        <el-button v-else size="small" type="warning" @click="urgeVisit" :disabled="caseData?.caseStatus === 4">催办外访</el-button>
        <el-button v-if="caseData?.lawsuitStatus !== 1" size="small" @click="submitLawsuit" :disabled="caseData?.caseStatus === 4">提交起诉</el-button>
        <el-button v-else size="small" disabled>已起诉</el-button>
        <el-button size="small" @click="applyReduction" :disabled="caseData?.caseStatus === 4">申请减免</el-button>
        <el-button size="small" @click="expectedPayment" :disabled="caseData?.caseStatus === 4">预计还款</el-button>
        <el-button size="small" @click="planPayment" :disabled="caseData?.caseStatus === 4">方案还款</el-button>
        <el-button size="small" @click="openCalculator">计算器</el-button>
        <el-button size="small" @click="openNote">笔记</el-button>
        <el-button v-if="caseData?.caseStatus !== 2" size="small" type="danger" @click="settleCase" :disabled="caseData?.caseStatus === 4">结清案件</el-button>
        <el-button v-else size="small" disabled>已结案</el-button>
      </div>
      
      <el-divider content-position="left">催收操作</el-divider>
      
      <el-alert 
        v-if="caseData?.caseStatus === 4" 
        title="案件已停催，无法进行催收操作" 
        type="warning" 
        :closable="false"
        show-icon
        style="margin-bottom: 16px"
      />
      
      <el-tabs v-model="operateTab" class="operate-tabs" @tab-click="handleOperateTabClick">
        <el-tab-pane label="新增催记" name="follow">
          <el-row class="equal-height-row">
            <el-col :span="7">
              <el-card shadow="never" class="operate-form-card follow-form-card" ref="followFormCardRef">
                <template #header>
                  <div class="card-header">
                    <span>新增催记</span>
                  </div>
                </template>
                <el-form :model="followForm" label-width="70px" :rules="followRules" ref="followFormRef" size="default" :validate-on-rule-change="false" :disabled="caseData?.caseStatus === 4">
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="跟进方式" prop="followType">
                        <el-select v-model="followForm.followType" placeholder="请选择" style="width: 100%">
                          <el-option v-for="item in dictStore.getDictOptions('follow_type')" :key="item.value" :label="item.label" :value="item.value" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item label="跟进类型" prop="followCategory">
                        <el-select v-model="followForm.followCategory" placeholder="请选择" style="width: 100%">
                          <el-option v-for="item in dictStore.getDictOptions('follow_category')" :key="item.value" :label="item.label" :value="item.value" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="跟进结果" prop="followResult">
                        <el-select v-model="followForm.followResult" placeholder="请选择" style="width: 100%">
                          <el-option v-for="item in dictStore.getDictOptions('follow_result')" :key="item.value" :label="item.label" :value="item.value" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item label="联系人" prop="contactId">
                        <el-select v-model="followForm.contactId" placeholder="选择联系人" style="width: 100%" @change="onContactSelect" clearable filterable>
                          <el-option v-for="c in contactList" :key="c.id" :label="c.contactName + (c.contactRelation ? `(${c.contactRelation})` : '')" :value="c.id" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="联系电话" prop="contactPhone">
                        <el-input v-model="followForm.contactPhone" placeholder="请输入联系电话" />
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-row :gutter="12">
                    <el-col :span="24">
                      <el-form-item label="下次跟进">
                        <el-date-picker v-model="followForm.nextFollowTime" type="datetime" placeholder="选择下次跟进时间" style="width: 100%" value-format="YYYY-MM-DD HH:mm:ss" />
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-form-item label="案件分类">
                    <el-button type="primary" plain size="small" @click="showClassifyDialog">
                      {{ caseData?.caseCategory || '设置分类' }}
                    </el-button>
                  </el-form-item>
                  <el-form-item label="跟进内容" prop="followContent">
                    <el-input v-model="followForm.followContent" type="textarea" :rows="3" placeholder="请输入跟进内容" />
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" @click="submitFollow" :loading="submitLoading" :disabled="caseData?.caseStatus === 4">提交</el-button>
                  </el-form-item>
                </el-form>
              </el-card>
            </el-col>
            
            <el-col :span="17">
              <el-card shadow="never" class="operate-form-card history-card" :style="{ height: followFormCardHeight ? followFormCardHeight + 'px' : 'auto' }">
                <template #header>
                  <div class="card-header">
                    <span>历史催记</span>
                  </div>
                </template>
                <div class="history-card-content">
                  <el-tabs v-model="followHistoryTab" class="follow-history-tabs">
                    <el-tab-pane label="电催" name="call">
                      <div class="history-table-wrapper">
                        <el-table :data="callHistoryList" size="small" stripe border v-if="callHistoryList.length" max-height="300">
                          <el-table-column label="时间" width="130">
                            <template #default="{ row }">
                              {{ formatDateTime(row.createdAt) }}
                            </template>
                          </el-table-column>
                          <el-table-column prop="followType" label="方式" width="50">
                            <template #default="{ row }">
                              <el-tag size="small" type="primary">{{ row.followType }}</el-tag>
                            </template>
                          </el-table-column>
                          <el-table-column prop="followCategory" label="类型" width="70" />
                          <el-table-column prop="followResult" label="结果" width="60">
                            <template #default="{ row }">
                              <el-tag size="small" :type="getFollowResultType(row.followResult)">{{ row.followResult }}</el-tag>
                            </template>
                          </el-table-column>
                          <el-table-column label="联系人" width="70">
                            <template #default="{ row }">
                              {{ row.contactName }}
                            </template>
                          </el-table-column>
                          <el-table-column prop="followContent" label="内容" min-width="80" show-overflow-tooltip />
                          <el-table-column prop="handlerName" label="处理人" width="60" />
                        </el-table>
                        <el-empty v-else description="暂无电催记录" :image-size="60" />
                      </div>
                    </el-tab-pane>
                    
                    <el-tab-pane label="外访" name="visit">
                      <div class="history-table-wrapper">
                        <el-table :data="visitHistoryList" size="small" stripe border v-if="visitHistoryList.length" max-height="300">
                          <el-table-column label="时间" width="130">
                            <template #default="{ row }">
                              {{ formatDateTime(row.createdAt) }}
                            </template>
                          </el-table-column>
                          <el-table-column prop="followType" label="方式" width="50">
                            <template #default="{ row }">
                              <el-tag size="small" type="warning">外访</el-tag>
                            </template>
                          </el-table-column>
                          <el-table-column prop="followCategory" label="类型" width="70" />
                          <el-table-column prop="followResult" label="结果" width="60">
                            <template #default="{ row }">
                              <el-tag size="small" :type="getFollowResultType(row.followResult)">{{ row.followResult }}</el-tag>
                            </template>
                          </el-table-column>
                          <el-table-column label="联系人" width="70">
                            <template #default="{ row }">
                              {{ row.contactName }}
                            </template>
                          </el-table-column>
                          <el-table-column prop="followContent" label="内容" min-width="80" show-overflow-tooltip />
                          <el-table-column prop="handlerName" label="处理人" width="60" />
                        </el-table>
                        <el-empty v-else description="暂无外访记录" :image-size="60" />
                      </div>
                    </el-tab-pane>
                  </el-tabs>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>
        
        <el-tab-pane label="还款登记" name="payment">
          <el-row class="equal-height-row">
            <el-col :span="7">
              <el-card shadow="never" class="operate-form-card follow-form-card">
                <template #header>
                  <div class="card-header">
                    <span>还款登记</span>
                  </div>
                </template>
                <el-form :model="paymentForm" label-width="70px" :rules="paymentRules" ref="paymentFormRef" size="default" :validate-on-rule-change="false" :disabled="caseData?.caseStatus === 4">
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="还款类型" prop="paymentType">
                        <el-select v-model="paymentForm.paymentType" placeholder="请选择" style="width: 100%">
                          <el-option label="催收还款" value="催收还款" />
                          <el-option label="法院划款" value="法院划款" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item label="还款方式" prop="paymentMethod">
                        <el-select v-model="paymentForm.paymentMethod" placeholder="请选择" style="width: 100%">
                          <el-option v-for="item in dictStore.getDictOptions('payment_method')" :key="item.value" :label="item.label" :value="item.value" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="还款日期" prop="paymentDate">
                        <el-date-picker v-model="paymentForm.paymentDate" type="date" placeholder="选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item label="是否结清">
                        <el-select v-model="paymentForm.isSettled" placeholder="请选择" style="width: 100%">
                          <el-option label="否" :value="0" />
                          <el-option label="是" :value="1" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="业绩登记人">
                        <el-select v-model="paymentForm.commissionUserId" placeholder="请选择" style="width: 100%" filterable @change="handleCommissionUserChange">
                          <el-option v-for="item in commissionUserList" :key="item.id" :label="item.realName" :value="item.id" />
                        </el-select>
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item label="还款凭证" prop="paymentVoucher">
                        <el-upload
                          action="#"
                          :auto-upload="false"
                          :on-change="handleVoucherChange"
                          :file-list="voucherFileList"
                          :limit="3"
                          accept="image/*,.pdf"
                        >
                          <el-button size="small" type="primary">上传凭证</el-button>
                        </el-upload>
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-divider content-position="left" style="margin: 12px 0">抵扣明细</el-divider>
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="抵扣本金" prop="principalAmount">
                        <el-input-number v-model="paymentForm.principalAmount" :min="0" :precision="2" :controls="false" style="width: 100%" @change="calculatePaymentAmount" />
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item label="抵扣利息">
                        <el-input-number v-model="paymentForm.interestAmount" :min="0" :precision="2" :controls="false" style="width: 100%" @change="calculatePaymentAmount" />
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="抵扣违约金">
                        <el-input-number v-model="paymentForm.penaltyAmount" :min="0" :precision="2" :controls="false" style="width: 100%" @change="calculatePaymentAmount" />
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item label="抵扣诉讼费">
                        <el-input-number v-model="paymentForm.lawsuitFee" :min="0" :precision="2" :controls="false" style="width: 100%" @change="calculatePaymentAmount" />
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-row :gutter="12">
                    <el-col :span="12">
                      <el-form-item label="还款金额">
                        <el-input-number v-model="paymentForm.amount" :min="0" :precision="2" :controls="false" style="width: 100%" disabled />
                      </el-form-item>
                    </el-col>
                  </el-row>
                  <el-form-item label="备注">
                    <el-input v-model="paymentForm.remark" type="textarea" :rows="3" placeholder="备注信息" />
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" @click="submitPayment" :loading="paymentLoading" :disabled="caseData?.caseStatus === 4">提交</el-button>
                  </el-form-item>
                </el-form>
              </el-card>
            </el-col>
            
            <el-col :span="17">
              <el-card shadow="never" class="operate-form-card">
                <template #header>
                  <div class="card-header">
                    <span>历史还款</span>
                  </div>
                </template>
                <div v-if="paymentHistoryList.length" class="payment-stats-bar">
                  <el-row :gutter="16">
                    <el-col :span="4">
                      <div class="stat-item">
                        <span class="stat-label">已确认笔数</span>
                        <span class="stat-value">{{ confirmedPaymentStats.count }} 笔</span>
                      </div>
                    </el-col>
                    <el-col :span="4">
                      <div class="stat-item">
                        <span class="stat-label">还款总额</span>
                        <span class="stat-value text-primary">{{ formatMoney(confirmedPaymentStats.totalAmount) }}</span>
                      </div>
                    </el-col>
                    <el-col :span="4">
                      <div class="stat-item">
                        <span class="stat-label">本金合计</span>
                        <span class="stat-value">{{ formatMoney(confirmedPaymentStats.principalAmount) }}</span>
                      </div>
                    </el-col>
                    <el-col :span="4">
                      <div class="stat-item">
                        <span class="stat-label">利息合计</span>
                        <span class="stat-value">{{ formatMoney(confirmedPaymentStats.interestAmount) }}</span>
                      </div>
                    </el-col>
                    <el-col :span="4">
                      <div class="stat-item">
                        <span class="stat-label">违约金合计</span>
                        <span class="stat-value">{{ formatMoney(confirmedPaymentStats.penaltyAmount) }}</span>
                      </div>
                    </el-col>
                    <el-col :span="4">
                      <div class="stat-item">
                        <span class="stat-label">已结清笔数</span>
                        <span class="stat-value text-success">{{ confirmedPaymentStats.settledCount }} 笔</span>
                      </div>
                    </el-col>
                  </el-row>
                </div>
                <el-table :data="paymentHistoryList" size="small" stripe v-if="paymentHistoryList.length" max-height="400">
                  <el-table-column prop="paymentDate" label="还款日期" width="100" />
                  <el-table-column prop="paymentType" label="类型" width="90" />
                  <el-table-column prop="paymentMethod" label="方式" width="80" />
                  <el-table-column label="金额" width="100">
                    <template #default="{ row }">
                      {{ formatMoney(row.paymentAmount) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="本金" width="90">
                    <template #default="{ row }">
                      {{ formatMoney(row.principalAmount) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="利息" width="90">
                    <template #default="{ row }">
                      {{ formatMoney(row.interestAmount) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="违约金" width="90">
                    <template #default="{ row }">
                      {{ formatMoney(row.penaltyAmount) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="凭证" width="80">
                    <template #default="{ row }">
                      <el-button v-if="row.paymentVoucher" type="primary" link size="small" @click="previewVoucher(row.paymentVoucher)">查看</el-button>
                      <span v-else style="color: #909399;">-</span>
                    </template>
                  </el-table-column>
                  <el-table-column label="状态" width="90">
                    <template #default="{ row }">
                      <el-tag v-if="row.verifyStatus === 0" type="warning" size="small">待确认</el-tag>
                      <el-tag v-else type="success" size="small">已确认</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="是否结清" width="80">
                    <template #default="{ row }">
                      <el-tag v-if="row.isSettled === 1" type="success" size="small">是</el-tag>
                      <el-tag v-else type="info" size="small">否</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="commissionUserName" label="业绩登记人" width="90" />
                  <el-table-column prop="collectorName" label="操作人" width="80" />
                  <el-table-column label="操作" width="100" fixed="right">
                    <template #default="{ row }">
                      <el-button v-if="row.verifyStatus === 1" type="success" link size="small" @click="showCommissionDialog(row)">提成分配</el-button>
                      <span v-else style="color: #909399; font-size: 12px;">待财务确认</span>
                    </template>
                  </el-table-column>
                </el-table>
                <el-empty v-else description="暂无还款记录" :image-size="60" />
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>
        
        <el-tab-pane label="档案材料" name="archive">
          <el-row class="equal-height-row">
            <el-col :span="7">
              <el-card shadow="never" class="operate-form-card follow-form-card">
                <template #header>
                  <div class="card-header">
                    <span>上传档案</span>
                  </div>
                </template>
                <el-upload
                  class="upload-area"
                  drag
                  action="#"
                  :auto-upload="false"
                  :on-change="handleFileChange"
                  :file-list="fileList"
                  multiple
                  :disabled="caseData?.caseStatus === 4"
                >
                  <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                  <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
                  <template #tip>
                    <div class="el-upload__tip">支持上传图片、PDF、Word等格式文件</div>
                  </template>
                </el-upload>
                <div class="uploaded-list" v-if="fileList.length">
                  <div class="uploaded-title">待上传文件：</div>
                  <div class="uploaded-item" v-for="(file, index) in fileList" :key="index">
                    <el-icon><Document /></el-icon>
                    <span>{{ file.name }}</span>
                    <el-icon class="remove-icon" @click="removeFile(index)"><Close /></el-icon>
                  </div>
                </div>
              </el-card>
            </el-col>
            
            <el-col :span="17">
              <el-card shadow="never" class="operate-form-card">
                <template #header>
                  <div class="card-header" style="display: flex; justify-content: space-between; align-items: center;">
                    <span>档案明细</span>
                    <el-select v-model="archiveCategory" placeholder="分类筛选" size="small" style="width: 120px;" clearable>
                      <el-option label="全部" value="" />
                      <el-option label="身份证明" value="身份证明" />
                      <el-option label="借款合同" value="借款合同" />
                      <el-option label="还款记录" value="还款记录" />
                      <el-option label="催收记录" value="催收记录" />
                      <el-option label="法律文书" value="法律文书" />
                      <el-option label="其他" value="其他" />
                    </el-select>
                  </div>
                </template>
                <el-table :data="filteredArchiveList" size="small" stripe v-if="filteredArchiveList.length" max-height="400">
                  <el-table-column prop="fileName" label="文件名" min-width="150" show-overflow-tooltip />
                  <el-table-column prop="category" label="分类" width="80">
                    <template #default="{ row }">
                      <el-tag size="small">{{ row.category || '其他' }}</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="fileType" label="类型" width="60" />
                  <el-table-column prop="uploadBy" label="上传人" width="70" />
                  <el-table-column label="上传时间" width="140">
                    <template #default="{ row }">
                      {{ formatDateTime(row.createdAt) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="100" fixed="right">
                    <template #default="{ row }">
                      <el-button type="primary" link size="small" @click="previewFile(row)">预览</el-button>
                      <el-button type="danger" link size="small" @click="deleteFile(row)">删除</el-button>
                    </template>
                  </el-table-column>
                </el-table>
                <el-empty v-else description="暂无档案材料" :image-size="60" />
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>
      </el-tabs>
    </el-card>
    
    <el-dialog v-model="classifyDialogVisible" title="案件分类" width="360px">
      <el-form :model="classifyForm" label-width="70px">
        <el-form-item label="分类">
          <el-select v-model="classifyForm.caseCategory" placeholder="请选择分类" style="width: 100%">
            <el-option label="A类-优质" value="A类" />
            <el-option label="B类-一般" value="B类" />
            <el-option label="C类-困难" value="C类" />
            <el-option label="D类-恶劣" value="D类" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <div style="text-align: center;">
          <el-button @click="classifyDialogVisible = false" style="margin-right: 12px;">取消</el-button>
          <el-button type="primary" @click="submitClassify">确定</el-button>
        </div>
      </template>
    </el-dialog>
    
    <el-dialog v-model="commissionDialogVisible" title="提成分配" width="700px">
      <div style="margin-bottom: 16px;">
        <span>还款金额：<strong style="color: #409eff;">{{ formatMoney(currentPayment?.paymentAmount) }}</strong></span>
        <span style="margin-left: 24px;">还款单号：{{ currentPayment?.paymentNo }}</span>
        <span style="margin-left: 24px;">是否起诉：<el-tag :type="currentPayment?.isLawsuit ? 'danger' : 'success'" size="small">{{ currentPayment?.isLawsuit ? '是' : '否' }}</el-tag></span>
      </div>
      <el-card shadow="never" style="margin-bottom: 16px;">
        <template #header>
          <div style="display: flex; justify-content: space-between; align-items: center;">
            <span>提成计算</span>
            <el-radio-group v-model="commissionCalcMode" size="small">
              <el-radio-button label="combined">本息合并</el-radio-button>
              <el-radio-button label="separated" :disabled="!projectCommission.interestCommissionEnabled">本息分离</el-radio-button>
            </el-radio-group>
          </div>
        </template>
        <el-row :gutter="20" style="margin-bottom: 16px;">
          <el-col :span="6">
            <div style="text-align: center;">
              <div style="color: #909399; font-size: 12px;">基础提成比例</div>
              <div style="font-size: 20px; font-weight: bold; color: #409eff;">{{ projectCommission.commissionRate }}%</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div style="text-align: center;">
              <div style="color: #909399; font-size: 12px;">起诉扣减</div>
              <div style="font-size: 20px; font-weight: bold; color: #f56c6c;">{{ currentPayment?.isLawsuit ? projectCommission.lawsuitCommissionReduce : 0 }}%</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div style="text-align: center;">
              <div style="color: #909399; font-size: 12px;">实际提成比例</div>
              <div style="font-size: 20px; font-weight: bold; color: #67c23a;">{{ actualCommissionRate }}%</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div style="text-align: center;">
              <div style="color: #909399; font-size: 12px;">提成总额</div>
              <div style="font-size: 20px; font-weight: bold; color: #e6a23c;">{{ formatMoney(totalCommissionAmount) }}</div>
            </div>
          </el-col>
        </el-row>
        <div v-if="commissionCalcMode === 'separated' && projectCommission.interestCommissionEnabled">
          <el-divider style="margin: 12px 0;" />
          <el-row :gutter="20">
            <el-col :span="8">
              <div style="text-align: center;">
                <div style="color: #909399; font-size: 12px;">本金金额</div>
                <div style="font-size: 18px; font-weight: bold;">{{ formatMoney(currentPayment?.principalAmount) }}</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div style="text-align: center;">
                <div style="color: #909399; font-size: 12px;">利息金额</div>
                <div style="font-size: 18px; font-weight: bold;">{{ formatMoney(currentPayment?.interestAmount) }}</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div style="text-align: center;">
                <div style="color: #909399; font-size: 12px;">利息提成比例</div>
                <div style="font-size: 18px; font-weight: bold; color: #909399;">{{ projectCommission.interestCommissionRate }}%</div>
              </div>
            </el-col>
          </el-row>
          <el-row :gutter="20" style="margin-top: 16px;">
            <el-col :span="12">
              <div style="text-align: center;">
                <div style="color: #909399; font-size: 12px;">本金提成</div>
                <div style="font-size: 20px; font-weight: bold; color: #67c23a;">{{ formatMoney(principalCommission) }}</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div style="text-align: center;">
                <div style="color: #909399; font-size: 12px;">利息提成</div>
                <div style="font-size: 20px; font-weight: bold; color: #e6a23c;">{{ formatMoney(interestCommission) }}</div>
              </div>
            </el-col>
          </el-row>
        </div>
      </el-card>
      <el-card shadow="never" style="margin-bottom: 16px;">
        <template #header>
          <div style="display: flex; justify-content: space-between; align-items: center;">
            <span>提成分配</span>
            <el-radio-group v-model="commissionMode" size="small">
              <el-radio-button label="single">单人分配</el-radio-button>
              <el-radio-button label="multi">多人分配</el-radio-button>
            </el-radio-group>
          </div>
        </template>
        <div v-if="commissionMode === 'single'">
          <el-form label-width="80px">
            <el-form-item label="分配人员">
              <el-select v-model="singleCommission.userId" placeholder="选择人员" style="width: 100%" filterable>
                <el-option v-for="user in commissionUserList" :key="user.id" :label="user.realName" :value="user.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="提成金额">
              <el-input-number v-model="singleCommission.commissionAmount" :min="0" :max="parseFloat(totalCommissionAmount)" :precision="2" :controls="false" style="width: 200px" />
              <span style="margin-left: 8px; color: #909399;">元（总额：{{ formatMoney(totalCommissionAmount) }}元）</span>
            </el-form-item>
          </el-form>
        </div>
        <div v-else>
          <el-table :data="commissionList" size="small" border>
            <el-table-column label="人员" width="150">
              <template #default="{ row }">
                <el-select v-model="row.userId" placeholder="选择人员" style="width: 100%" filterable>
                  <el-option v-for="user in commissionUserList" :key="user.id" :label="user.realName" :value="user.id" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="提成金额" width="150">
              <template #default="{ row }">
                <el-input-number v-model="row.commissionAmount" :min="0" :precision="2" :controls="false" style="width: 100%" @change="calculateCommissionRate(row)" />
              </template>
            </el-table-column>
            <el-table-column label="提成比例">
              <template #default="{ row }">
                <span style="color: #409eff; font-weight: bold;">{{ row.commissionRate?.toFixed(2) || 0 }}%</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80">
              <template #default="{ $index }">
                <el-button type="danger" link size="small" @click="removeCommissionRow($index)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div style="margin-top: 12px; display: flex; justify-content: space-between; align-items: center;">
            <el-button type="primary" plain size="small" @click="addCommissionRow">添加人员</el-button>
            <span>已分配：<strong :style="{ color: multiCommissionTotal > parseFloat(totalCommissionAmount) ? '#f56c6c' : '#67c23a' }">{{ formatMoney(multiCommissionTotal) }}</strong> / {{ formatMoney(totalCommissionAmount) }}元</span>
          </div>
        </div>
      </el-card>
      <template #footer>
        <el-button @click="commissionDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCommission" :loading="commissionLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="contactDialogVisible" :title="contactForm.id ? '编辑联系人' : '新增联系人'" width="450px">
      <el-form ref="contactFormRef" :model="contactForm" :rules="contactRules" label-width="80px">
        <el-form-item label="姓名" prop="contactName">
          <el-input v-model="contactForm.contactName" placeholder="请输入联系人姓名" />
        </el-form-item>
        <el-form-item label="关系">
          <el-select v-model="contactForm.contactRelation" placeholder="请选择关系" style="width: 100%">
            <el-option v-for="item in dictStore.getDictOptions('contact_relation')" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="电话" prop="contactPhone">
          <el-input v-model="contactForm.contactPhone" placeholder="请输入11位手机号" maxlength="11" />
        </el-form-item>
        <el-form-item label="主要联系人">
          <el-switch v-model="contactForm.isPrimary" :active-value="1" :inactive-value="0" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="contactForm.remark" type="textarea" :rows="2" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="contactDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitContact" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="addressDialogVisible" :title="addressForm.id ? '编辑地址' : '新增地址'" width="500px">
      <el-form ref="addressFormRef" :model="addressForm" :rules="addressRules" label-width="80px">
        <el-form-item label="地址类型" prop="addressType">
          <el-select v-model="addressForm.addressType" placeholder="请选择" style="width: 100%">
            <el-option v-for="item in dictStore.getDictOptions('address_type')" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="所在地区" prop="region">
          <el-cascader
            v-model="addressForm.region"
            :options="regionData"
            placeholder="请选择省/市/区"
            style="width: 100%"
            clearable
            :props="{ value: 'value', label: 'label', children: 'children' }"
          />
        </el-form-item>
        <el-form-item label="详细地址" prop="address">
          <el-input v-model="addressForm.address" placeholder="请输入详细地址（街道、门牌号等）" />
        </el-form-item>
        <el-form-item label="是否有效">
          <el-switch v-model="addressForm.isValid" :active-value="1" :inactive-value="0" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="addressForm.remark" type="textarea" :rows="2" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addressDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAddress" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="extFieldsDialogVisible" title="扩展信息" width="700px">
      <template v-if="caseData && caseData.extFields && Object.keys(caseData.extFields).length > 0">
        <template v-for="(group, groupName) in groupedExtFields" :key="groupName">
          <div class="ext-field-group">
            <div class="group-title">{{ groupName }}</div>
            <el-descriptions :column="2" border size="small">
              <el-descriptions-item 
                v-for="(value, key) in group" 
                :key="key" 
                :label="key"
              >
                <template v-if="isAmountField(key)">
                  <span style="color: #E6A23C; font-weight: 500">{{ formatMoney(value) }}</span>
                </template>
                <template v-else-if="isDateField(key)">
                  <span style="color: #409EFF">{{ formatDate(value) }}</span>
                </template>
                <template v-else-if="isPhoneField(key)">
                  <span style="color: #67C23A">{{ value }}</span>
                </template>
                <template v-else-if="isIdCardField(key)">
                  <span style="font-family: monospace">{{ value }}</span>
                </template>
                <template v-else>
                  {{ value || '-' }}
                </template>
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </template>
      </template>
      <el-empty v-else description="暂无扩展信息" />
    </el-dialog>
    
    <el-dialog v-model="loanInfoDialogVisible" title="欠款信息" width="650px">
      <el-descriptions title="贷款信息" :column="2" border>
        <el-descriptions-item label="贷款本金">{{ formatMoney(caseData?.debtPrincipal) }}</el-descriptions-item>
        <el-descriptions-item label="年化利率">{{ caseData?.annualRate || '-' }}%</el-descriptions-item>
        <el-descriptions-item label="贷款日期">{{ caseData?.loanDate || '-' }}</el-descriptions-item>
        <el-descriptions-item label="到期日期">{{ caseData?.dueDate || '-' }}</el-descriptions-item>
        <el-descriptions-item label="逾期利率">{{ caseData?.overdueRate || '-' }}%</el-descriptions-item>
        <el-descriptions-item label="开始逾期日期">{{ caseData?.overdueStartDate || '-' }}</el-descriptions-item>
        <el-descriptions-item label="逾期天数">
          <span style="color: #F56C6C; font-weight: 600">{{ calculatedOverdueDays }} 天</span>
        </el-descriptions-item>
      </el-descriptions>
      <el-descriptions title="欠款明细" :column="2" border style="margin-top: 16px">
        <el-descriptions-item label="欠款本金">{{ formatMoney(caseData?.debtPrincipal) }}</el-descriptions-item>
        <el-descriptions-item label="应收利息">
          <span style="color: #E6A23C; font-weight: 600">{{ formatMoney(calculatedInterest) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="违约金">{{ formatMoney(caseData?.debtPenalty) }}</el-descriptions-item>
        <el-descriptions-item label="官费">
          <span style="cursor: pointer; color: #409EFF" @click="showOfficialFeeDetail">{{ formatMoney(caseData?.debtOther) }}</span>
          <el-icon style="margin-left: 4px; vertical-align: middle"><View /></el-icon>
        </el-descriptions-item>
        <el-descriptions-item label="欠款总额" :span="2">
          <span style="color: #F56C6C; font-weight: 600; font-size: 16px">{{ formatMoney(totalDebtAmount) }}</span>
          <span style="color: #909399; font-size: 12px; margin-left: 8px">
            (本金 + 利息 + 违约金 + 官费)
          </span>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
    
    <el-dialog v-model="officialFeeDialogVisible" title="官费明细" width="700px">
      <div class="official-fee-header">
        <el-button type="primary" size="small" @click="openOfficialFeeDialog()">新增官费</el-button>
        <div class="official-fee-total">
          已缴费合计：<span class="total-amount">{{ formatMoney(officialFeeTotal) }}</span>
        </div>
      </div>
      <el-table :data="officialFeeList" size="small" border stripe max-height="300">
        <el-table-column prop="feeType" label="费用类型" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.feeType }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="feeAmount" label="金额" width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.feeAmount) }}
          </template>
        </el-table-column>
        <el-table-column prop="applyDate" label="申请日期" width="110" />
        <el-table-column prop="payDate" label="缴费日期" width="110" />
        <el-table-column prop="status" label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 'paid' ? 'success' : 'warning'" size="small">
              {{ row.status === 'paid' ? '已缴费' : '已申请' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" show-overflow-tooltip />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openOfficialFeeDialog(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="deleteOfficialFee(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
    
    <el-dialog v-model="officialFeeFormDialogVisible" :title="officialFeeForm.id ? '编辑官费' : '新增官费'" width="450px">
      <el-form ref="officialFeeFormRef" :model="officialFeeForm" :rules="officialFeeRules" label-width="80px">
        <el-form-item label="费用类型" prop="feeType">
          <el-select v-model="officialFeeForm.feeType" placeholder="请选择" style="width: 100%">
            <el-option label="诉讼费" value="诉讼费" />
            <el-option label="保全费" value="保全费" />
            <el-option label="执行费" value="执行费" />
            <el-option label="公告费" value="公告费" />
            <el-option label="评估费" value="评估费" />
            <el-option label="拍卖费" value="拍卖费" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="金额" prop="feeAmount">
          <el-input-number v-model="officialFeeForm.feeAmount" :precision="2" :min="0" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="申请日期" prop="applyDate">
          <el-date-picker v-model="officialFeeForm.applyDate" type="date" placeholder="选择申请日期" style="width: 100%" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="缴费日期">
          <el-date-picker v-model="officialFeeForm.payDate" type="date" placeholder="选择缴费日期" style="width: 100%" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="officialFeeForm.status">
            <el-radio value="applied">已申请</el-radio>
            <el-radio value="paid">已缴费</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="officialFeeForm.remark" type="textarea" :rows="2" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="officialFeeFormDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitOfficialFee" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="expectedPaymentDialogVisible" title="登记预计还款" width="500px">
      <el-form :model="expectedPaymentForm" :rules="expectedPaymentRules" ref="expectedPaymentFormRef" label-width="100px" :validate-on-rule-change="false">
        <el-form-item label="预计金额" prop="amount">
          <el-input-number v-model="expectedPaymentForm.amount" :precision="2" :min="0" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="预计日期" prop="expectedDate">
          <el-date-picker v-model="expectedPaymentForm.expectedDate" type="date" placeholder="选择预计还款日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="还款方式">
          <el-select v-model="expectedPaymentForm.paymentMethod" placeholder="请选择" style="width: 100%">
            <el-option v-for="item in dictStore.getDictOptions('payment_method')" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="expectedPaymentForm.remark" type="textarea" :rows="2" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="expectedPaymentDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleExpectedPayment" :loading="expectedPaymentLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="planPaymentDialogVisible" title="登记方案还款" width="600px">
      <el-form :model="planPaymentForm" :rules="planPaymentRules" ref="planPaymentFormRef" label-width="100px" :validate-on-rule-change="false">
        <el-form-item label="方案名称" prop="planName">
          <el-input v-model="planPaymentForm.planName" placeholder="请输入方案名称" />
        </el-form-item>
        <el-form-item label="分期期数" prop="installments">
          <el-input-number v-model="planPaymentForm.installments" :min="1" :max="36" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="每期金额" prop="amountPerPeriod">
          <el-input-number v-model="planPaymentForm.amountPerPeriod" :precision="2" :min="0" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="首期日期" prop="firstPaymentDate">
          <el-date-picker v-model="planPaymentForm.firstPaymentDate" type="date" placeholder="选择首期还款日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="还款方式">
          <el-select v-model="planPaymentForm.paymentMethod" placeholder="请选择" style="width: 100%">
            <el-option v-for="item in dictStore.getDictOptions('payment_method')" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="方案说明">
          <el-input v-model="planPaymentForm.description" type="textarea" :rows="3" placeholder="请输入方案说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="planPaymentDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handlePlanPayment" :loading="planPaymentLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="noteDialogVisible" title="添加笔记" width="500px">
      <el-form :model="noteForm" :rules="noteRules" ref="noteFormRef" label-width="80px" :validate-on-rule-change="false">
        <el-form-item label="笔记内容" prop="content">
          <el-input v-model="noteForm.content" type="textarea" :rows="4" placeholder="请输入笔记内容" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="noteDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleNote" :loading="noteLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="calculatorDialogVisible" title="还款计算器" width="500px">
      <el-form :model="calculatorForm" label-width="100px">
        <el-form-item label="欠款本金">
          <el-input-number v-model="calculatorForm.principal" :precision="2" :min="0" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="年化利率(%)">
          <el-input-number v-model="calculatorForm.rate" :precision="4" :min="0" :max="100" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="逾期天数">
          <el-input-number v-model="calculatorForm.days" :min="0" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="违约金">
          <el-input-number v-model="calculatorForm.penalty" :precision="2" :min="0" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-divider />
        <el-form-item label="应收利息">
          <span style="color: #E6A23C; font-weight: 600; font-size: 16px">{{ formatMoney(calculatorResult.interest) }}</span>
        </el-form-item>
        <el-form-item label="还款总额">
          <span style="color: #F56C6C; font-weight: 600; font-size: 18px">{{ formatMoney(calculatorResult.total) }}</span>
        </el-form-item>
      </el-form>
    </el-dialog>
    
    <el-dialog v-model="visitDialogVisible" title="外访派单" width="750px">
      <el-form :model="visitForm" :rules="visitRules" ref="visitFormRef" label-width="100px" :validate-on-rule-change="false">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="案件编号">
              <el-input :value="caseData?.caseNo" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="客户姓名">
              <el-input :value="caseData?.debtorName" disabled />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="指派外访员" prop="handlerId">
          <div class="visitor-selector-wrapper">
            <OrgSelector 
              v-model="visitForm.handlerId"
              role-type="visit_collector"
              :show-selected="false"
              @change="onVisitorSelect"
            />
            <div v-if="selectedVisitor" class="selected-visitor-info">
              <el-tag type="success" size="large">
                <el-icon><User /></el-icon>
                {{ selectedVisitor.realName }} 
                <span v-if="selectedVisitor.deptName">({{ selectedVisitor.deptName }})</span>
              </el-tag>
            </div>
          </div>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="地址类型" prop="addressType">
              <el-select v-model="visitForm.addressType" placeholder="请选择地址类型" style="width: 100%" @change="onAddressTypeChange">
                <el-option 
                  v-for="addr in availableAddresses" 
                  :key="addr.id" 
                  :label="addr.label" 
                  :value="addr.id" 
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="外访目的" prop="visitPurpose">
              <el-select v-model="visitForm.visitPurpose" placeholder="请选择外访目的" style="width: 100%">
                <el-option label="核实居住情况" value="核实居住情况" />
                <el-option label="催收欠款" value="催收欠款" />
                <el-option label="送达通知" value="送达通知" />
                <el-option label="调查财产" value="调查财产" />
                <el-option label="协商还款" value="协商还款" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="所在地区">
          <el-input :value="visitForm.region" disabled placeholder="选择地址类型后自动填充" />
        </el-form-item>
        <el-form-item label="详细地址">
          <el-input :value="visitForm.detailAddress" disabled placeholder="选择地址类型后自动填充" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="visitForm.remark" type="textarea" :rows="2" placeholder="请输入备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visitDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleVisit" :loading="visitLoading">提交审批</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="lawsuitDialogVisible" title="起诉申请" width="500px">
      <el-form :model="lawsuitForm" ref="lawsuitFormRef" label-width="100px" :validate-on-rule-change="false">
        <el-form-item label="案件编号">
          <el-input :value="caseData?.caseNo" disabled />
        </el-form-item>
        <el-form-item label="客户姓名">
          <el-input :value="caseData?.debtorName" disabled />
        </el-form-item>
        <el-form-item label="欠款金额">
          <el-input :value="formatMoney(caseData?.debtAmount)" disabled />
        </el-form-item>
        <el-form-item label="贷款发放地区">
          <el-input :value="formatCaseArea(caseData?.caseArea)" disabled />
        </el-form-item>
        <el-form-item label="紧急程度" prop="urgentLevel">
          <el-select v-model="lawsuitForm.urgentLevel" placeholder="请选择紧急程度" style="width: 100%">
            <el-option label="P0 - 最高优先级" value="P0" />
            <el-option label="P1 - 高优先级" value="P1" />
            <el-option label="P2 - 中优先级" value="P2" />
            <el-option label="P3 - 低优先级" value="P3" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="lawsuitDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleLawsuit" :loading="lawsuitLoading">提交</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="reductionDialogVisible" title="申请减免" width="500px">
      <el-form :model="reductionForm" :rules="reductionRules" ref="reductionFormRef" label-width="100px" :validate-on-rule-change="false">
        <el-form-item label="案件编号">
          <el-input :value="caseData?.caseNo" disabled />
        </el-form-item>
        <el-form-item label="客户姓名">
          <el-input :value="caseData?.debtorName" disabled />
        </el-form-item>
        <el-form-item label="欠款金额">
          <el-input :value="formatMoney(caseData?.debtAmount)" disabled />
        </el-form-item>
        <el-form-item label="减免类型" prop="reductionType">
          <el-select v-model="reductionForm.reductionType" placeholder="请选择减免类型" style="width: 100%">
            <el-option v-for="item in dictStore.getDictOptions('reduction_type')" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="减免金额" prop="reductionAmount">
          <el-input-number v-model="reductionForm.reductionAmount" :precision="2" :min="0" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="减免原因" prop="reductionReason">
          <el-input v-model="reductionForm.reductionReason" type="textarea" :rows="3" placeholder="请输入减免原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reductionDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleReduction" :loading="reductionLoading">提交</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showRelatedCases" title="关联案件" width="900px" destroy-on-close>
      <div class="related-cases-content">
        <div v-if="sameProjectCases.length > 0" class="related-section">
          <div class="section-header">
            <el-tag type="primary" size="small">本项目其他案件</el-tag>
            <span class="section-count">共 {{ sameProjectCases.length }} 笔</span>
          </div>
          <el-table :data="sameProjectCases" border stripe size="small" max-height="200">
            <el-table-column prop="caseNo" label="案件编号" min-width="140" />
            <el-table-column prop="debtAmount" label="欠款金额" min-width="100" align="right">
              <template #default="{ row }">
                {{ formatMoney(row.debtAmount) }}
              </template>
            </el-table-column>
            <el-table-column prop="caseStatus" label="案件状态" min-width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.caseStatus)" size="small">
                  {{ getStatusText(row.caseStatus) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="currentHandlerName" label="催收员" min-width="80">
              <template #default="{ row }">
                {{ row.currentHandlerName || '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="overdueDays" label="逾期天数" min-width="80" align="center" />
            <el-table-column label="操作" min-width="60" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="goToCase(row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <div v-if="otherProjectCasesList.length > 0" class="related-section">
          <div class="section-header">
            <el-tag type="warning" size="small">其他项目案件</el-tag>
            <span class="section-count">共 {{ otherProjectCasesList.length }} 笔</span>
          </div>
          <el-table :data="otherProjectCasesList" border stripe size="small" max-height="200">
            <el-table-column prop="caseNo" label="案件编号" min-width="140" />
            <el-table-column prop="projectName" label="所属项目" min-width="120">
              <template #default="{ row }">
                <el-tag type="info" size="small">{{ row.projectName }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="debtAmount" label="欠款金额" min-width="100" align="right">
              <template #default="{ row }">
                {{ formatMoney(row.debtAmount) }}
              </template>
            </el-table-column>
            <el-table-column prop="caseStatus" label="案件状态" min-width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.caseStatus)" size="small">
                  {{ getStatusText(row.caseStatus) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="currentHandlerName" label="催收员" min-width="80">
              <template #default="{ row }">
                {{ row.currentHandlerName || '-' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" min-width="60" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="goToCase(row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <el-empty v-if="sameProjectCases.length === 0 && otherProjectCasesList.length === 0" description="暂无关联案件" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, ArrowRight, ArrowLeft, Document, User, Flag, Avatar, UploadFilled, Close, View, Hide, DocumentCopy } from '@element-plus/icons-vue'
import { useTabsStore, useDictStore } from '@/store'
import request from '@/utils/request'
import { regionData } from '@/utils/region'
import OrgSelector from '@/components/OrgSelector.vue'
import StatusFlow from './components/StatusFlow.vue'
import log from '@/utils/log'

const route = useRoute()
const router = useRouter()
const tabsStore = useTabsStore()
const dictStore = useDictStore()
const loading = ref(false)
const showIdCard = ref(false)
const caseData = ref(null)
const infoCardRef = ref(null)
const infoCardHeight = ref(0)
const followFormCardRef = ref(null)
const followFormCardHeight = ref(0)
const followList = ref([])
const historyTab = ref('call')
const followHistoryTab = ref('call')
const operateTab = ref('follow')
const submitLoading = ref(false)
const extFieldsExpanded = ref(false)
const extFieldsDialogVisible = ref(false)
const loanInfoDialogVisible = ref(false)
const showRelatedCases = ref(false)
const relatedCasesList = ref([])
const sameProjectCases = computed(() => {
  const currentId = caseData.value?.id
  const currentProjectId = caseData.value?.projectId
  return relatedCasesList.value.filter(c => c.id !== currentId && c.projectId === currentProjectId)
})
const otherProjectCasesList = computed(() => {
  const currentId = caseData.value?.id
  return relatedCasesList.value.filter(c => c.id !== currentId && c.projectId !== caseData.value?.projectId)
})
const relatedCasesCount = computed(() => sameProjectCases.value.length + otherProjectCasesList.value.length)
const caseIdList = ref([])
const currentCaseIndex = ref(0)
const hasPrevCase = computed(() => currentCaseIndex.value > 0)
const hasNextCase = computed(() => currentCaseIndex.value < caseIdList.value.length - 1)

const getCaseCardClass = computed(() => {
  if (!caseData.value) return ''
  const category = caseData.value.caseCategory
  const status = caseData.value.caseStatus
  
  if (status === 2) return 'card-status-settled'
  if (category === 'A类') return 'card-category-a'
  if (category === 'B类') return 'card-category-b'
  if (category === 'C类') return 'card-category-c'
  if (category === 'D类') return 'card-category-d'
  return ''
})

const expectedPaymentDialogVisible = ref(false)
const expectedPaymentLoading = ref(false)
const expectedPaymentFormRef = ref(null)
const expectedPaymentForm = reactive({
  amount: 0,
  expectedDate: '',
  paymentMethod: '',
  remark: ''
})
const expectedPaymentRules = {
  amount: [{ required: true, message: '请输入预计金额', trigger: 'blur' }],
  expectedDate: [{ required: true, message: '请选择预计日期', trigger: 'change' }]
}

const visitDialogVisible = ref(false)
const visitLoading = ref(false)
const visitFormRef = ref(null)
const visitorList = ref([])
const selectedVisitor = ref(null)
const visitForm = reactive({
  handlerId: null,
  handlerName: '',
  addressType: '',
  addressId: null,
  province: '',
  city: '',
  district: '',
  region: '',
  detailAddress: '',
  fullAddress: '',
  visitPurpose: '',
  remark: ''
})
const visitRules = {
  handlerId: [{ required: true, message: '请选择外访员', trigger: 'change' }],
  addressType: [{ required: true, message: '请选择地址类型', trigger: 'change' }],
  visitPurpose: [{ required: true, message: '请选择外访目的', trigger: 'change' }]
}

const availableAddresses = computed(() => {
  const addresses = []
  if (addressList.value && addressList.value.length > 0) {
    addressList.value.forEach(addr => {
      const region = [addr.province, addr.city, addr.district].filter(Boolean).join('')
      addresses.push({
        id: addr.id,
        label: addr.addressType || '其他地址',
        province: addr.province || '',
        city: addr.city || '',
        district: addr.district || '',
        region: region,
        detailAddress: addr.address || '',
        fullAddress: region + (addr.address || ''),
        isValid: addr.isValid
      })
    })
  }
  if (caseData.value?.debtorAddress) {
    addresses.push({
      id: 'debtor',
      label: '户籍地址',
      province: '',
      city: '',
      district: '',
      region: '',
      detailAddress: caseData.value.debtorAddress,
      fullAddress: caseData.value.debtorAddress
    })
  }
  return addresses
})

const onAddressTypeChange = (id) => {
  const selected = availableAddresses.value.find(addr => addr.id === id)
  if (selected) {
    visitForm.addressId = selected.id
    visitForm.province = selected.province
    visitForm.city = selected.city
    visitForm.district = selected.district
    visitForm.region = selected.region
    visitForm.detailAddress = selected.detailAddress
    visitForm.fullAddress = selected.fullAddress
  }
}

const lawsuitDialogVisible = ref(false)
const lawsuitLoading = ref(false)
const lawsuitFormRef = ref(null)
const lawsuitForm = reactive({
  urgentLevel: 'P2'
})

const officialFeeDialogVisible = ref(false)
const officialFeeFormDialogVisible = ref(false)
const officialFeeList = ref([])
const officialFeeTotal = ref(0)
const officialFeeFormRef = ref(null)
const officialFeeForm = reactive({
  id: null,
  feeType: '',
  feeAmount: 0,
  applyDate: '',
  payDate: '',
  status: 'applied',
  remark: ''
})
const officialFeeRules = {
  feeType: [{ required: true, message: '请选择费用类型', trigger: 'change' }],
  feeAmount: [{ required: true, message: '请输入金额', trigger: 'blur' }],
  applyDate: [{ required: true, message: '请选择申请日期', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
}

const reductionDialogVisible = ref(false)
const reductionLoading = ref(false)
const reductionFormRef = ref(null)
const reductionForm = reactive({
  reductionType: '',
  reductionAmount: 0,
  reductionReason: ''
})
const reductionRules = {
  reductionType: [{ required: true, message: '请选择减免类型', trigger: 'change' }],
  reductionAmount: [{ required: true, message: '请输入减免金额', trigger: 'blur' }],
  reductionReason: [{ required: true, message: '请输入减免原因', trigger: 'blur' }]
}

const planPaymentDialogVisible = ref(false)
const planPaymentLoading = ref(false)
const planPaymentFormRef = ref(null)
const planPaymentForm = reactive({
  planName: '',
  installments: 1,
  amountPerPeriod: 0,
  firstPaymentDate: '',
  paymentMethod: '',
  description: ''
})
const planPaymentRules = {
  planName: [{ required: true, message: '请输入方案名称', trigger: 'blur' }],
  installments: [{ required: true, message: '请输入分期期数', trigger: 'blur' }],
  amountPerPeriod: [{ required: true, message: '请输入每期金额', trigger: 'blur' }],
  firstPaymentDate: [{ required: true, message: '请选择首期日期', trigger: 'change' }]
}

const noteDialogVisible = ref(false)
const noteLoading = ref(false)
const noteFormRef = ref(null)
const noteForm = reactive({
  content: ''
})
const noteRules = {
  content: [{ required: true, message: '请输入笔记内容', trigger: 'blur' }]
}

const calculatorDialogVisible = ref(false)
const calculatorForm = reactive({
  principal: 0,
  rate: 0,
  days: 0,
  penalty: 0
})
const calculatorResult = computed(() => {
  const interest = calculatorForm.principal * (calculatorForm.rate / 100) * calculatorForm.days / 365
  const total = calculatorForm.principal + interest + calculatorForm.penalty
  return { interest, total }
})

const activeTab = ref('contacts')
const contactList = ref([])
const addressList = ref([])
const logList = ref([])
const hasPendingVisit = ref(false)
const loadedTabs = new Set()

const contactDialogVisible = ref(false)
const addressDialogVisible = ref(false)
const classifyDialogVisible = ref(false)
const commissionDialogVisible = ref(false)
const classifyForm = reactive({
  caseCategory: ''
})
const currentPayment = ref(null)
const commissionList = ref([])
const commissionUserList = ref([])
const commissionLoading = ref(false)

const totalCommissionRate = computed(() => {
  return commissionList.value.reduce((sum, item) => sum + (item.commissionRate || 0), 0).toFixed(2)
})

const projectCommission = ref({
  commissionRate: 0,
  lawsuitCommissionReduce: 0,
  commissionRules: [],
  interestCommissionEnabled: 0,
  interestCommissionRate: 0
})

const commissionCalcMode = ref('combined')

const actualCommissionRate = computed(() => {
  let rate = projectCommission.value.commissionRate || 0
  if (currentPayment.value?.isLawsuit) {
    rate -= (projectCommission.value.lawsuitCommissionReduce || 0)
  }
  return Math.max(0, rate).toFixed(2)
})

const principalCommission = computed(() => {
  if (!currentPayment.value) return 0
  const principalAmount = parseFloat(currentPayment.value.principalAmount) || 0
  return (principalAmount * parseFloat(actualCommissionRate.value) / 100).toFixed(2)
})

const interestCommission = computed(() => {
  if (!currentPayment.value) return 0
  const interestAmount = parseFloat(currentPayment.value.interestAmount) || 0
  const interestRate = projectCommission.value.interestCommissionRate || 0
  return (interestAmount * interestRate / 100).toFixed(2)
})

const totalCommissionAmount = computed(() => {
  if (!currentPayment.value) return 0
  
  if (commissionCalcMode.value === 'separated' && projectCommission.value.interestCommissionEnabled) {
    return (parseFloat(principalCommission.value) + parseFloat(interestCommission.value)).toFixed(2)
  } else {
    return (parseFloat(currentPayment.value.paymentAmount) * parseFloat(actualCommissionRate.value) / 100).toFixed(2)
  }
})

const commissionMode = ref('single')
const singleCommission = ref({
  userId: null,
  commissionAmount: 0
})

const multiCommissionTotal = computed(() => {
  return commissionList.value.reduce((sum, item) => sum + (parseFloat(item.commissionAmount) || 0), 0).toFixed(2)
})

const followFormRef = ref(null)
const paymentFormRef = ref(null)
const paymentLoading = ref(false)
const archiveList = ref([])
const fileList = ref([])
const voucherFileList = ref([])
const paymentHistoryList = ref([])
const archiveCategory = ref('')

const confirmedPaymentStats = computed(() => {
  const confirmedPayments = paymentHistoryList.value.filter(p => p.verifyStatus === 1)
  const totalAmount = confirmedPayments.reduce((sum, p) => sum + (parseFloat(p.paymentAmount) || 0), 0)
  const principalAmount = confirmedPayments.reduce((sum, p) => sum + (parseFloat(p.principalAmount) || 0), 0)
  const interestAmount = confirmedPayments.reduce((sum, p) => sum + (parseFloat(p.interestAmount) || 0), 0)
  const penaltyAmount = confirmedPayments.reduce((sum, p) => sum + (parseFloat(p.penaltyAmount) || 0), 0)
  const settledCount = confirmedPayments.filter(p => p.isSettled === 1).length
  return {
    count: confirmedPayments.length,
    totalAmount,
    principalAmount,
    interestAmount,
    penaltyAmount,
    settledCount
  }
})

const filteredArchiveList = computed(() => {
  if (!archiveCategory.value) return archiveList.value
  return archiveList.value.filter(item => item.category === archiveCategory.value)
})

const callHistoryList = computed(() => {
  return followList.value.filter(item => {
    const type = item.followType
    return ['电话', '短信', '微信', '本人', '三方', '五联', '修复', '单位', '户籍'].includes(type) ||
           type?.includes('系统生成') || type?.includes('历史催记导入')
  })
})

const visitHistoryList = computed(() => {
  return followList.value.filter(item => {
    const type = item.followType
    return type === '外访' || type?.includes('外访')
  })
})

const followForm = reactive({
  followType: '',
  followCategory: '',
  followResult: '',
  contactId: '',
  contactName: '',
  contactRelation: '',
  contactPhone: '',
  callDuration: 0,
  followContent: '',
  nextFollowTime: ''
})

const followRules = {
  followType: [{ required: true, message: '请选择跟进方式', trigger: 'change' }],
  followCategory: [{ required: true, message: '请选择跟进类型', trigger: 'change' }],
  followResult: [{ required: true, message: '请选择跟进结果', trigger: 'change' }],
  contactId: [{ required: true, message: '请选择联系人', trigger: 'change' }],
  contactPhone: [{ required: true, message: '请输入联系电话', trigger: 'blur' }],
  followContent: [{ required: true, message: '请输入跟进内容', trigger: 'blur' }]
}

const paymentForm = reactive({
  paymentType: '',
  amount: 0,
  paymentMethod: '',
  paymentDate: '',
  principalAmount: 0,
  interestAmount: 0,
  penaltyAmount: 0,
  lawsuitFee: 0,
  paymentVoucher: '',
  remark: '',
  isSettled: 0,
  commissionUserId: null,
  commissionUserName: ''
})

const paymentRules = {
  paymentType: [{ required: true, message: '请选择还款类型', trigger: 'change' }],
  paymentMethod: [{ required: true, message: '请选择还款方式', trigger: 'change' }],
  paymentDate: [{ required: true, message: '请选择还款日期', trigger: 'change' }],
  principalAmount: [{ required: true, message: '请输入抵扣本金', trigger: 'blur' }],
  paymentVoucher: [{ required: true, message: '请上传还款凭证', trigger: 'change' }]
}

const initFollowForm = () => {
  followForm.followType = ''
  followForm.followCategory = ''
  followForm.followResult = ''
  followForm.contactId = ''
  followForm.contactName = ''
  followForm.contactRelation = ''
  followForm.contactPhone = ''
  followForm.callDuration = 0
  followForm.followContent = ''
  followForm.nextFollowTime = ''
}

const contactForm = reactive({
  id: null,
  contactName: '',
  contactRelation: '',
  contactPhone: '',
  isPrimary: 0,
  remark: ''
})

const contactFormRef = ref(null)

const contactRules = {
  contactName: [
    { required: true, message: '请输入联系人姓名', trigger: 'blur' }
  ],
  contactPhone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号必须为11位数字且以1开头', trigger: 'blur' }
  ]
}

const addressForm = reactive({
  id: null,
  addressType: '',
  region: [],
  address: '',
  isValid: 1,
  remark: ''
})

const addressFormRef = ref(null)

const addressRules = {
  addressType: [{ required: true, message: '请选择地址类型', trigger: 'change' }],
  region: [{ required: true, message: '请选择所在地区', trigger: 'change', type: 'array' }],
  address: [{ required: true, message: '请输入详细地址', trigger: 'blur' }]
}

const amountKeywords = ['金额', '费用', '本金', '利息', '罚息', '违约金', '欠款', '还款', '余额', '价格', '成本']
const dateKeywords = ['日期', '时间', '到期', '开始', '结束', '生效', '失效', '创建', '更新']
const phoneKeywords = ['电话', '手机', '联系方式', '座机', '传真']
const idCardKeywords = ['身份证', '证件号', '执照号']

const isAmountField = (fieldName) => {
  return amountKeywords.some(k => fieldName.includes(k))
}

const isDateField = (fieldName) => {
  return dateKeywords.some(k => fieldName.includes(k))
}

const isPhoneField = (fieldName) => {
  return phoneKeywords.some(k => fieldName.includes(k))
}

const isIdCardField = (fieldName) => {
  return idCardKeywords.some(k => fieldName.includes(k))
}

const getFieldType = (fieldName) => {
  if (isAmountField(fieldName)) return '金额信息'
  if (isDateField(fieldName)) return '日期信息'
  if (isPhoneField(fieldName)) return '联系方式'
  if (isIdCardField(fieldName)) return '证件信息'
  return '其他信息'
}

const groupedExtFields = computed(() => {
  if (!caseData.value || !caseData.value.extFields) return {}
  
  const groups = {}
  Object.entries(caseData.value.extFields).forEach(([key, value]) => {
    const type = getFieldType(key)
    if (!groups[type]) {
      groups[type] = {}
    }
    groups[type][key] = value
  })
  
  const orderedGroups = {}
  const typeOrder = ['金额信息', '日期信息', '联系方式', '证件信息', '其他信息']
  typeOrder.forEach(type => {
    if (groups[type]) {
      orderedGroups[type] = groups[type]
    }
  })
  
  return orderedGroups
})

const calculatedOverdueDays = computed(() => {
  if (!caseData.value || !caseData.value.overdueStartDate) return 0
  const startDate = new Date(caseData.value.overdueStartDate)
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  startDate.setHours(0, 0, 0, 0)
  const diffTime = today.getTime() - startDate.getTime()
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
  return Math.max(0, diffDays)
})

const calculatedInterest = computed(() => {
  if (!caseData.value) return 0
  const principal = Number(caseData.value.debtPrincipal) || 0
  const annualRate = Number(caseData.value.annualRate) || 0
  const overdueDays = calculatedOverdueDays.value
  
  if (principal > 0 && annualRate > 0 && overdueDays > 0) {
    return principal * annualRate / 100 * overdueDays / 365
  }
  return Number(caseData.value.debtInterest) || 0
})

const totalDebtAmount = computed(() => {
  if (!caseData.value) return 0
  const principal = Number(caseData.value.debtPrincipal) || 0
  const interest = calculatedInterest.value
  const penalty = Number(caseData.value.debtPenalty) || 0
  const other = Number(caseData.value.debtOther) || 0
  return principal + interest + penalty + other
})

const formatMoney = (value) => {
  if (!value && value !== 0) return '-'
  const num = Number(value)
  if (isNaN(num)) return value
  return '¥' + num.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

const formatCaseArea = (value) => {
  if (!value) return '-'
  return value
}

const formatDate = (value) => {
  if (!value) return '-'
  if (typeof value === 'string' && value.match(/^\d{4}-\d{2}-\d{2}/)) {
    return value.split('T')[0].split(' ')[0]
  }
  return value
}

const formatDateTime = (datetime) => {
  if (!datetime) return '-'
  const d = new Date(datetime)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hour = String(d.getHours()).padStart(2, '0')
  const minute = String(d.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hour}:${minute}`
}

const maskIdCard = (idCard) => {
  if (!idCard || idCard.length < 8) return idCard || '-'
  return idCard.substring(0, 4) + '**********' + idCard.substring(idCard.length - 4)
}

const copyToClipboard = (text, label) => {
  if (!text) {
    ElMessage.warning(`${label}为空`)
    return
  }
  const textarea = document.createElement('textarea')
  textarea.value = text
  textarea.style.position = 'fixed'
  textarea.style.left = '-9999px'
  document.body.appendChild(textarea)
  textarea.select()
  try {
    document.execCommand('copy')
    ElMessage.success(`${label}已复制`)
  } catch (err) {
    ElMessage.error('复制失败')
  }
  document.body.removeChild(textarea)
}

const getStatusType = (status) => {
  const types = { 0: 'info', 1: 'warning', 2: 'success', 3: 'danger', 4: 'danger' }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = { 0: '待分配', 1: '催收中', 2: '已结案', 3: '已核销', 4: '停催' }
  return texts[status] || '未知'
}

const getLawsuitStatusText = (status) => {
  const map = { 0: '未起诉', 1: '立案申请', 2: '已立案', 3: '审理中', 4: '已判决', 5: '执行中', 6: '已结案' }
  return map[status] || '未起诉'
}

const getLawsuitStatusType = (status) => {
  const map = { 0: 'info', 1: 'warning', 2: 'primary', 3: 'primary', 4: 'success', 5: 'danger', 6: 'info' }
  return map[status] || 'info'
}

const getFollowStatusText = (row) => {
  if (!row.lastFollowTime) {
    return '未跟进'
  }
  const lastTime = new Date(row.lastFollowTime)
  const now = new Date()
  const diffDays = Math.floor((now - lastTime) / (1000 * 60 * 60 * 24))
  if (diffDays > 7) {
    return '跟进警告'
  }
  return '正常跟进'
}

const getFollowStatusType = (row) => {
  if (!row.lastFollowTime) {
    return 'danger'
  }
  const lastTime = new Date(row.lastFollowTime)
  const now = new Date()
  const diffDays = Math.floor((now - lastTime) / (1000 * 60 * 60 * 24))
  if (diffDays > 7) {
    return 'warning'
  }
  return 'success'
}

const getFollowResultType = (result) => {
  const typeMap = {
    '接通': 'success',
    '未接通': 'info',
    '关机': 'warning',
    '空号': 'danger',
    '承诺还款': 'success',
    '拒绝还款': 'danger',
    '部分还款': 'warning',
    '协商中': 'primary',
    '其他': 'info'
  }
  return typeMap[result] || 'info'
}

const getLogTypeStyle = (logType) => {
  const typeMap = {
    '跟进': 'primary',
    '还款': 'success',
    '外访': 'warning',
    '分配': 'info',
    '状态变更': 'warning',
    '起诉': 'danger',
    '结案': 'success'
  }
  return typeMap[logType] || 'info'
}

const getNavData = () => {
  try {
    const navData = sessionStorage.getItem('caseNavList')
    if (navData) {
      const data = JSON.parse(navData)
      if (data.timestamp && Date.now() - data.timestamp < 3600000) {
        return data
      }
    }
  } catch (e) {}
  return null
}

const fetchData = async () => {
  const caseId = route.params.id
  if (!caseId) {
    ElMessage.error('案件ID不存在')
    return
  }
  
  const navData = getNavData()
  if (navData) {
    caseIdList.value = navData.caseIds || []
    currentCaseIndex.value = navData.index || 0
  }
  
  loading.value = true
  contactList.value = []
  addressList.value = []
  logList.value = []
  loadedTabs.clear()
  
  try {
    const res = await request({ url: `/case/${caseId}`, method: 'get' })
    if (res.code === 0) {
      caseData.value = res.data
      followList.value = res.data.followList || []
      paymentHistoryList.value = res.data.paymentRecords || []
      archiveList.value = res.data.archiveFiles || []
      initFollowForm()
      checkPendingVisit()
      loadTabData(activeTab.value)
      fetchRelatedCases()
      fetchCommissionUserList()
      
      if (res.data.debtorName && route.query.name !== res.data.debtorName) {
        router.replace({ 
          path: route.path, 
          query: { name: res.data.debtorName } 
        })
      }
    } else {
      ElMessage.error(res.message || '获取案件详情失败')
    }
  } catch (e) {
    log.error('获取案件详情失败', e)
    ElMessage.error('获取案件详情失败')
  } finally {
    loading.value = false
  }
}

const fetchCommissionUserList = async () => {
  if (commissionUserList.value.length > 0) return
  try {
    const res = await request({
      url: '/user/list',
      method: 'get',
      params: { pageSize: 1000 }
    })
    commissionUserList.value = res.data?.list || res.data || []
    const currentUser = commissionUserList.value.find(u => u.id === userStore.userInfo?.id)
    if (currentUser && !paymentForm.commissionUserId) {
      paymentForm.commissionUserId = currentUser.id
      paymentForm.commissionUserName = currentUser.realName
    }
  } catch (e) {
    log.error('获取催收员列表失败', e)
  }
}

const fetchRelatedCases = async () => {
  if (!caseData.value?.debtorIdCard) return
  try {
    const res = await request({
      url: '/case/related-cases',
      method: 'get',
      params: {
        idCard: caseData.value.debtorIdCard
      }
    })
    if (res.code === 0) {
      relatedCasesList.value = res.data.list || []
    }
  } catch (e) {
    log.error('获取关联案件失败', e)
  }
}

const goToCase = (row) => {
  showRelatedCases.value = false
  router.push(`/collection/case/${row.id}`)
}

const updateInfoCardHeight = () => {
  if (infoCardRef.value) {
    infoCardHeight.value = infoCardRef.value.offsetHeight
  }
}

const updateFollowFormCardHeight = () => {
  if (followFormCardRef.value) {
    followFormCardHeight.value = followFormCardRef.value.offsetHeight
  }
}

const loadTabData = (tabName) => {
  if (loadedTabs.has(tabName)) return
  loadedTabs.add(tabName)
  
  switch (tabName) {
    case 'contacts':
      fetchContacts()
      break
    case 'addresses':
      fetchAddresses()
      break
    case 'logs':
      fetchLogs()
      break
  }
}

const checkPendingVisit = async () => {
  try {
    const res = await request({
      url: '/workflow/order/check-pending',
      method: 'get',
      params: { caseId: caseData.value.id, orderType: 'visit' }
    })
    if (res.code === 0) {
      hasPendingVisit.value = res.data.hasPending
    }
  } catch (e) {
    log.error('检查待处理外访失败', e)
  }
}

const fetchContacts = async () => {
  try {
    const res = await request({ url: `/case/${caseData.value.id}/contacts`, method: 'get' })
    if (res.code === 0) {
      const contacts = res.data || []
      if (caseData.value.debtorPhone) {
        contacts.unshift({
          id: -1,
          contactName: caseData.value.debtorName,
          contactRelation: '本人',
          contactPhone: caseData.value.debtorPhone,
          isPrimary: true,
          isSelf: true,
          remark: ''
        })
      }
      contactList.value = contacts
    }
  } catch (e) {
    log.error('获取联系人失败', e)
  }
}

const fetchAddresses = async () => {
  try {
    const res = await request({ url: `/case/${caseData.value.id}/addresses`, method: 'get' })
    if (res.code === 0) {
      const addresses = res.data || []
      if (caseData.value.debtorAddress) {
        addresses.unshift({
          id: -1,
          addressType: '居住地址',
          address: caseData.value.debtorAddress,
          province: '',
          city: '',
          district: '',
          isValid: true,
          isSelf: true,
          remark: ''
        })
      }
      addressList.value = addresses
    }
  } catch (e) {
    log.error('获取地址失败', e)
  }
}

const fetchLogs = async () => {
  try {
    const res = await request({ url: `/case/${caseData.value.id}/logs`, method: 'get' })
    if (res.code === 0) {
      logList.value = res.data
    }
  } catch (e) {
    log.error('获取日志失败', e)
  }
}

const openContactDialog = (row = null) => {
  if (row) {
    contactForm.id = row.id
    contactForm.contactName = row.contactName
    contactForm.contactRelation = row.contactRelation
    contactForm.contactPhone = row.contactPhone
    contactForm.isPrimary = row.isPrimary
    contactForm.remark = row.remark
  } else {
    contactForm.id = null
    contactForm.contactName = ''
    contactForm.contactRelation = ''
    contactForm.contactPhone = ''
    contactForm.isPrimary = 0
    contactForm.remark = ''
  }
  contactDialogVisible.value = true
}

const submitContact = async () => {
  if (!contactFormRef.value) return
  
  try {
    await contactFormRef.value.validate()
  } catch (e) {
    return
  }
  
  submitLoading.value = true
  try {
    if (contactForm.id) {
      await request({
        url: `/case/${caseData.value.id}/contacts/${contactForm.id}`,
        method: 'put',
        data: contactForm
      })
    } else {
      await request({
        url: `/case/${caseData.value.id}/contacts`,
        method: 'post',
        data: contactForm
      })
    }
    ElMessage.success('保存成功')
    contactDialogVisible.value = false
    fetchContacts()
  } catch (e) {
    log.error('保存联系人失败', e)
  } finally {
    submitLoading.value = false
  }
}

const deleteContact = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该联系人？', '提示', { type: 'warning' })
    await request({
      url: `/case/${caseData.value.id}/contacts/${row.id}`,
      method: 'delete'
    })
    ElMessage.success('删除成功')
    fetchContacts()
  } catch (e) {
    if (e !== 'cancel') log.error('删除联系人失败', e)
  }
}

const showOfficialFeeDetail = async () => {
  officialFeeDialogVisible.value = true
  await fetchOfficialFees()
}

const fetchOfficialFees = async () => {
  try {
    const res = await request({ url: `/case/${caseData.value.id}/official-fees`, method: 'get' })
    if (res.code === 0) {
      officialFeeList.value = res.data
      officialFeeTotal.value = res.totalAmount || 0
    }
  } catch (e) {
    log.error('获取官费列表失败', e)
  }
}

const openOfficialFeeDialog = (row = null) => {
  if (row) {
    officialFeeForm.id = row.id
    officialFeeForm.feeType = row.feeType
    officialFeeForm.feeAmount = row.feeAmount
    officialFeeForm.applyDate = row.applyDate
    officialFeeForm.payDate = row.payDate
    officialFeeForm.status = row.status
    officialFeeForm.remark = row.remark
  } else {
    officialFeeForm.id = null
    officialFeeForm.feeType = ''
    officialFeeForm.feeAmount = 0
    officialFeeForm.applyDate = ''
    officialFeeForm.payDate = ''
    officialFeeForm.status = 'applied'
    officialFeeForm.remark = ''
  }
  officialFeeFormDialogVisible.value = true
}

const submitOfficialFee = async () => {
  try {
    await officialFeeFormRef.value.validate()
  } catch {
    return
  }
  submitLoading.value = true
  try {
    if (officialFeeForm.id) {
      await request({
        url: `/case/${caseData.value.id}/official-fees/${officialFeeForm.id}`,
        method: 'put',
        data: officialFeeForm
      })
    } else {
      await request({
        url: `/case/${caseData.value.id}/official-fees`,
        method: 'post',
        data: officialFeeForm
      })
    }
    ElMessage.success('保存成功')
    officialFeeFormDialogVisible.value = false
    await fetchOfficialFees()
  } catch (e) {
    log.error('保存官费失败', e)
  } finally {
    submitLoading.value = false
  }
}

const deleteOfficialFee = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该记录？', '提示', { type: 'warning' })
    await request({
      url: `/case/${caseData.value.id}/official-fees/${row.id}`,
      method: 'delete'
    })
    ElMessage.success('删除成功')
    await fetchOfficialFees()
  } catch (e) {
    if (e !== 'cancel') log.error('删除官费失败', e)
  }
}

const openAddressDialog = (row = null) => {
  if (row) {
    addressForm.id = row.id
    addressForm.addressType = row.addressType
    addressForm.region = [row.province, row.city, row.district].filter(Boolean)
    addressForm.address = row.address
    addressForm.isValid = row.isValid
    addressForm.remark = row.remark
  } else {
    addressForm.id = null
    addressForm.addressType = ''
    addressForm.region = []
    addressForm.address = ''
    addressForm.isValid = 1
    addressForm.remark = ''
  }
  addressDialogVisible.value = true
}

const submitAddress = async () => {
  try {
    await addressFormRef.value.validate()
  } catch {
    return
  }
  submitLoading.value = true
  try {
    const data = {
      addressType: addressForm.addressType,
      province: addressForm.region[0] || '',
      city: addressForm.region[1] || '',
      district: addressForm.region[2] || '',
      address: addressForm.address,
      isValid: addressForm.isValid,
      remark: addressForm.remark
    }
    if (addressForm.id) {
      await request({
        url: `/case/${caseData.value.id}/addresses/${addressForm.id}`,
        method: 'put',
        data: data
      })
    } else {
      await request({
        url: `/case/${caseData.value.id}/addresses`,
        method: 'post',
        data: data
      })
    }
    ElMessage.success('保存成功')
    addressDialogVisible.value = false
    fetchAddresses()
  } catch (e) {
    log.error('保存地址失败', e)
  } finally {
    submitLoading.value = false
  }
}

const deleteAddress = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该地址？', '提示', { type: 'warning' })
    await request({
      url: `/case/${caseData.value.id}/addresses/${row.id}`,
      method: 'delete'
    })
    ElMessage.success('删除成功')
    fetchAddresses()
  } catch (e) {
    if (e !== 'cancel') log.error('删除地址失败', e)
  }
}

const showClassifyDialog = () => {
  classifyForm.caseCategory = caseData.value.caseCategory || ''
  classifyDialogVisible.value = true
}

const submitClassify = async () => {
  try {
    await request({
      url: `/case/${caseData.value.id}`,
      method: 'put',
      data: { case_category: classifyForm.caseCategory }
    })
    ElMessage.success('案件分类更新成功')
    classifyDialogVisible.value = false
    sessionStorage.setItem('case_list_need_refresh', '1')
    fetchData()
  } catch (e) {
    log.error('更新案件分类失败', e)
    ElMessage.error('更新失败')
  }
}

const previewVoucher = (url) => {
  if (url) {
    window.open(url, '_blank')
  }
}

const verifyPayment = async (row) => {
  try {
    await ElMessageBox.confirm('确认该还款有效且已入账？', '还款确认', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request({
      url: `/case/payment/${row.id}/verify`,
      method: 'post',
      data: { remark: '' }
    })
    ElMessage.success('还款确认成功')
    fetchPaymentHistory()
  } catch (e) {
    if (e !== 'cancel') {
      log.error('确认还款失败', e)
      ElMessage.error('确认失败')
    }
  }
}

const showCommissionDialog = async (row) => {
  currentPayment.value = row
  commissionList.value = []
  commissionMode.value = 'single'
  commissionCalcMode.value = 'combined'
  singleCommission.value = {
    userId: caseData.value.currentHandlerId,
    commissionAmount: 0
  }
  
  try {
    const res = await request({
      url: '/user/list',
      method: 'get',
      params: { pageSize: 1000 }
    })
    commissionUserList.value = res.data?.list || res.data || []
  } catch (e) {
    log.error('获取催收员列表失败', e)
    commissionUserList.value = []
  }
  
  try {
    const res = await request({
      url: `/case/payment/${row.id}/commissions`,
      method: 'get'
    })
    if (res.data && res.data.length > 0) {
      commissionList.value = res.data.map(item => ({
        userId: item.userId,
        userName: item.userName,
        commissionRate: parseFloat(item.commissionRate),
        commissionAmount: parseFloat(item.commissionAmount)
      }))
    }
  } catch (e) {
    log.error('获取提成记录失败', e)
  }
  
  try {
    const res = await request({
      url: `/project/${caseData.value.projectId}`,
      method: 'get'
    })
    if (res.code === 0 && res.data) {
      projectCommission.value.commissionRate = res.data.commissionRate || 0
      projectCommission.value.lawsuitCommissionReduce = res.data.lawsuitCommissionReduce || 0
      projectCommission.value.commissionRules = res.data.commissionRules || []
      projectCommission.value.interestCommissionEnabled = res.data.interestCommissionEnabled || 0
      projectCommission.value.interestCommissionRate = res.data.interestCommissionRate || 0
    }
  } catch (e) {
    log.error('获取项目提成配置失败', e)
  }
  
  try {
    const lawsuitRes = await request({
      url: `/case/${caseData.value.id}/lawsuit`,
      method: 'get'
    })
    if (lawsuitRes.code === 0 && lawsuitRes.data) {
      currentPayment.value.isLawsuit = lawsuitRes.data.lawsuitStatus >= 2
    }
  } catch (e) {
    log.error('获取诉讼状态失败', e)
  }
  
  commissionDialogVisible.value = true
}

const addCommissionRow = () => {
  commissionList.value.push({
    userId: null,
    commissionRate: 0,
    commissionAmount: 0
  })
}

const removeCommissionRow = (index) => {
  commissionList.value.splice(index, 1)
}

const calculateCommissionRate = (row) => {
  if (currentPayment.value && row.commissionAmount) {
    row.commissionRate = (parseFloat(row.commissionAmount) / parseFloat(currentPayment.value.paymentAmount) * 100).toFixed(2)
  } else {
    row.commissionRate = 0
  }
}

const submitCommission = async () => {
  let validList = []
  
  if (commissionMode.value === 'single') {
    if (!singleCommission.value.userId) {
      ElMessage.warning('请选择分配人员')
      return
    }
    if (!singleCommission.value.commissionAmount || singleCommission.value.commissionAmount <= 0) {
      ElMessage.warning('请输入提成金额')
      return
    }
    const user = commissionUserList.value.find(u => u.id === singleCommission.value.userId)
    validList = [{
      userId: singleCommission.value.userId,
      userName: user?.realName || '',
      commissionRate: parseFloat(actualCommissionRate.value),
      commissionAmount: parseFloat(singleCommission.value.commissionAmount)
    }]
  } else {
    if (commissionList.value.length === 0) {
      ElMessage.warning('请添加提成分配人员')
      return
    }
    validList = commissionList.value.filter(item => item.userId && item.commissionAmount > 0)
    if (validList.length === 0) {
      ElMessage.warning('请选择人员并设置提成金额')
      return
    }
    validList = validList.map(item => {
      const user = commissionUserList.value.find(u => u.id === item.userId)
      return {
        ...item,
        userName: user?.realName || ''
      }
    })
  }
  
  commissionLoading.value = true
  try {
    await request({
      url: `/case/payment/${currentPayment.value.id}/commission`,
      method: 'post',
      data: { commissionList: validList }
    })
    ElMessage.success('提成分配成功')
    commissionDialogVisible.value = false
    fetchPaymentHistory()
  } catch (e) {
    log.error('提成分配失败', e)
    ElMessage.error('提成分配失败')
  } finally {
    commissionLoading.value = false
  }
}

const submitFollow = async () => {
  if (!followFormRef.value) return
  
  await followFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitLoading.value = true
    try {
      await request({
        url: `/case/${caseData.value.id}/follow`,
        method: 'post',
        data: followForm
      })
      ElMessage.success('跟进记录添加成功')
      followFormRef.value.resetFields()
      fetchData()
    } catch (e) {
      log.error('添加跟进记录失败', e)
    } finally {
      submitLoading.value = false
    }
  })
}

const submitPayment = async () => {
  if (!paymentFormRef.value) return
  
  await paymentFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    paymentLoading.value = true
    try {
      await request({
        url: `/case/${caseData.value.id}/payment`,
        method: 'post',
        data: paymentForm
      })
      ElMessage.success('还款登记成功')
      paymentForm.paymentType = ''
      paymentForm.amount = 0
      paymentForm.paymentMethod = ''
      paymentForm.paymentDate = ''
      paymentForm.principalAmount = 0
      paymentForm.interestAmount = 0
      paymentForm.penaltyAmount = 0
      paymentForm.lawsuitFee = 0
      paymentForm.paymentVoucher = ''
      paymentForm.remark = ''
      paymentForm.isSettled = 0
      paymentForm.commissionUserId = userStore.userInfo?.id || null
      paymentForm.commissionUserName = userStore.userInfo?.realName || ''
      voucherFileList.value = []
      paymentFormRef.value.clearValidate()
      fetchData()
      fetchPaymentHistory()
    } catch (e) {
      log.error('还款登记失败', e)
    } finally {
      paymentLoading.value = false
    }
  })
}

const fetchPaymentHistory = async () => {
  if (!caseData.value?.id) return
  try {
    const res = await request({ url: `/case/${caseData.value.id}/payments`, method: 'get' })
    if (res.code === 0) {
      paymentHistoryList.value = res.data || []
    }
  } catch (e) {
    log.error('获取还款历史失败', e)
  }
}

const onContactSelect = (contactId) => {
  if (!contactId) {
    followForm.contactName = ''
    followForm.contactRelation = ''
    followForm.contactPhone = ''
    return
  }
  const contact = contactList.value.find(c => c.id === contactId)
  if (contact) {
    followForm.contactName = contact.contactName
    followForm.contactRelation = contact.contactRelation
    followForm.contactPhone = contact.contactPhone
  }
}

const calculatePaymentAmount = () => {
  const principal = paymentForm.principalAmount || 0
  const interest = paymentForm.interestAmount || 0
  const penalty = paymentForm.penaltyAmount || 0
  const lawsuit = paymentForm.lawsuitFee || 0
  paymentForm.amount = Number((principal + interest + penalty + lawsuit).toFixed(2))
}

const handleCommissionUserChange = (val) => {
  const user = commissionUserList.value.find(u => u.id === val)
  if (user) {
    paymentForm.commissionUserName = user.realName
  }
}

const onPaymentAmountChange = (val) => {
  if (caseData.value) {
    const total = val || 0
    const principal = Math.min(total, parseFloat(caseData.value.debtPrincipal || 0))
    paymentForm.principalAmount = principal
    paymentForm.interestAmount = Math.min(total - principal, parseFloat(caseData.value.debtInterest || 0))
    paymentForm.penaltyAmount = Math.min(total - principal - paymentForm.interestAmount, parseFloat(caseData.value.debtPenalty || 0))
  }
}

const handleOperateTabClick = () => {
  // 标签切换时的处理逻辑
}

const handleVoucherChange = (file) => {
  voucherFileList.value.push(file)
  paymentForm.paymentVoucher = file.name
}

const handleFileChange = (file) => {
  fileList.value.push(file)
}

const removeFile = (index) => {
  fileList.value.splice(index, 1)
}

const formatFileSize = (size) => {
  if (size < 1024) return size + ' B'
  if (size < 1024 * 1024) return (size / 1024).toFixed(2) + ' KB'
  return (size / (1024 * 1024)).toFixed(2) + ' MB'
}

const isPreviewable = (fileType) => {
  const previewableTypes = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'pdf']
  return previewableTypes.includes(fileType?.toLowerCase())
}

const previewFile = (row) => {
  if (row.fileUrl) {
    window.open(row.fileUrl, '_blank')
  } else {
    ElMessage.info('预览功能开发中')
  }
}

const downloadFile = (row) => {
  if (row.fileUrl) {
    window.open(row.fileUrl, '_blank')
  } else {
    ElMessage.info('下载功能开发中')
  }
}

const deleteFile = (row) => {
  ElMessageBox.confirm('确定删除该文件？', '提示', {
    type: 'warning'
  }).then(() => {
    archiveList.value = archiveList.value.filter(item => item.id !== row.id)
    ElMessage.success('删除成功')
  }).catch(() => {})
}

const prevCase = () => {
  if (!hasPrevCase.value) return
  const prevIndex = currentCaseIndex.value - 1
  const prevId = caseIdList.value[prevIndex]
  const navData = getNavData()
  if (navData) {
    navData.index = prevIndex
    sessionStorage.setItem('caseNavList', JSON.stringify(navData))
  }
  tabsStore.updateTab('/case/detail', {
    params: { id: prevId }
  })
  router.replace({ 
    path: `/case/detail/${prevId}`
  })
}

const closeCase = () => {
  tabsStore.removeTab('/case/detail')
  const navData = getNavData()
  const from = navData?.from || 'case'
  if (from === 'my-case') {
    router.push('/collection/my-case')
  } else {
    router.push('/case')
  }
}

const nextCase = () => {
  if (!hasNextCase.value) return
  const nextIndex = currentCaseIndex.value + 1
  const nextId = caseIdList.value[nextIndex]
  const navData = getNavData()
  if (navData) {
    navData.index = nextIndex
    sessionStorage.setItem('caseNavList', JSON.stringify(navData))
  }
  tabsStore.updateTab('/case/detail', {
    params: { id: nextId }
  })
  router.replace({ 
    path: `/case/detail/${nextId}`
  })
}

const fetchVisitorList = async () => {
  try {
    const res = await request({
      url: '/user/visitors',
      method: 'get'
    })
    if (res.code === 0) {
      visitorList.value = res.data || []
    }
  } catch (e) {
    log.error('获取外访员列表失败', e)
  }
}

const onVisitorSelect = (user) => {
  selectedVisitor.value = user
  if (user) {
    visitForm.handlerId = user.id
    visitForm.handlerName = user.realName
  } else {
    visitForm.handlerId = null
    visitForm.handlerName = ''
  }
}

const dispatchVisit = async () => {
  await fetchAddresses()
  selectedVisitor.value = null
  visitForm.handlerId = null
  visitForm.handlerName = ''
  visitForm.addressType = ''
  visitForm.addressId = null
  visitForm.province = ''
  visitForm.city = ''
  visitForm.district = ''
  visitForm.region = ''
  visitForm.detailAddress = ''
  visitForm.fullAddress = ''
  visitForm.visitPurpose = ''
  visitForm.remark = ''
  visitDialogVisible.value = true
}

const urgeVisit = async () => {
  try {
    const res = await request({
      url: '/workflow/order/urge',
      method: 'post',
      data: {
        caseId: caseData.value.id,
        orderType: 'visit'
      }
    })
    if (res.code === 0) {
      ElMessage.success('催办已发送')
    }
  } catch (e) {
    log.error('催办外访失败', e)
  }
}

const handleVisit = async () => {
  const valid = await visitFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  visitLoading.value = true
  try {
    const res = await request({
      url: '/collection/visit/create',
      method: 'post',
      data: {
        caseId: caseData.value.id,
        handlerId: visitForm.handlerId,
        addressId: visitForm.addressId,
        addressType: visitForm.addressType,
        province: visitForm.province,
        city: visitForm.city,
        district: visitForm.district,
        detailAddress: visitForm.detailAddress,
        fullAddress: visitForm.fullAddress,
        visitPurpose: visitForm.visitPurpose,
        remark: visitForm.remark
      }
    })
    if (res.code === 0) {
      ElMessage.success('外访派单提交成功')
      visitDialogVisible.value = false
      visitFormRef.value.resetFields()
      fetchLogs()
    }
  } catch (e) {
    log.error('外访派单失败', e)
  } finally {
    visitLoading.value = false
  }
}

const submitLawsuit = () => {
  lawsuitForm.urgentLevel = 'P2'
  lawsuitDialogVisible.value = true
}

const handleLawsuit = async () => {
  lawsuitLoading.value = true
  try {
    const res = await request({
      url: '/lawsuit-pool/submit',
      method: 'post',
      data: {
        caseId: caseData.value.id,
        urgentLevel: lawsuitForm.urgentLevel
      }
    })
    if (res.code === 0) {
      ElMessage.success('已提交到起诉公海')
      lawsuitDialogVisible.value = false
      caseData.value.lawsuitStatus = 1
      fetchLogs()
    } else {
      ElMessage.error(res.message || '提交失败')
    }
  } catch (e) {
    log.error('提交起诉失败', e)
  } finally {
    lawsuitLoading.value = false
  }
}

const applyReduction = () => {
  reductionForm.reductionType = ''
  reductionForm.reductionAmount = 0
  reductionForm.reductionReason = ''
  reductionDialogVisible.value = true
}

const handleReduction = async () => {
  const valid = await reductionFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  reductionLoading.value = true
  try {
    const res = await request({
      url: '/workflow/order',
      method: 'post',
      data: {
        orderType: 'reduction',
        orderTitle: '减免申请',
        caseNo: caseData.value.caseNo,
        caseId: caseData.value.id,
        reductionType: reductionForm.reductionType,
        reductionAmount: reductionForm.reductionAmount,
        reductionReason: reductionForm.reductionReason
      }
    })
    if (res.code === 0) {
      ElMessage.success('减免申请提交成功')
      reductionDialogVisible.value = false
      reductionFormRef.value.resetFields()
      fetchLogs()
    }
  } catch (e) {
    log.error('减免申请失败', e)
  } finally {
    reductionLoading.value = false
  }
}

const expectedPayment = () => {
  expectedPaymentForm.amount = caseData.value?.debtAmount || 0
  expectedPaymentForm.expectedDate = ''
  expectedPaymentForm.paymentMethod = ''
  expectedPaymentForm.remark = ''
  expectedPaymentDialogVisible.value = true
}

const handleExpectedPayment = async () => {
  const valid = await expectedPaymentFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  expectedPaymentLoading.value = true
  try {
    const res = await request({
      url: `/case/${caseData.value.id}/logs`,
      method: 'post',
      data: {
        logType: '预计还款',
        logContent: `预计还款金额: ${expectedPaymentForm.amount}元, 预计日期: ${expectedPaymentForm.expectedDate}, 还款方式: ${expectedPaymentForm.paymentMethod || '未指定'}, 备注: ${expectedPaymentForm.remark || '无'}`
      }
    })
    if (res.code === 0) {
      ElMessage.success('登记成功')
      expectedPaymentDialogVisible.value = false
      expectedPaymentFormRef.value.resetFields()
      fetchLogs()
    }
  } catch (e) {
    log.error('登记预计还款失败', e)
  } finally {
    expectedPaymentLoading.value = false
  }
}

const planPayment = () => {
  planPaymentForm.planName = ''
  planPaymentForm.installments = 1
  planPaymentForm.amountPerPeriod = 0
  planPaymentForm.firstPaymentDate = ''
  planPaymentForm.paymentMethod = ''
  planPaymentForm.description = ''
  planPaymentDialogVisible.value = true
}

const handlePlanPayment = async () => {
  const valid = await planPaymentFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  planPaymentLoading.value = true
  try {
    const totalAmount = planPaymentForm.amountPerPeriod * planPaymentForm.installments
    const res = await request({
      url: `/case/${caseData.value.id}/logs`,
      method: 'post',
      data: {
        logType: '方案还款',
        logContent: `方案名称: ${planPaymentForm.planName}, 分期期数: ${planPaymentForm.installments}期, 每期金额: ${planPaymentForm.amountPerPeriod}元, 总金额: ${totalAmount}元, 首期日期: ${planPaymentForm.firstPaymentDate}, 还款方式: ${planPaymentForm.paymentMethod || '未指定'}, 方案说明: ${planPaymentForm.description || '无'}`
      }
    })
    if (res.code === 0) {
      ElMessage.success('登记成功')
      planPaymentDialogVisible.value = false
      planPaymentFormRef.value.resetFields()
      fetchLogs()
    }
  } catch (e) {
    log.error('登记方案还款失败', e)
  } finally {
    planPaymentLoading.value = false
  }
}

const openCalculator = () => {
  calculatorForm.principal = caseData.value?.debtPrincipal || 0
  calculatorForm.rate = caseData.value?.annualRate || 0
  calculatorForm.days = caseData.value?.overdueDays || 0
  calculatorForm.penalty = caseData.value?.debtPenalty || 0
  calculatorDialogVisible.value = true
}

const openNote = () => {
  noteForm.content = ''
  noteDialogVisible.value = true
}

const handleNote = async () => {
  const valid = await noteFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  noteLoading.value = true
  try {
    const res = await request({
      url: `/case/${caseData.value.id}/logs`,
      method: 'post',
      data: {
        logType: '案件笔记',
        logContent: noteForm.content
      }
    })
    if (res.code === 0) {
      ElMessage.success('添加成功')
      noteDialogVisible.value = false
      noteFormRef.value.resetFields()
      fetchLogs()
    }
  } catch (e) {
    log.error('添加案件笔记失败', e)
  } finally {
    noteLoading.value = false
  }
}

const settleCase = () => {
  ElMessageBox.prompt('请输入结清备注（可选）', '结清案件', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    inputPlaceholder: '请输入备注',
    type: 'warning'
  }).then(async ({ value }) => {
    try {
      const res = await request({
        url: `/case/${caseData.value.id}/settle`,
        method: 'post',
        data: { remark: value || '' }
      })
      if (res.code === 0) {
        ElMessage.success('案件已结清')
        fetchData()
      }
    } catch (e) {
      log.error('结清案件失败', e)
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchData()
})

watch(() => route.params.id, (newId) => {
  if (newId) {
    const navData = getNavData()
    if (navData) {
      caseIdList.value = navData.caseIds || []
      currentCaseIndex.value = navData.index || 0
    }
    fetchData()
  }
})

watch(activeTab, (newTab) => {
  loadTabData(newTab)
})

watch(caseData, (newData) => {
  if (newData) {
    tabsStore.updateTab('/case/detail', {
      title: newData.debtorName ? `案件详情 - ${newData.debtorName}` : '案件详情'
    })
    nextTick(() => {
      updateInfoCardHeight()
      updateFollowFormCardHeight()
    })
  }
})
</script>

<style scoped>
.case-detail-page {
  padding: 0;
}

.case-detail-page :deep(.el-card__body) {
  max-height: 1500px;
  overflow-y: auto;
}

.quick-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 16px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 8px;
  justify-content: space-between;
}

.quick-actions .el-button {
  margin: 0;
  flex: 1;
  min-width: 80px;
  height: 36px;
  font-size: 14px;
}

.quick-actions .el-button-group .el-button {
  height: 36px;
  font-size: 14px;
}

.info-row-container {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
  align-items: flex-start;
}

.info-card-container {
  width: 40%;
  background-color: #fff;
  border-radius: 12px;
  padding: 16px;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  box-sizing: border-box;
  position: relative;
  transition: background-color 0.3s;
  display: flex;
  flex-direction: column;
}

.info-card-container.card-category-a {
  background-color: #e8f5e9;
  border-color: #c8e6c9;
}

.info-card-container.card-category-b {
  background-color: #e3f2fd;
  border-color: #bbdefb;
}

.info-card-container.card-category-c {
  background-color: #fff8e1;
  border-color: #ffecb3;
}

.info-card-container.card-category-d {
  background-color: #ffebee;
  border-color: #ffcdd2;
}

.info-card-container.card-status-settled {
  background-color: #f3e5f5;
  border-color: #e1bee7;
}

.info-card-content {
  background: transparent;
  border-radius: 8px;
  padding: 8px;
  font-size: 14px;
  flex: 1;
}

.ext-field-actions {
  display: flex;
  justify-content: flex-start;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  margin-top: 12px;
}

.related-info {
  display: flex;
  justify-content: center;
  gap: 8px;
  padding-top: 8px;
}

.info-card-actions {
  display: flex;
  justify-content: center;
  padding-top: 8px;
}

.info-tabs-container {
  width: 60%;
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  box-sizing: border-box;
  overflow: auto;
}

.info-tabs-container :deep(.el-tabs__content) {
  overflow: visible;
}

.tab-header {
  margin-bottom: 12px;
}

.log-item {
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 6px;
}

.log-type {
  font-size: 13px;
  font-weight: 500;
  color: #409EFF;
  margin-bottom: 4px;
}

.log-content {
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
}

.log-operator {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.info-grid-2col {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 6px 12px;
}

.info-item {
  display: flex;
  align-items: flex-start;
  padding: 3px 0;
}

.info-item .label {
  flex-shrink: 0;
  width: 70px;
  font-size: 13px;
  color: #909399;
}

.info-item .value {
  flex: 1;
  font-size: 13px;
  color: #303133;
  word-break: break-all;
}

.info-item .value.customer-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.info-item .value.sensitive-field {
  display: flex;
  align-items: center;
  gap: 6px;
}

.info-item .value.sensitive-field .toggle-icon,
.info-item .value.sensitive-field .copy-icon {
  cursor: pointer;
  color: #909399;
  font-size: 14px;
  transition: color 0.2s;
}

.info-item .value.sensitive-field .toggle-icon:hover,
.info-item .value.sensitive-field .copy-icon:hover {
  color: #409eff;
}

.amount-card {
  display: flex;
  gap: 0;
  margin-bottom: 16px;
  padding: 10px 16px;
  background: #fff;
  border-radius: 8px;
  border: 1px solid #ebeef5;
}

.amount-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0 12px;
  flex: 1;
  border-right: 1px solid #ebeef5;
}

.amount-item:last-child {
  border-right: none;
}

.amount-action {
  justify-content: center;
}

.amount-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.amount-value {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.amount-value.danger {
  color: #F56C6C;
}

.amount-value.success {
  color: #67C23A;
}

.amount-value.warning {
  color: #E6A23C;
}

.amount-value.normal {
  color: #409EFF;
}

.el-divider {
  margin: 24px 0 16px;
}

.el-timeline-item__content .el-card {
  margin-top: 0;
}

.el-timeline-item__content p {
  margin: 4px 0;
  font-size: 14px;
  color: #606266;
}

.ext-field-group {
  margin-bottom: 16px;
}

.ext-field-group:last-child {
  margin-bottom: 0;
}

.group-title {
  font-size: 13px;
  font-weight: 500;
  color: #606266;
  margin-bottom: 8px;
  padding-left: 8px;
  border-left: 3px solid #409EFF;
  background: #f5f7fa;
  padding: 6px 12px;
  border-radius: 0 4px 4px 0;
}

.el-divider__text {
  background: #fff;
}

.el-divider__text .el-icon {
  vertical-align: middle;
  margin-right: 4px;
  transition: transform 0.3s;
}

:deep(.el-descriptions__label) {
  width: 80px;
  font-weight: 500;
}

:deep(.el-descriptions__content) {
  word-break: break-all;
}

@media (max-width: 1200px) {
  .info-row-container {
    flex-direction: column;
  }
  
  .info-card-container,
  .info-tabs-container {
    width: 100%;
  }
  
  .info-grid-2col {
    grid-template-columns: 1fr;
  }
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  padding-left: 10px;
  border-left: 3px solid #409EFF;
}

.operate-tabs {
  min-height: 300px;
}

.operate-tabs :deep(.el-tabs__header) {
  margin-bottom: 12px;
}

.operate-tabs :deep(.el-tabs__content) {
  overflow: visible;
}

.operate-form-card {
  margin-bottom: 0;
}

.operate-form-card :deep(.el-card__header) {
  padding: 12px 16px;
  border-bottom: 1px solid #ebeef5;
}

.card-header {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.operate-form-card :deep(.el-card__body) {
  padding: 16px;
}

.operate-form-card :deep(.el-form-item) {
  margin-bottom: 14px;
}

.operate-form-card :deep(.el-form-item__label) {
  font-size: 14px;
  padding-right: 8px;
}

.operate-form-card :deep(.el-textarea__inner) {
  min-height: 48px !important;
}

.equal-height-row {
  display: flex !important;
  flex-wrap: nowrap !important;
  align-items: flex-start;
  gap: 12px;
}

.follow-form-card {
  width: 100%;
}

.history-card {
  width: 100%;
  display: flex;
  flex-direction: column;
}

.history-card :deep(.el-card__body) {
  flex: 1;
  overflow: hidden;
  padding: 0;
}

.history-card-content {
  height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 16px;
}

.follow-history-tabs :deep(.el-tabs__header) {
  margin-bottom: 8px;
}

.follow-history-tabs :deep(.el-tabs__content) {
  width: 100%;
}

.follow-history-tabs :deep(.el-table) {
  width: 100%;
}

.follow-history-tabs :deep(.el-table__body-wrapper) {
  width: 100% !important;
}

.history-table-wrapper {
  width: 100%;
  overflow-x: auto;
}

.upload-area {
  width: 100%;
}

.upload-area :deep(.el-upload-dragger) {
  padding: 20px;
}

.uploaded-list {
  margin-top: 12px;
  border-top: 1px solid #ebeef5;
  padding-top: 12px;
}

.uploaded-title {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.uploaded-item {
  display: flex;
  align-items: center;
  padding: 6px 8px;
  background: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 6px;
  font-size: 12px;
  color: #606266;
}

.uploaded-item .el-icon {
  margin-right: 6px;
}

.uploaded-item span {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.uploaded-item .remove-icon {
  cursor: pointer;
  color: #909399;
  margin-right: 0;
}

.uploaded-item .remove-icon:hover {
  color: #F56C6C;
}

.history-tabs {
  height: 100%;
}

.history-tabs :deep(.el-tabs__header) {
  margin-bottom: 12px;
}

.history-tabs :deep(.el-tabs__content) {
  height: calc(100% - 40px);
}

.history-list {
  max-height: 550px;
  overflow-y: auto;
}

.history-item {
  margin-bottom: 12px;
}

.history-item :deep(.el-card__body) {
  padding: 12px 16px;
}

.history-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
}

.history-time {
  font-size: 12px;
  color: #909399;
  flex: 1;
}

.history-content p {
  margin: 4px 0;
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
}

.follow-content-text {
  margin-top: 8px;
  padding: 8px;
  background: #f5f7fa;
  border-radius: 4px;
  color: #303133;
}

.history-footer {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #ebeef5;
  font-size: 12px;
  color: #909399;
}

/* 自定义滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 历史记录区块固定高度 */
.history-section {
  height: 500px;
  display: flex;
  flex-direction: column;
}

.history-section .operate-form-card {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.history-section .operate-form-card :deep(.el-card__body) {
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;
}

.official-fee-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.official-fee-total {
  font-size: 14px;
  color: #606266;
}

.official-fee-total .total-amount {
  font-size: 18px;
  font-weight: 600;
  color: #F56C6C;
}

.amount-value.link {
  color: #409EFF;
  cursor: pointer;
  text-decoration: underline;
}

.amount-value.link:hover {
  color: #66b1ff;
}

.related-cases-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.related-section {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 16px;
  background: #fafafa;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.section-count {
  font-size: 13px;
  color: #909399;
}

.visitor-selector-wrapper {
  width: 100%;
}

.payment-stats-bar {
  margin-bottom: 12px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 8px;
  border: 1px solid #ebeef5;
}

.payment-stats-bar .stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.payment-stats-bar .stat-label {
  font-size: 12px;
  color: #909399;
}

.payment-stats-bar .stat-value {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.payment-stats-bar .stat-value.text-primary {
  color: #409EFF;
}

.payment-stats-bar .stat-value.text-success {
  color: #67C23A;
}

.selected-visitor-info {
  margin-top: 12px;
  padding: 12px;
  background: #f0f9eb;
  border-radius: 8px;
  border: 1px solid #e1f3d8;
}

.selected-visitor-info .el-tag {
  font-size: 14px;
  padding: 8px 16px;
  height: auto;
}
</style>
