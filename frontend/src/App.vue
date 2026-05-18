<template>
  <router-view />
</template>

<script setup>
</script>

<style>
@import './styles/variables.css';

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.el-select-dropdown__item {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.el-table .cell {
  white-space: nowrap;
}

.el-table__body-wrapper {
  overflow-x: auto;
}

.el-select .el-select__tags-text {
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.el-select .el-tag {
  max-width: 150px;
}

.el-select-dropdown {
  max-width: 400px;
}

.el-select-dropdown__wrap {
  max-height: 274px;
}

.el-form-item__label {
  white-space: nowrap;
}

.el-dialog__body {
  max-height: 70vh;
  overflow-y: auto;
}

.el-card {
  border-radius: 8px;
}

.el-button {
  border-radius: 4px;
}

.el-input__wrapper {
  border-radius: 4px;
}

.el-table {
  border-radius: 8px;
}

.el-table th.el-table__cell {
  background-color: #f5f7fa !important;
  font-weight: 600;
  color: #303133;
}

.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell {
  background-color: #fafafa;
}

.el-pagination {
  margin-top: 16px;
  justify-content: flex-end;
}

.el-form--inline .el-form-item {
  margin-bottom: 12px;
}

.el-dialog {
  border-radius: 8px;
}

.el-dialog__header {
  border-bottom: 1px solid #ebeef5;
  padding: 16px 20px;
}

.el-dialog__footer {
  border-top: 1px solid #ebeef5;
  padding: 12px 20px;
}

.el-message-box {
  border-radius: 8px;
}

.el-notification {
  border-radius: 8px;
}

.el-tag {
  border-radius: 4px;
}

.el-badge__content {
  border-radius: 10px;
}

.el-loading-mask {
  border-radius: 8px;
}

.el-empty {
  padding: 40px 0;
}

.el-descriptions {
  border-radius: 8px;
}

.el-descriptions__title {
  font-weight: 600;
}

.el-timeline-item__timestamp {
  color: #909399;
}

.el-progress-bar__inner {
  border-radius: 4px;
}

.el-progress-bar__outer {
  border-radius: 4px;
}

.el-step__title {
  font-size: 14px;
}

.el-step__description {
  font-size: 12px;
}

.el-collapse-item__header {
  font-weight: 500;
}

.el-tree-node__content {
  height: 36px;
}

.el-tree-node__content:hover {
  background-color: #f5f7fa;
}

.el-menu-item.is-active {
  background-color: #263445 !important;
}

.el-sub-menu__title:hover {
  background-color: #263445 !important;
}

.el-menu-item:hover {
  background-color: #263445 !important;
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.page-container {
  padding: 16px;
  min-height: calc(100vh - 120px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 15px;
}

.filter-section {
  margin-bottom: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
}

.stat-card {
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.action-btn {
  padding: 4px 8px;
}

.text-primary {
  color: #409EFF;
}

.text-success {
  color: #67C23A;
}

.text-warning {
  color: #E6A23C;
}

.text-danger {
  color: #F56C6C;
}

.text-info {
  color: #909399;
}

.bg-primary {
  background-color: #409EFF;
}

.bg-success {
  background-color: #67C23A;
}

.bg-warning {
  background-color: #E6A23C;
}

.bg-danger {
  background-color: #F56C6C;
}

.bg-info {
  background-color: #909399;
}
</style>
