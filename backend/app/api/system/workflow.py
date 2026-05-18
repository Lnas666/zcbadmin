from flask import Blueprint, request, g
from app.utils.auth import token_required
from app.models.workflow import TodoItem, WorkOrder, WorkOrderFlow, Notification
from app.models.case import CasePool, CollectionRecord
from app.models.system import SysUser, SysDept
from app import db_session
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date, timedelta
from sqlalchemy import or_, and_

bp = Blueprint('workflow', __name__)


@bp.route('/todo/list', methods=['GET'])
@token_required
def get_todo_list():
    """获取待办列表"""
    try:
        user_id = g.current_user_id
        status = request.args.get('status', '')  # 0-待办, 1-已完成
        todo_type = request.args.get('todoType', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(TodoItem).filter(TodoItem.user_id == user_id)
        
        if status != '':
            query = query.filter(TodoItem.status == int(status))
        
        if todo_type:
            query = query.filter(TodoItem.todo_type == todo_type)
        
        total = query.count()
        items = query.order_by(TodoItem.priority.desc(), TodoItem.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        return {
            'code': 0,
            'data': {
                'list': [item.to_dict() for item in items],
                'total': total,
                'page': page,
                'perPage': per_page
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/todo/count', methods=['GET'])
@token_required
def get_todo_count():
    """获取待办数量统计"""
    try:
        user_id = g.current_user_id
        
        # 待办事项数量
        todo_count = db_session.query(TodoItem).filter(
            TodoItem.user_id == user_id,
            TodoItem.status == 0
        ).count()
        
        # 未读通知数量
        notify_count = db_session.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == 0
        ).count()
        
        # 待处理工单数量
        work_order_count = db_session.query(WorkOrder).filter(
            WorkOrder.handler_id == user_id,
            WorkOrder.status == 0
        ).count()
        
        # 待跟进案件数量（今天需要跟进的）
        today = date.today()
        follow_count = db_session.query(CasePool).filter(
            CasePool.current_handler_id == user_id,
            CasePool.case_status == 1
        ).count()
        
        return {
            'code': 0,
            'data': {
                'todoCount': todo_count,
                'notifyCount': notify_count,
                'workOrderCount': work_order_count,
                'followCount': follow_count,
                'total': todo_count + notify_count + work_order_count
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/todo', methods=['POST'])
@token_required
def create_todo():
    """创建待办"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        todo = TodoItem()
        todo.user_id = user_id
        todo.todo_type = data.get('todoType', 'other')
        todo.todo_title = data.get('todoTitle', '')
        todo.todo_content = data.get('todoContent', '')
        todo.related_id = data.get('relatedId')
        todo.related_type = data.get('relatedType')
        todo.related_no = data.get('relatedNo')
        todo.customer_ids = data.get('customerIds', [])
        todo.priority = data.get('priority', 1)
        todo.plan_time = datetime.fromisoformat(data['planTime']) if data.get('planTime') else None
        todo.remind_time = datetime.fromisoformat(data['remindTime']) if data.get('remindTime') else None
        todo.created_by = user_id
        
        db_session.add(todo)
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功', 'data': todo.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/todo/<int:todo_id>/finish', methods=['POST'])
@token_required
def finish_todo(todo_id):
    """完成待办"""
    try:
        user_id = g.current_user_id
        
        todo = db_session.query(TodoItem).filter(
            TodoItem.id == todo_id,
            TodoItem.user_id == user_id
        ).first()
        
        if not todo:
            return {'code': 404, 'message': '待办不存在'}
        
        todo.status = 1
        todo.finish_time = datetime.now()
        db_session.commit()
        
        return {'code': 0, 'message': '已完成'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/notification/list', methods=['GET'])
@token_required
def get_notification_list():
    """获取通知列表"""
    try:
        user_id = g.current_user_id
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(Notification).filter(Notification.user_id == user_id)
        
        total = query.count()
        items = query.order_by(Notification.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        return {
            'code': 0,
            'data': {
                'list': [item.to_dict() for item in items],
                'total': total,
                'page': page,
                'perPage': per_page
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/notification/<int:notify_id>/read', methods=['POST'])
@token_required
def read_notification(notify_id):
    """标记通知为已读"""
    try:
        user_id = g.current_user_id
        
        notify = db_session.query(Notification).filter(
            Notification.id == notify_id,
            Notification.user_id == user_id
        ).first()
        
        if not notify:
            return {'code': 404, 'message': '通知不存在'}
        
        notify.is_read = 1
        notify.read_time = datetime.now()
        db_session.commit()
        
        return {'code': 0, 'message': '已标记为已读'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/notification/read-all', methods=['POST'])
@token_required
def read_all_notification():
    """标记所有通知为已读"""
    try:
        user_id = g.current_user_id
        
        db_session.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == 0
        ).update({
            'is_read': 1,
            'read_time': datetime.now()
        })
        
        db_session.commit()
        
        return {'code': 0, 'message': '已全部标记为已读'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 工单相关 ====================

@bp.route('/order/list', methods=['GET'])
@token_required
def get_order_list():
    """获取工单列表"""
    try:
        user_id = g.current_user_id
        status = request.args.get('status', '')
        order_type = request.args.get('orderType', '')
        case_no = request.args.get('caseNo', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(WorkOrder).filter(
            or_(WorkOrder.applicant_id == user_id, WorkOrder.handler_id == user_id)
        )
        
        if status != '':
            if ',' in status:
                status_list = [int(s.strip()) for s in status.split(',')]
                query = query.filter(WorkOrder.status.in_(status_list))
            else:
                query = query.filter(WorkOrder.status == int(status))
        
        if order_type:
            query = query.filter(WorkOrder.order_type == order_type)
        
        if case_no:
            query = query.filter(WorkOrder.case_no.like(f'%{case_no}%'))
        
        total = query.count()
        items = query.order_by(WorkOrder.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        return {
            'code': 0,
            'data': {
                'list': [item.to_dict() for item in items],
                'total': total,
                'page': page,
                'perPage': per_page
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/order/<int:order_id>', methods=['GET'])
@token_required
def get_order_detail(order_id):
    """获取工单详情"""
    try:
        order = db_session.query(WorkOrder).get(order_id)
        
        if not order:
            return {'code': 404, 'message': '工单不存在'}
        
        # 获取流程记录
        flows = db_session.query(WorkOrderFlow).filter(
            WorkOrderFlow.order_id == order_id
        ).order_by(WorkOrderFlow.sort).all()
        
        result = order.to_dict()
        result['flows'] = [flow.to_dict() for flow in flows]
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/order', methods=['POST'])
@token_required
def create_order():
    """创建工单"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        today = date.today()
        count = db_session.query(WorkOrder).filter(
            WorkOrder.order_no.like(f'WO{today.strftime("%Y%m%d")}%')
        ).count()
        order_no = f'WO{today.strftime("%Y%m%d")}{str(count + 1).zfill(4)}'
        
        order = WorkOrder()
        order.order_no = order_no
        order.order_type = data.get('orderType', 'other')
        order.order_title = data.get('orderTitle', '')
        order.order_content = data.get('orderContent', '')
        order.case_id = data.get('caseId')
        order.case_no = data.get('caseNo')
        order.customer_ids = data.get('customerIds', [])
        order.project_id = data.get('projectId')
        order.applicant_id = user_id
        order.applicant_name = data.get('applicantName', '')
        order.dept_id = data.get('deptId')
        order.dept_name = data.get('deptName', '')
        order.handler_id = data.get('handlerId')
        order.handler_name = data.get('handlerName', '')
        order.priority = data.get('priority', 1)
        order.attachments = data.get('attachments')
        
        if data.get('orderType') == 'visit':
            order.status = -1
        else:
            order.status = 0
        
        db_session.add(order)
        db_session.flush()
        
        flow = WorkOrderFlow()
        flow.order_id = order.id
        flow.node_name = '提交申请'
        flow.node_type = 1
        flow.handler_id = user_id
        flow.handler_name = order.applicant_name
        flow.handle_status = 1
        flow.handle_time = datetime.now()
        flow.sort = 1
        
        db_session.add(flow)
        db_session.commit()
        
        if order.order_type != 'visit' and order.handler_id:
            notify = Notification()
            notify.id = generate_distributed_id()
            notify.user_id = order.handler_id
            notify.notify_type = 'work_order'
            notify.notify_title = f'您有一个新的工单需要处理：{order.order_title}'
            notify.notify_content = order.order_content
            notify.related_id = order.id
            notify.related_type = 'work_order'
            db_session.add(notify)
            db_session.commit()
        
        return {'code': 0, 'message': '提交成功', 'data': order.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/order/<int:order_id>/handle', methods=['POST'])
@token_required
def handle_order(order_id):
    """处理工单"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        order = db_session.query(WorkOrder).get(order_id)
        
        if not order:
            return {'code': 404, 'message': '工单不存在'}
        
        if order.handler_id != user_id:
            return {'code': 403, 'message': '无权处理该工单'}
        
        handle_status = data.get('handleStatus', 1)  # 1-通过, 2-驳回
        handle_remark = data.get('handleRemark', '')
        
        # 更新工单状态
        if handle_status == 1:
            order.status = 1
            order.finish_time = datetime.now()
        else:
            order.status = 2
        
        order.result = data.get('result', '')
        order.remark = handle_remark
        
        # 添加流程记录
        flow = WorkOrderFlow()
        flow.order_id = order_id
        flow.node_name = '处理工单'
        flow.node_type = 2
        flow.handler_id = user_id
        flow.handler_name = data.get('handlerName', '')
        flow.handle_status = handle_status
        flow.handle_time = datetime.now()
        flow.handle_remark = handle_remark
        flow.sort = 2
        
        db_session.add(flow)
        
        # 发送通知给申请人
        notify = Notification()
        notify.id = generate_distributed_id()
        notify.user_id = order.applicant_id
        notify.notify_type = 'work_order'
        notify.notify_title = f'您的工单已处理：{order.order_title}'
        notify.notify_content = f'处理结果：{"通过" if handle_status == 1 else "驳回"}'
        notify.related_id = order.id
        notify.related_type = 'work_order'
        
        db_session.add(notify)
        db_session.commit()
        
        return {'code': 0, 'message': '处理成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/order/<int:order_id>/approve', methods=['POST'])
@token_required
def approve_order(order_id):
    """审批工单"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        order = db_session.query(WorkOrder).get(order_id)
        
        if not order:
            return {'code': 404, 'message': '工单不存在'}
        
        if order.status != 0:
            return {'code': 400, 'message': '该工单已审批'}
        
        approve_status = data.get('approveStatus', 1)  # 1-通过, 2-驳回
        approve_remark = data.get('approveRemark', '')
        
        user = db_session.query(SysUser).get(user_id)
        
        order.approver_id = user_id
        order.approver_name = user.real_name if user else ''
        order.approve_time = datetime.now()
        order.approve_remark = approve_remark
        
        if approve_status == 1:
            order.status = 1
            order.assign_time = datetime.now()
        else:
            order.status = 4
        
        flow = WorkOrderFlow()
        flow.order_id = order_id
        flow.node_name = '审批'
        flow.node_type = 2
        flow.handler_id = user_id
        flow.handler_name = order.approver_name
        flow.handle_status = approve_status
        flow.handle_time = datetime.now()
        flow.handle_remark = approve_remark
        flow.sort = 2
        
        db_session.add(flow)
        
        notify = Notification()
        notify.id = generate_distributed_id()
        notify.user_id = order.applicant_id
        notify.notify_type = 'work_order'
        notify.notify_title = f'您的工单已审批：{order.order_title}'
        notify.notify_content = f'审批结果：{"通过" if approve_status == 1 else "驳回"}'
        notify.related_id = order.id
        notify.related_type = 'work_order'
        
        db_session.add(notify)
        
        if approve_status == 1 and order.handler_id:
            handler_notify = Notification()
            handler_notify.id = generate_distributed_id()
            handler_notify.user_id = order.handler_id
            handler_notify.notify_type = 'work_order'
            handler_notify.notify_title = f'您有一个新的工单需要处理：{order.order_title}'
            handler_notify.notify_content = order.order_content
            handler_notify.related_id = order.id
            handler_notify.related_type = 'work_order'
            db_session.add(handler_notify)
        
        db_session.commit()
        
        return {'code': 0, 'message': '审批成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/order/<int:order_id>/complete', methods=['POST'])
@token_required
def complete_order(order_id):
    """完成工单"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        order = db_session.query(WorkOrder).get(order_id)
        
        if not order:
            return {'code': 404, 'message': '工单不存在'}
        
        if order.status != 1:
            return {'code': 400, 'message': '该工单状态不允许完成'}
        
        user = db_session.query(SysUser).get(user_id)
        
        order.status = 3
        order.finish_time = datetime.now()
        order.result = data.get('result', '')
        order.remark = data.get('remark', '')
        
        flow = WorkOrderFlow()
        flow.order_id = order_id
        flow.node_name = '完成'
        flow.node_type = 3
        flow.handler_id = user_id
        flow.handler_name = user.real_name if user else ''
        flow.handle_status = 1
        flow.handle_time = datetime.now()
        flow.handle_remark = data.get('remark', '')
        flow.sort = 3
        
        db_session.add(flow)
        
        notify = Notification()
        notify.id = generate_distributed_id()
        notify.user_id = order.applicant_id
        notify.notify_type = 'work_order'
        notify.notify_title = f'您的工单已完成：{order.order_title}'
        notify.notify_content = order.result or ''
        notify.related_id = order.id
        notify.related_type = 'work_order'
        
        db_session.add(notify)
        db_session.commit()
        
        return {'code': 0, 'message': '工单已完成'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/order/check-pending', methods=['GET'])
@token_required
def check_pending_order():
    """检查是否有待处理的工单"""
    try:
        from app.models.case import VisitOrder
        
        case_id = request.args.get('caseId')
        order_type = request.args.get('orderType')
        
        if not case_id:
            return {'code': 0, 'data': {'hasPending': False}}
        
        if order_type == 'visit':
            count = db_session.query(VisitOrder).filter(
                VisitOrder.case_id == int(case_id),
                VisitOrder.status.in_([0, 1])
            ).count()
        else:
            count = db_session.query(WorkOrder).filter(
                WorkOrder.case_id == int(case_id),
                WorkOrder.status.in_([0, 1])
            ).count()
            
            if order_type:
                count = db_session.query(WorkOrder).filter(
                    WorkOrder.case_id == int(case_id),
                    WorkOrder.order_type == order_type,
                    WorkOrder.status.in_([0, 1])
                ).count()
        
        return {'code': 0, 'data': {'hasPending': count > 0}}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/order/urge', methods=['POST'])
@token_required
def urge_order():
    """催办工单"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        case_id = data.get('caseId')
        order_type = data.get('orderType')
        
        if not case_id:
            return {'code': 400, 'message': '案件ID不能为空'}
        
        order = db_session.query(WorkOrder).filter(
            WorkOrder.case_id == int(case_id),
            WorkOrder.order_type == order_type,
            WorkOrder.status.in_([0, 1])
        ).first()
        
        if not order:
            return {'code': 404, 'message': '未找到待处理的工单'}
        
        user = db_session.query(SysUser).get(user_id)
        
        notify = Notification()
        notify.id = generate_distributed_id()
        notify.user_id = order.handler_id
        notify.notify_type = 'urge'
        notify.notify_title = f'催办提醒：{order.order_title}'
        notify.notify_content = f'{user.real_name if user else ""} 催促您尽快处理该工单'
        notify.related_id = order.id
        notify.related_type = 'work_order'
        notify.priority = 2
        
        db_session.add(notify)
        db_session.commit()
        
        return {'code': 0, 'message': '催办已发送'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
