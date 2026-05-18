from flask import Blueprint, request, g
from app import db_session
from app.models.case import CommissionRecord, PaymentRecord, CasePool
from app.models.system import SysUser
from app.utils.auth import token_required
from datetime import datetime, date
from decimal import Decimal

bp = Blueprint('expense', __name__)


@bp.route('/commission/list', methods=['GET'])
@token_required
def get_commission_list():
    """获取提成列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        user_id = request.args.get('userId', '')
        confirm_status = request.args.get('confirmStatus', '')
        salary_month = request.args.get('salaryMonth', '')
        case_no = request.args.get('caseNo', '')
        
        query = db_session.query(CommissionRecord)
        
        if user_id:
            query = query.filter(CommissionRecord.user_id == int(user_id))
        
        if confirm_status != '':
            query = query.filter(CommissionRecord.confirm_status == int(confirm_status))
        
        if salary_month:
            query = query.filter(CommissionRecord.salary_month == salary_month)
        
        if case_no:
            query = query.filter(CommissionRecord.case_no.like(f'%{case_no}%'))
        
        total = query.count()
        items = query.order_by(CommissionRecord.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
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


@bp.route('/commission/<int:commission_id>', methods=['GET'])
@token_required
def get_commission_detail(commission_id):
    """获取提成详情"""
    try:
        commission = db_session.query(CommissionRecord).get(commission_id)
        
        if not commission:
            return {'code': 404, 'message': '提成记录不存在'}
        
        result = commission.to_dict()
        
        payment = db_session.query(PaymentRecord).get(commission.payment_id)
        if payment:
            result['paymentDetail'] = payment.to_dict()
        
        case = db_session.query(CasePool).get(commission.case_id)
        if case:
            result['debtorName'] = case.debtor_name
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/create', methods=['POST'])
@token_required
def create_commission():
    """手动创建提成记录"""
    try:
        data = request.get_json()
        
        payment_id = data.get('paymentId')
        if not payment_id:
            return {'code': 400, 'message': '请选择回款记录'}
        
        payment = db_session.query(PaymentRecord).get(payment_id)
        if not payment:
            return {'code': 404, 'message': '回款记录不存在'}
        
        existing = db_session.query(CommissionRecord).filter(
            CommissionRecord.payment_id == payment_id
        ).first()
        if existing:
            return {'code': 400, 'message': '该回款已生成提成记录'}
        
        user_id = data.get('userId', payment.collector_id)
        user = db_session.query(SysUser).get(user_id)
        
        today = date.today()
        count = db_session.query(CommissionRecord).filter(
            CommissionRecord.commission_no.like(f'CM{today.strftime("%Y%m%d")}%')
        ).count()
        commission_no = f'CM{today.strftime("%Y%m%d")}{str(count + 1).zfill(4)}'
        
        commission_rate = Decimal(str(data.get('commissionRate', 0)))
        commission_amount = Decimal(str(payment.payment_amount)) * commission_rate
        
        commission = CommissionRecord()
        commission.commission_no = commission_no
        commission.user_id = user_id
        commission.user_name = user.real_name if user else ''
        commission.payment_id = payment_id
        commission.payment_no = payment.payment_no
        commission.case_id = payment.case_id
        commission.case_no = payment.case_no
        commission.payment_amount = payment.payment_amount
        commission.commission_rate = commission_rate
        commission.commission_amount = commission_amount
        commission.commission_type = data.get('commissionType', '催收提成')
        commission.remark = data.get('remark', '')
        
        db_session.add(commission)
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功', 'data': commission.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/<int:commission_id>', methods=['PUT'])
@token_required
def update_commission(commission_id):
    """更新提成记录"""
    try:
        commission = db_session.query(CommissionRecord).get(commission_id)
        
        if not commission:
            return {'code': 404, 'message': '提成记录不存在'}
        
        if commission.confirm_status == 1:
            return {'code': 400, 'message': '已确认的提成不能修改'}
        
        data = request.get_json()
        
        if data.get('commissionRate'):
            commission.commission_rate = Decimal(str(data.get('commissionRate')))
            commission.commission_amount = Decimal(str(commission.payment_amount)) * commission.commission_rate
        
        if data.get('commissionType'):
            commission.commission_type = data.get('commissionType')
        
        if data.get('remark'):
            commission.remark = data.get('remark')
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功', 'data': commission.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/<int:commission_id>', methods=['DELETE'])
@token_required
def delete_commission(commission_id):
    """删除提成记录"""
    try:
        commission = db_session.query(CommissionRecord).get(commission_id)
        
        if not commission:
            return {'code': 404, 'message': '提成记录不存在'}
        
        if commission.confirm_status == 1:
            return {'code': 400, 'message': '已确认的提成不能删除'}
        
        db_session.delete(commission)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/<int:commission_id>/confirm', methods=['POST'])
@token_required
def confirm_commission(commission_id):
    """确认提成"""
    try:
        user_id = g.current_user_id
        
        commission = db_session.query(CommissionRecord).get(commission_id)
        
        if not commission:
            return {'code': 404, 'message': '提成记录不存在'}
        
        if commission.confirm_status == 1:
            return {'code': 400, 'message': '提成已确认'}
        
        commission.confirm_status = 1
        commission.confirm_time = datetime.now()
        commission.confirm_user_id = user_id
        
        db_session.commit()
        
        return {'code': 0, 'message': '确认成功', 'data': commission.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/batch-confirm', methods=['POST'])
@token_required
def batch_confirm_commission():
    """批量确认提成"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        ids = data.get('ids', [])
        if not ids:
            return {'code': 400, 'message': '请选择要确认的提成记录'}
        
        count = 0
        for cid in ids:
            commission = db_session.query(CommissionRecord).get(cid)
            if commission and commission.confirm_status == 0:
                commission.confirm_status = 1
                commission.confirm_time = datetime.now()
                commission.confirm_user_id = user_id
                count += 1
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功确认{count}条提成记录'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/calculate', methods=['POST'])
@token_required
def calculate_commission():
    """根据回款计算提成"""
    try:
        data = request.get_json()
        
        payment_id = data.get('paymentId')
        if not payment_id:
            return {'code': 400, 'message': '请提供回款ID'}
        
        payment = db_session.query(PaymentRecord).get(payment_id)
        if not payment:
            return {'code': 404, 'message': '回款记录不存在'}
        
        commission_rate = Decimal(str(data.get('commissionRate', 0.05)))
        commission_amount = Decimal(str(payment.payment_amount)) * commission_rate
        
        return {
            'code': 0,
            'data': {
                'paymentAmount': float(payment.payment_amount),
                'commissionRate': float(commission_rate),
                'commissionAmount': float(commission_amount)
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/stats', methods=['GET'])
@token_required
def get_commission_stats():
    """获取提成统计"""
    try:
        user_id = request.args.get('userId', '')
        salary_month = request.args.get('salaryMonth', '')
        
        query = db_session.query(CommissionRecord)
        
        if user_id:
            query = query.filter(CommissionRecord.user_id == int(user_id))
        
        if salary_month:
            query = query.filter(CommissionRecord.salary_month == salary_month)
        
        items = query.all()
        
        total_amount = sum(float(i.commission_amount or 0) for i in items)
        confirmed_amount = sum(float(i.commission_amount or 0) for i in items if i.confirm_status == 1)
        pending_amount = total_amount - confirmed_amount
        
        return {
            'code': 0,
            'data': {
                'totalCount': len(items),
                'totalAmount': total_amount,
                'confirmedAmount': confirmed_amount,
                'pendingAmount': pending_amount,
                'confirmedCount': len([i for i in items if i.confirm_status == 1]),
                'pendingCount': len([i for i in items if i.confirm_status == 0])
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/commission/export', methods=['POST'])
@token_required
def export_commission():
    """导出提成数据"""
    try:
        data = request.get_json()
        
        user_id = data.get('userId', '')
        salary_month = data.get('salaryMonth', '')
        
        query = db_session.query(CommissionRecord)
        
        if user_id:
            query = query.filter(CommissionRecord.user_id == int(user_id))
        
        if salary_month:
            query = query.filter(CommissionRecord.salary_month == salary_month)
        
        items = query.order_by(CommissionRecord.created_at.desc()).all()
        
        return {
            'code': 0,
            'data': [item.to_dict() for item in items]
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/collectors', methods=['GET'])
@token_required
def get_collectors():
    """获取催收员列表"""
    try:
        from app.models.system import SysUser, SysUserRole, SysRole
        from sqlalchemy import or_
        
        collector_roles = db_session.query(SysRole).filter(
            or_(
                SysRole.role_code == 'phone_collector',
                SysRole.role_code == 'visit_collector',
                SysRole.role_code == 'collection_manager'
            )
        ).all()
        
        if not collector_roles:
            return {'code': 0, 'data': []}
        
        role_ids = [r.id for r in collector_roles]
        
        user_ids = db_session.query(SysUserRole.user_id).filter(
            SysUserRole.role_id.in_(role_ids)
        ).distinct().all()
        
        if not user_ids:
            return {'code': 0, 'data': []}
        
        users = db_session.query(SysUser).filter(
            SysUser.id.in_([u[0] for u in user_ids]),
            SysUser.status == 1
        ).all()
        
        return {'code': 0, 'data': [{'id': u.id, 'realName': u.real_name} for u in users]}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}
