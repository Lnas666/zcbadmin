import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '@/utils/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layout/index.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '工作台' }
      },
      {
        path: 'case',
        name: 'CaseManagement',
        component: () => import('@/views/collection/case/index.vue'),
        meta: { title: '案件管理' }
      },
      {
        path: 'case/detail/:id',
        name: 'CaseDetail',
        component: () => import('@/views/collection/case/detail.vue'),
        meta: { title: '案件详情' }
      },
      {
        path: 'collection/my-case',
        name: 'MyCase',
        component: () => import('@/views/collection/my-case/index.vue'),
        meta: { title: '我的案件' }
      },
      {
        path: 'collection/follow',
        name: 'Follow',
        component: () => import('@/views/collection/follow/index.vue'),
        meta: { title: '跟进管理' }
      },
      {
        path: 'collection/visit',
        name: 'Visit',
        component: () => import('@/views/collection/visit/index.vue'),
        meta: { title: '外访管理' }
      },
      {
        path: 'project',
        name: 'Project',
        component: () => import('@/views/collection/project/index.vue'),
        meta: { title: '项目管理' }
      },
      {
        path: 'collection/import',
        name: 'CaseImport',
        component: () => import('@/views/collection/import/index.vue'),
        meta: { title: '案件导入' }
      },
      {
        path: 'collection/export',
        name: 'CaseExport',
        component: () => import('@/views/collection/export/index.vue'),
        meta: { title: '案件导出' }
      },
      {
        path: 'finance/payment',
        name: 'Payment',
        component: () => import('@/views/collection/payment/index.vue'),
        meta: { title: '回款登记' }
      },
      {
        path: 'finance/payment-verify',
        name: 'PaymentVerify',
        component: () => import('@/views/finance/payment/index.vue'),
        meta: { title: '还款确认' }
      },
      {
        path: 'finance/payment-record',
        name: 'PaymentRecord',
        component: () => import('@/views/finance/record/index.vue'),
        meta: { title: '还款记录' }
      },
      {
        path: 'finance/budget',
        name: 'Budget',
        component: () => import('@/views/finance/budget/index.vue'),
        meta: { title: '收支管理' }
      },
      {
        path: 'finance/salary',
        name: 'Salary',
        component: () => import('@/views/finance/salary/index.vue'),
        meta: { title: '工资表' }
      },
      {
        path: 'management',
        name: 'Management',
        component: () => import('@/views/management/index.vue'),
        meta: { title: '管理中心' }
      },
      {
        path: 'finance/repayment',
        name: 'Repayment',
        component: () => import('@/views/collection/repayment/index.vue'),
        meta: { title: '回款记录' }
      },
      {
        path: 'finance/report',
        name: 'FinanceReport',
        component: () => import('@/views/finance/report/index.vue'),
        meta: { title: '财务报表' }
      },
      {
        path: 'finance/commission',
        name: 'Commission',
        component: () => import('@/views/finance/commission/index.vue'),
        meta: { title: '提成管理' }
      },
      {
        path: 'system/org',
        name: 'OrgManage',
        component: () => import('@/views/system/org-manage/index.vue'),
        meta: { title: '组织架构' }
      },
      {
        path: 'system/dict',
        name: 'Dict',
        component: () => import('@/views/system/dict/index.vue'),
        meta: { title: '字典管理' }
      },
      {
        path: 'workflow/todo',
        name: 'Todo',
        component: () => import('@/views/workflow/todo.vue'),
        meta: { title: '我的待办' }
      },
      {
        path: 'workflow/order',
        name: 'WorkOrder',
        component: () => import('@/views/workflow/order.vue'),
        meta: { title: '工单管理' }
      },
      {
        path: 'lawsuit/case',
        name: 'LawsuitCase',
        component: () => import('@/views/lawsuit/index.vue'),
        meta: { title: '诉讼案件' }
      },
      {
        path: 'lawsuit/case/detail/:id',
        name: 'LawsuitDetail',
        component: () => import('@/views/lawsuit/detail.vue'),
        meta: { title: '诉讼详情' }
      },
      {
        path: 'lawsuit/pool',
        name: 'LawsuitPool',
        component: () => import('@/views/lawsuit/pool.vue'),
        meta: { title: '起诉公海' }
      },
      {
        path: 'document/template',
        name: 'DocTemplate',
        component: () => import('@/views/document/template.vue'),
        meta: { title: '文书模板' }
      },
      {
        path: 'document/record',
        name: 'DocRecord',
        component: () => import('@/views/document/record.vue'),
        meta: { title: '文书记录' }
      },
      {
        path: 'system/log/operation',
        name: 'OperationLog',
        component: () => import('@/views/system/log/operation.vue'),
        meta: { title: '操作日志' }
      },
      {
        path: 'system/notification',
        name: 'Notification',
        component: () => import('@/views/system/notification/index.vue'),
        meta: { title: '消息通知' }
      },
      {
        path: 'system/scheduler',
        name: 'Scheduler',
        component: () => import('@/views/system/scheduler/index.vue'),
        meta: { title: '定时任务' }
      },
      {
        path: 'system/cache',
        name: 'Cache',
        component: () => import('@/views/system/cache/index.vue'),
        meta: { title: '缓存管理' }
      },
      {
        path: 'system/import',
        name: 'CaseImport',
        component: () => import('@/views/collection/import/index.vue'),
        meta: { title: '案件导入' }
      },
      {
        path: 'system/export',
        name: 'CaseExport',
        component: () => import('@/views/collection/export/index.vue'),
        meta: { title: '案件导出' }
      },
      {
        path: 'system/user',
        name: 'UserManage',
        component: () => import('@/views/system/user/index.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'system/role',
        name: 'RoleManage',
        component: () => import('@/views/system/role/index.vue'),
        meta: { title: '权限管理' }
      },
      {
        path: 'collection/assign',
        name: 'CaseAssign',
        component: () => import('@/views/collection/assign/index.vue'),
        meta: { title: '案件分配' }
      },
      {
        path: 'collection/template',
        name: 'ImportTemplate',
        component: () => import('@/views/collection/template/index.vue'),
        meta: { title: '导入模板' }
      },
      {
        path: 'collection/performance',
        name: 'Performance',
        component: () => import('@/views/collection/performance/index.vue'),
        meta: { title: '业绩报表' }
      },
      {
        path: 'hr/roster',
        name: 'HrRoster',
        component: () => import('@/views/hr/roster/index.vue'),
        meta: { title: '花名册' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 案件管理系统` : '案件管理系统'
  
  const token = getToken()
  
  if (to.meta.requiresAuth !== false) {
    if (!token) {
      next('/login')
      return
    }
  }
  
  if (to.path === '/login' && token) {
    next('/dashboard')
    return
  }
  
  next()
})

export default router
