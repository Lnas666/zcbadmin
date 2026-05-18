from flask import Blueprint, request, g
from app import db_session
from app.models.case import PaymentRecord, CasePool, CaseLog
from app.models.system import SysUser
from app.utils.auth import token_required
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import func

bp = Blueprint('finance_payment', __name__)


@bp.route('/list', methods=['GET'])
@token_required
def get_payment_list():
    """获取还款列表（财务用）"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        verify_status = request.args.get('verifyStatus', '')
        payment_type = request.args.get('paymentType', '')
        case_no = request.args.get('caseNo', '')
        collector_id = request.args.get('collectorId', '')
        start_date = request.args.get('startDate', '')
        end_date = request.args.get('endDate', '')
        
        query = db_session.query(PaymentRecord).join(
            CasePool, PaymentRecord.case_id == CasePool.id
        )
        
        if verify_status != '':
            query = query.filter(PaymentRecord.verify_status == int(verify_status))
        
        if payment_type:
            query = query.filter(PaymentRecord.payment_type == payment_type)
        
        if case_no:
            query = query.filter(PaymentRecord.case_no.like(f'%{case_no}%'))
        
        if collector_id:
            query = query.filter(PaymentRecord.collector_id == int(collector_id))
        
        if start_date:
            query = query.filter(PaymentRecord.payment_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
        
        if end_date:
            query = query.filter(PaymentRecord.payment_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
        
        total = query.count()
        payments = query.order_by(PaymentRecord.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        pending_count = db_session.query(PaymentRecord).filter(PaymentRecord.verify_status == 0).count()
        pending_amount = db_session.query(PaymentRecord).filter(PaymentRecord.verify_status == 0).with_entities(
            func.sum(PaymentRecord.payment_amount)
        ).scalar() or 0
        
        today = date.today()
        today_count = db_session.query(PaymentRecord).filter(
            PaymentRecord.verify_status == 0,
            func.date(PaymentRecord.created_at) == today
        ).count()
        
        list_data = []
        for p in payments:
            case = db_session.query(CasePool).get(p.case_id)
            list_data.append({
                'id': str(p.id),
                'paymentNo': p.payment_no,
                'caseId': str(p.case_id),
                'caseNo': p.case_no,
                'debtorName': case.debtor_name if case else '',
                'paymentAmount': float(p.payment_amount) if p.payment_amount else 0,
                'principalAmount': float(p.principal_amount) if p.principal_amount else 0,
                'interestAmount': float(p.interest_amount) if p.interest_amount else 0,
                'penaltyAmount': float(p.penalty_amount) if p.penalty_amount else 0,
                'lawsuitFee': float(p.lawsuit_fee) if p.lawsuit_fee else 0,
                'paymentType': p.payment_type,
                'paymentMethod': p.payment_method,
                'paymentDate': p.payment_date.isoformat() if p.payment_date else None,
                'paymentVoucher': p.payment_voucher,
                'verifyStatus': p.verify_status,
                'verifyTime': p.verify_time.isoformat() if p.verify_time else None,
                'verifyUserId': p.verify_user_id,
                'verifyUserName': p.verify_user_name,
                'collectorId': p.collector_id,
                'collectorName': p.collector_name,
                'remark': p.remark,
                'createdAt': p.created_at.strftime('%Y-%m-%d %H:%M:%S') if p.created_at else None
            })
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': list_data,
                'total': total,
                'stats': {
                    'pendingCount': pending_count,
                    'pendingAmount': float(pending_amount),
                    'todayCount': today_count
                }
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-verify', methods=['POST'])
@token_required
def batch_verify_payment():
    """批量确认还款"""
    try:
        data = request.get_json()
        ids = data.get('ids', [])
        
        if not ids:
            return {'code': 400, 'message': '请选择要确认的还款记录'}
        
        user = db_session.query(SysUser).get(g.current_user_id)
        
        for payment_id in ids:
            payment = db_session.query(PaymentRecord).get(int(payment_id))
            if payment and payment.verify_status == 0:
                payment.verify_status = 1
                payment.verify_time = datetime.now()
                payment.verify_user_id = g.current_user_id
                payment.verify_user_name = user.real_name if user else ''
                
                log = CaseLog(
                    id=generate_distributed_id(),
                    case_id=payment.case_id,
                    log_type='还款确认',
                    log_content=f'还款单号：{payment.payment_no}，金额：{payment.payment_amount}元，已确认入账',
                    operator_id=g.current_user_id,
                    operator_name=user.real_name if user else '',
                    created_at=datetime.now()
                )
                db_session.add(log)
                
                case = db_session.query(CasePool).get(payment.case_id)
                if case and case.current_handler_id:
                    from app.models.workflow import Notification
                    import json
                    notify = Notification(
                        id=generate_distributed_id(),
                        title=f'还款已确认：{payment.payment_no}',
                        content=f'案件编号：{payment.case_no}，客户：{case.debtor_name}，还款金额：{float(payment.payment_amount)}元已确认入账，请及时分配提成。',
                        notification_type='payment',
                        priority=1,
                        sender_id=g.current_user_id,
                        sender_name=user.real_name if user else '',
                        receiver_id=case.current_handler_id,
                        extra_data=json.dumps({
                            'payment_id': str(payment.id),
                            'payment_no': payment.payment_no,
                            'case_id': str(payment.case_id),
                            'case_no': payment.case_no
                        })
                    )
                    db_session.add(notify)
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功确认 {len(ids)} 条还款记录'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/record', methods=['GET'])
@token_required
def get_payment_record():
    """获取已确认的还款记录"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        payment_type = request.args.get('paymentType', '')
        case_no = request.args.get('caseNo', '')
        collector_id = request.args.get('collectorId', '')
        project_id = request.args.get('projectId', '')
        start_date = request.args.get('startDate', '')
        end_date = request.args.get('endDate', '')
        
        query = db_session.query(PaymentRecord).join(
            CasePool, PaymentRecord.case_id == CasePool.id
        ).filter(PaymentRecord.verify_status == 1)
        
        if payment_type:
            query = query.filter(PaymentRecord.payment_type == payment_type)
        
        if case_no:
            query = query.filter(PaymentRecord.case_no.like(f'%{case_no}%'))
        
        if collector_id:
            query = query.filter(PaymentRecord.collector_id == int(collector_id))
        
        if project_id:
            query = query.filter(CasePool.project_id == int(project_id))
        
        if start_date:
            query = query.filter(PaymentRecord.payment_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
        
        if end_date:
            query = query.filter(PaymentRecord.payment_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
        
        total = query.count()
        payments = query.order_by(PaymentRecord.verify_time.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        total_count = db_session.query(PaymentRecord).filter(PaymentRecord.verify_status == 1).count()
        total_amount = db_session.query(PaymentRecord).filter(PaymentRecord.verify_status == 1).with_entities(
            func.sum(PaymentRecord.payment_amount)
        ).scalar() or 0
        
        today = date.today()
        today_amount = db_session.query(PaymentRecord).filter(
            PaymentRecord.verify_status == 1,
            func.date(PaymentRecord.verify_time) == today
        ).with_entities(func.sum(PaymentRecord.payment_amount)).scalar() or 0
        
        month_start = today.replace(day=1)
        month_amount = db_session.query(PaymentRecord).filter(
            PaymentRecord.verify_status == 1,
            PaymentRecord.verify_time >= month_start
        ).with_entities(func.sum(PaymentRecord.payment_amount)).scalar() or 0
        
        list_data = []
        for p in payments:
            case = db_session.query(CasePool).get(p.case_id)
            list_data.append({
                'id': p.id,
                'paymentNo': p.payment_no,
                'caseId': p.case_id,
                'caseNo': p.case_no,
                'projectId': case.project_id if case else None,
                'projectName': case.project_name if case else '',
                'debtorName': case.debtor_name if case else '',
                'paymentAmount': float(p.payment_amount) if p.payment_amount else 0,
                'principalAmount': float(p.principal_amount) if p.principal_amount else 0,
                'interestAmount': float(p.interest_amount) if p.interest_amount else 0,
                'penaltyAmount': float(p.penalty_amount) if p.penalty_amount else 0,
                'lawsuitFee': float(p.lawsuit_fee) if p.lawsuit_fee else 0,
                'paymentType': p.payment_type,
                'paymentMethod': p.payment_method,
                'paymentDate': p.payment_date.isoformat() if p.payment_date else None,
                'paymentVoucher': p.payment_voucher,
                'collectorId': p.collector_id,
                'collectorName': p.collector_name,
                'verifyUserId': p.verify_user_id,
                'verifyUserName': p.verify_user_name,
                'verifyTime': p.verify_time.strftime('%Y-%m-%d %H:%M:%S') if p.verify_time else None,
                'remark': p.remark
            })
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': list_data,
                'total': total,
                'stats': {
                    'totalCount': total_count,
                    'totalAmount': float(total_amount),
                    'monthAmount': float(month_amount),
                    'todayAmount': float(today_amount)
                }
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}
