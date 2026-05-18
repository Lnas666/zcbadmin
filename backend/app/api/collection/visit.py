from flask import Blueprint, request, g
from app.utils.auth import token_required
from app.models.workflow import WorkOrder, WorkOrderFlow, Notification
from app.models.case import CasePool, VisitOrder
from app.models.system import SysUser, SysUserRole, SysRole
from app import db_session
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date
from sqlalchemy import or_

bp = Blueprint('visit', __name__)


@bp.route('/list', methods=['GET'])
@token_required
def get_visit_list():
    """获取外访派单列表"""
    try:
        user_id = g.current_user_id
        
        user_roles = db_session.query(SysRole).join(
            SysUserRole, SysUserRole.role_id == SysRole.id
        ).filter(SysUserRole.user_id == user_id).all()
        role_codes = [r.role_code for r in user_roles]
        
        is_admin = 'admin' in role_codes or 'super_admin' in role_codes or 'collection_manager' in role_codes
        
        status = request.args.get('status', '')
        case_no = request.args.get('caseNo', '')
        debtor_name = request.args.get('debtorName', '')
        applicant_name = request.args.get('applicantName', '')
        handler_name = request.args.get('handlerName', '')
        visit_purpose = request.args.get('visitPurpose', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(VisitOrder)
        
        if not is_admin:
            query = query.filter(
                or_(
                    VisitOrder.applicant_id == user_id,
                    VisitOrder.handler_id == user_id
                )
            )
        
        if status != '':
            query = query.filter(VisitOrder.status == int(status))
        
        if case_no:
            query = query.filter(VisitOrder.case_no.like(f'%{case_no}%'))
        
        if debtor_name:
            query = query.filter(VisitOrder.debtor_name.like(f'%{debtor_name}%'))
        
        if applicant_name:
            query = query.filter(VisitOrder.applicant_name.like(f'%{applicant_name}%'))
        
        if handler_name:
            query = query.filter(VisitOrder.handler_name.like(f'%{handler_name}%'))
        
        if visit_purpose:
            query = query.filter(VisitOrder.visit_purpose == visit_purpose)
        
        total = query.count()
        items = query.order_by(VisitOrder.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        result_list = []
        for item in items:
            order_dict = item.to_dict()
            
            urge_count = db_session.query(WorkOrderFlow).filter(
                WorkOrderFlow.order_id == item.work_order_id,
                WorkOrderFlow.node_name == '催办'
            ).count() if item.work_order_id else 0
            
            order_dict['isUrge'] = urge_count > 0
            order_dict['urgeCount'] = urge_count
            
            result_list.append(order_dict)
        
        return {
            'code': 0,
            'data': {
                'list': result_list,
                'total': total,
                'page': page,
                'perPage': per_page,
                'isAdmin': is_admin
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:visit_id>', methods=['GET'])
@token_required
def get_visit_detail(visit_id):
    """获取外访派单详情"""
    try:
        visit = db_session.query(VisitOrder).get(visit_id)
        
        if not visit:
            return {'code': 404, 'message': '外访派单不存在'}
        
        result = visit.to_dict()
        
        if visit.work_order_id:
            flows = db_session.query(WorkOrderFlow).filter(
                WorkOrderFlow.order_id == visit.work_order_id
            ).order_by(WorkOrderFlow.sort).all()
            
            result['flows'] = [flow.to_dict() for flow in flows]
            
            urge_count = db_session.query(WorkOrderFlow).filter(
                WorkOrderFlow.order_id == visit.work_order_id,
                WorkOrderFlow.node_name == '催办'
            ).count()
            result['urgeCount'] = urge_count
        else:
            result['flows'] = []
            result['urgeCount'] = 0
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/create', methods=['POST'])
@token_required
def create_visit():
    """提交外访派单（无需审批，直接派单）"""
    try:
        from app.services.message_service import MessageService
        message_service = MessageService()
        
        user_id = g.current_user_id
        data = request.get_json()
        
        case_id = data.get('caseId')
        if not case_id:
            return {'code': 400, 'message': '案件ID不能为空'}
        
        case = db_session.query(CasePool).get(case_id)
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        handler_id = data.get('handlerId')
        if not handler_id:
            return {'code': 400, 'message': '请选择外访员'}
        
        handler = db_session.query(SysUser).get(handler_id)
        if not handler:
            return {'code': 404, 'message': '外访员不存在'}
        
        user = db_session.query(SysUser).get(user_id)
        applicant_name = user.real_name if user else ''
        
        today = date.today()
        count = db_session.query(VisitOrder).filter(
            VisitOrder.visit_no.like(f'VO{today.strftime("%Y%m%d")}%')
        ).count()
        visit_no = f'VO{today.strftime("%Y%m%d")}{str(count + 1).zfill(4)}'
        
        visit = VisitOrder()
        visit.id = generate_distributed_id()
        visit.visit_no = visit_no
        visit.case_id = case_id
        visit.case_no = case.case_no
        visit.debtor_name = case.debtor_name
        visit.handler_id = handler_id
        visit.handler_name = handler.real_name
        visit.address_id = data.get('addressId')
        visit.address_type = data.get('addressType', '')
        visit.province = data.get('province', '')
        visit.city = data.get('city', '')
        visit.district = data.get('district', '')
        visit.detail_address = data.get('detailAddress', '')
        visit.full_address = data.get('fullAddress', '')
        visit.visit_purpose = data.get('visitPurpose', '')
        visit.remark = data.get('remark', '')
        visit.status = 0
        visit.applicant_id = user_id
        visit.applicant_name = applicant_name
        visit.approve_time = datetime.now()
        visit.approve_user_id = user_id
        visit.approve_user_name = applicant_name
        visit.approve_remark = '自动审批通过'
        
        db_session.add(visit)
        db_session.flush()
        
        wo_count = db_session.query(WorkOrder).filter(
            WorkOrder.order_no.like(f'WO{today.strftime("%Y%m%d")}%')
        ).count()
        order_no = f'WO{today.strftime("%Y%m%d")}{str(wo_count + 1).zfill(4)}'
        
        import json
        order_content = {
            'visitId': visit.id,
            'visitNo': visit_no,
            'debtorName': case.debtor_name,
            'handlerId': handler_id,
            'handlerName': handler.real_name,
            'addressType': visit.address_type,
            'province': visit.province,
            'city': visit.city,
            'district': visit.district,
            'detailAddress': visit.detail_address,
            'fullAddress': visit.full_address,
            'visitPurpose': visit.visit_purpose,
            'remark': visit.remark
        }
        
        work_order = WorkOrder()
        work_order.id = generate_distributed_id()
        work_order.order_no = order_no
        work_order.order_type = 'visit'
        work_order.order_title = '外访派单'
        work_order.order_content = json.dumps(order_content, ensure_ascii=False)
        work_order.case_id = case_id
        work_order.case_no = case.case_no
        work_order.applicant_id = user_id
        work_order.applicant_name = applicant_name
        work_order.handler_id = handler_id
        work_order.handler_name = handler.real_name
        work_order.status = 1
        
        db_session.add(work_order)
        db_session.flush()
        
        visit.work_order_id = work_order.id
        
        flow1 = WorkOrderFlow()
        flow1.id = generate_distributed_id()
        flow1.order_id = work_order.id
        flow1.node_name = '提交申请'
        flow1.node_type = 1
        flow1.handler_id = user_id
        flow1.handler_name = applicant_name
        flow1.handle_status = 1
        flow1.handle_time = datetime.now()
        flow1.sort = 1
        db_session.add(flow1)
        
        flow2 = WorkOrderFlow()
        flow2.id = generate_distributed_id()
        flow2.order_id = work_order.id
        flow2.node_name = '派单成功'
        flow2.node_type = 2
        flow2.handler_id = user_id
        flow2.handler_name = applicant_name
        flow2.handle_status = 1
        flow2.handle_time = datetime.now()
        flow2.handle_remark = '外访派单已自动审批通过'
        flow2.sort = 2
        db_session.add(flow2)
        
        notification_title = '外访派单通知'
        notification_content = f'您有新的外访任务：{visit_no}，客户：{case.debtor_name}，地址：{visit.full_address or visit.detail_address}'
        message_service.send_notification(
            receiver_id=handler_id,
            title=notification_title,
            content=notification_content,
            notification_type='visit',
            priority=1,
            sender_id=user_id,
            sender_name=applicant_name,
            extra_data=json.dumps({'visitId': visit.id, 'caseId': case_id}, ensure_ascii=False)
        )
        
        manager_role = db_session.query(SysRole).filter(SysRole.role_code == 'collection_manager').first()
        if manager_role:
            manager_users = db_session.query(SysUser).join(
                SysUserRole, SysUserRole.user_id == SysUser.id
            ).filter(
                SysUserRole.role_id == manager_role.id,
                SysUser.del_flag == 0,
                SysUser.status == 1
            ).all()
            
            if manager_users:
                manager_ids = [m.id for m in manager_users]
                manager_notification_content = f'外访派单已提交：{visit_no}，指派给：{handler.real_name}，客户：{case.debtor_name}'
                message_service.send_batch_notification(
                    receiver_ids=manager_ids,
                    title=notification_title,
                    content=manager_notification_content,
                    notification_type='visit',
                    priority=0,
                    sender_id=user_id,
                    sender_name=applicant_name,
                    extra_data=json.dumps({'visitId': visit.id, 'caseId': case_id}, ensure_ascii=False)
                )
        
        db_session.commit()
        
        return {'code': 0, 'message': '外访派单提交成功', 'data': visit.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/summary', methods=['GET'])
@token_required
def get_summary():
    """获取外访统计"""
    try:
        user_id = g.current_user_id
        
        user_roles = db_session.query(SysRole).join(
            SysUserRole, SysUserRole.role_id == SysRole.id
        ).filter(SysUserRole.user_id == user_id).all()
        role_codes = [r.role_code for r in user_roles]
        
        is_admin = 'admin' in role_codes or 'super_admin' in role_codes or 'collection_manager' in role_codes
        
        query = db_session.query(VisitOrder)
        
        if not is_admin:
            query = query.filter(
                or_(
                    VisitOrder.handler_id == user_id,
                    VisitOrder.applicant_id == user_id
                )
            )
        
        total = query.count()
        processing = query.filter(VisitOrder.status.in_([0, 1])).count()
        completed = query.filter(VisitOrder.status == 2).count()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'processing': processing,
                'completed': completed
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:visit_id>/approve', methods=['POST'])
@token_required
def approve_visit(visit_id):
    """审批外访派单"""
    try:
        user_id = g.current_user_id
        
        user_roles = db_session.query(SysRole).join(
            SysUserRole, SysUserRole.role_id == SysRole.id
        ).filter(SysUserRole.user_id == user_id).all()
        role_codes = [r.role_code for r in user_roles]
        
        if 'admin' not in role_codes:
            return {'code': 403, 'message': '无权限审批'}
        
        visit = db_session.query(VisitOrder).get(visit_id)
        
        if not visit:
            return {'code': 404, 'message': '外访派单不存在'}
        
        if visit.status != -1:
            return {'code': 400, 'message': '外访派单状态不允许审批'}
        
        data = request.get_json() or {}
        approve_result = data.get('result', 'approved')
        
        user = db_session.query(SysUser).get(user_id)
        handler_name = user.real_name if user else ''
        
        if approve_result == 'approved':
            visit.status = 0
            visit.approve_user_id = user_id
            visit.approve_user_name = handler_name
            visit.approve_time = datetime.now()
            visit.approve_remark = data.get('remark', '审批通过，派单成功')
            
            if visit.work_order_id:
                work_order = db_session.query(WorkOrder).get(visit.work_order_id)
                if work_order:
                    work_order.status = 1
                    
                    flow = WorkOrderFlow()
                    flow.id = generate_distributed_id()
                    flow.order_id = work_order.id
                    flow.node_name = '审批通过'
                    flow.node_type = 2
                    flow.handler_id = user_id
                    flow.handler_name = handler_name
                    flow.handle_status = 1
                    flow.handle_time = datetime.now()
                    flow.handle_remark = visit.approve_remark
                    flow.sort = db_session.query(WorkOrderFlow).filter(
                        WorkOrderFlow.order_id == work_order.id
                    ).count() + 1
                    db_session.add(flow)
            
            if visit.handler_id:
                notify = Notification()
                notify.id = generate_distributed_id()
                notify.user_id = visit.handler_id
                notify.notify_type = 'visit'
                notify.notify_title = f'您有一个新的外访任务：{visit.case_no}'
                notify.notify_content = f'客户：{visit.debtor_name}，地址：{visit.full_address}'
                notify.related_id = visit.id
                notify.related_type = 'visit_order'
                db_session.add(notify)
        else:
            visit.status = -2
            visit.approve_user_id = user_id
            visit.approve_user_name = handler_name
            visit.approve_time = datetime.now()
            visit.approve_remark = data.get('remark', '审批拒绝')
            
            if visit.work_order_id:
                work_order = db_session.query(WorkOrder).get(visit.work_order_id)
                if work_order:
                    work_order.status = -1
                    
                    flow = WorkOrderFlow()
                    flow.id = generate_distributed_id()
                    flow.order_id = work_order.id
                    flow.node_name = '审批拒绝'
                    flow.node_type = 2
                    flow.handler_id = user_id
                    flow.handler_name = handler_name
                    flow.handle_status = 1
                    flow.handle_time = datetime.now()
                    flow.handle_remark = visit.approve_remark
                    flow.sort = db_session.query(WorkOrderFlow).filter(
                        WorkOrderFlow.order_id == work_order.id
                    ).count() + 1
                    db_session.add(flow)
        
        db_session.commit()
        
        return {'code': 0, 'message': '审批成功' if approve_result == 'approved' else '已拒绝'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:visit_id>/cancel', methods=['POST'])
@token_required
def cancel_visit(visit_id):
    """撤销外访派单"""
    try:
        user_id = g.current_user_id
        visit = db_session.query(VisitOrder).get(visit_id)
        
        if not visit:
            return {'code': 404, 'message': '外访派单不存在'}
        
        if visit.status not in [-1, 0]:
            return {'code': 400, 'message': '外访派单状态不允许撤销'}
        
        if visit.applicant_id != user_id:
            user_roles = db_session.query(SysRole).join(
                SysUserRole, SysUserRole.role_id == SysRole.id
            ).filter(SysUserRole.user_id == user_id).all()
            role_codes = [r.role_code for r in user_roles]
            if 'admin' not in role_codes:
                return {'code': 403, 'message': '无权限撤销'}
        
        data = request.get_json() or {}
        
        visit.status = 3
        
        user = db_session.query(SysUser).get(user_id)
        handler_name = user.real_name if user else ''
        
        if visit.work_order_id:
            work_order = db_session.query(WorkOrder).get(visit.work_order_id)
            if work_order:
                work_order.status = 3
                
                flow = WorkOrderFlow()
                flow.id = generate_distributed_id()
                flow.order_id = work_order.id
                flow.node_name = '撤销'
                flow.node_type = 5
                flow.handler_id = user_id
                flow.handler_name = handler_name
                flow.handle_status = 1
                flow.handle_time = datetime.now()
                flow.handle_remark = data.get('remark', '撤销外访派单')
                flow.sort = db_session.query(WorkOrderFlow).filter(
                    WorkOrderFlow.order_id == work_order.id
                ).count() + 1
                db_session.add(flow)
        
        db_session.commit()
        
        return {'code': 0, 'message': '撤销成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:visit_id>/urge', methods=['POST'])
@token_required
def urge_visit(visit_id):
    """催办外访"""
    try:
        user_id = g.current_user_id
        visit = db_session.query(VisitOrder).get(visit_id)
        
        if not visit:
            return {'code': 404, 'message': '外访派单不存在'}
        
        if visit.status != 1:
            return {'code': 400, 'message': '外访派单状态不允许催办'}
        
        user = db_session.query(SysUser).get(user_id)
        handler_name = user.real_name if user else ''
        
        if visit.work_order_id:
            flow = WorkOrderFlow()
            flow.id = generate_distributed_id()
            flow.order_id = visit.work_order_id
            flow.node_name = '催办'
            flow.node_type = 4
            flow.handler_id = user_id
            flow.handler_name = handler_name
            flow.handle_status = 1
            flow.handle_time = datetime.now()
            flow.handle_remark = '催促处理外访任务'
            flow.sort = db_session.query(WorkOrderFlow).filter(
                WorkOrderFlow.order_id == visit.work_order_id
            ).count() + 1
            db_session.add(flow)
        
        db_session.commit()
        
        return {'code': 0, 'message': '催办成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:visit_id>/start', methods=['POST'])
@token_required
def start_visit(visit_id):
    """开始外访（小程序调用）"""
    try:
        user_id = g.current_user_id
        visit = db_session.query(VisitOrder).get(visit_id)
        
        if not visit:
            return {'code': 404, 'message': '外访派单不存在'}
        
        if visit.status != 0:
            return {'code': 400, 'message': '外访派单状态不允许开始'}
        
        if visit.handler_id != user_id:
            return {'code': 403, 'message': '无权限处理此外访任务'}
        
        visit.status = 1
        
        user = db_session.query(SysUser).get(user_id)
        handler_name = user.real_name if user else ''
        
        if visit.work_order_id:
            work_order = db_session.query(WorkOrder).get(visit.work_order_id)
            if work_order:
                work_order.status = 2
                
                flow = WorkOrderFlow()
                flow.id = generate_distributed_id()
                flow.order_id = work_order.id
                flow.node_name = '开始处理'
                flow.node_type = 2
                flow.handler_id = user_id
                flow.handler_name = handler_name
                flow.handle_status = 1
                flow.handle_time = datetime.now()
                flow.handle_remark = '开始处理外访任务'
                flow.sort = db_session.query(WorkOrderFlow).filter(
                    WorkOrderFlow.order_id == work_order.id
                ).count() + 1
                db_session.add(flow)
        
        db_session.commit()
        
        return {'code': 0, 'message': '开始处理'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:visit_id>/complete', methods=['POST'])
@token_required
def complete_visit(visit_id):
    """完成外访（小程序调用）"""
    try:
        user_id = g.current_user_id
        visit = db_session.query(VisitOrder).get(visit_id)
        
        if not visit:
            return {'code': 404, 'message': '外访派单不存在'}
        
        if visit.status != 1:
            return {'code': 400, 'message': '外访派单状态不允许完成'}
        
        if visit.handler_id != user_id:
            return {'code': 403, 'message': '无权限处理此外访任务'}
        
        data = request.get_json() or {}
        
        visit.status = 2
        visit.visit_time = datetime.now()
        visit.visit_result = data.get('result', '')
        visit.visit_photos = data.get('photos')
        
        user = db_session.query(SysUser).get(user_id)
        handler_name = user.real_name if user else ''
        
        if visit.work_order_id:
            work_order = db_session.query(WorkOrder).get(visit.work_order_id)
            if work_order:
                work_order.status = 2
                
                flow = WorkOrderFlow()
                flow.id = generate_distributed_id()
                flow.order_id = work_order.id
                flow.node_name = '完成'
                flow.node_type = 3
                flow.handler_id = user_id
                flow.handler_name = handler_name
                flow.handle_status = 1
                flow.handle_time = datetime.now()
                flow.handle_remark = data.get('result', '外访完成')
                flow.sort = db_session.query(WorkOrderFlow).filter(
                    WorkOrderFlow.order_id == work_order.id
                ).count() + 1
                db_session.add(flow)
        
        db_session.commit()
        
        return {'code': 0, 'message': '完成成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
