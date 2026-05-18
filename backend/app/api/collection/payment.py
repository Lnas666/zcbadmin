from flask import Blueprint, request, g
from app import db_session
from app.models.case import PaymentRecord
from app.utils.auth import token_required, paginate_query
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, timedelta
from sqlalchemy import func
import uuid

bp = Blueprint('payment', __name__)


def generate_payment_no():
    """生成回款单号"""
    return f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4().int)[:4]}"


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    """获取回款记录列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(PaymentRecord)
        
        case_no = request.args.get('caseNo')
        if case_no:
            query = query.filter(PaymentRecord.case_no.like(f'%{case_no}%'))
        
        collector_name = request.args.get('collectorName')
        if collector_name:
            query = query.filter(PaymentRecord.collector_name.like(f'%{collector_name}%'))
        
        verify_status = request.args.get('verifyStatus')
        if verify_status is not None:
            query = query.filter(PaymentRecord.verify_status == int(verify_status))
        
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        if start_date and end_date:
            query = query.filter(PaymentRecord.payment_date.between(start_date, end_date))
        
        query = query.order_by(PaymentRecord.created_at.desc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
def create():
    """新增回款登记"""
    try:
        data = request.get_json()
        
        if not data.get('case_id'):
            return {'code': 400, 'message': '案件ID不能为空'}
        
        if not data.get('payment_amount'):
            return {'code': 400, 'message': '回款金额不能为空'}
        
        from app.models.case import CasePool
        case = db_session.query(CasePool).get(data.get('case_id'))
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        record = PaymentRecord(
            id=generate_distributed_id(),
            payment_no=generate_payment_no(),
            case_id=data.get('case_id'),
            case_no=case.case_no,
            debtor_name=case.debtor_name,
            payment_amount=data.get('payment_amount'),
            payment_type=data.get('payment_type', '本金'),
            payment_method=data.get('payment_method', '银行转账'),
            payment_date=data.get('payment_date', datetime.now().strftime('%Y-%m-%d')),
            collector_id=g.current_user_id,
            collector_name=user.real_name if user else '',
            verify_status=0,
            remark=data.get('remark', ''),
            created_at=datetime.now()
        )
        
        db_session.add(record)
        db_session.commit()
        
        return {'code': 0, 'message': '登记成功', 'data': {'id': record.id}}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:payment_id>/audit', methods=['POST'])
@token_required
def audit(payment_id):
    """审核回款"""
    try:
        data = request.get_json()
        
        record = db_session.query(PaymentRecord).get(payment_id)
        if not record:
            return {'code': 404, 'message': '回款记录不存在'}
        
        if record.verify_status != 0:
            return {'code': 400, 'message': '该记录已审核'}
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        record.verify_status = data.get('status', 1)
        record.verify_time = datetime.now()
        record.verify_user_id = g.current_user_id
        record.verify_user_name = user.real_name if user else ''
        record.verify_remark = data.get('remark', '')
        
        if data.get('status') == 1:
            from app.models.case import CasePool
            case = db_session.query(CasePool).get(record.case_id)
        
        db_session.commit()
        
        return {'code': 0, 'message': '审核成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/report', methods=['GET'])
@token_required
def get_report():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(PaymentRecord).filter(
            PaymentRecord.verify_status == 1
        )
        
        project_id = request.args.get('projectId')
        if project_id:
            from app.models.case import CasePool
            case_ids = db_session.query(CasePool.id).filter(
                CasePool.project_id == int(project_id)
            ).all()
            query = query.filter(PaymentRecord.case_id.in_([c[0] for c in case_ids]))
        
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        if start_date:
            query = query.filter(PaymentRecord.payment_date >= start_date)
        if end_date:
            query = query.filter(PaymentRecord.payment_date <= end_date)
        
        query = query.order_by(PaymentRecord.payment_date.desc())
        
        result = paginate_query(query, page, per_page)
        
        items = []
        for item in result.get('items', []):
            data = {
                'paymentDate': item.payment_date,
                'caseNo': item.case_no,
                'debtorName': item.debtor_name,
                'amount': item.payment_amount,
                'paymentType': item.payment_type,
                'collectorName': item.collector_name,
                'remark': item.remark
            }
            
            if item.case_id:
                from app.models.case import CasePool
                case = db_session.query(CasePool).get(item.case_id)
                if case and case.project_id:
                    from app.models.case import Project
                    project = db_session.query(Project).get(case.project_id)
                    data['projectName'] = project.project_name if project else ''
            
            items.append(data)
        
        result['items'] = items
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/stat', methods=['GET'])
@token_required
def get_stat():
    try:
        today = datetime.now().strftime('%Y-%m-%d')
        month_start = datetime.now().replace(day=1).strftime('%Y-%m-%d')
        
        total_result = db_session.query(
            func.sum(PaymentRecord.payment_amount),
            func.count(PaymentRecord.id)
        ).filter(PaymentRecord.verify_status == 1).first()
        
        total_amount = total_result[0] or 0
        total_count = total_result[1] or 0
        
        month_result = db_session.query(
            func.sum(PaymentRecord.payment_amount)
        ).filter(
            PaymentRecord.verify_status == 1,
            PaymentRecord.payment_date >= month_start
        ).first()
        month_amount = month_result[0] or 0
        
        today_result = db_session.query(
            func.sum(PaymentRecord.payment_amount)
        ).filter(
            PaymentRecord.verify_status == 1,
            PaymentRecord.payment_date == today
        ).first()
        today_amount = today_result[0] or 0
        
        return {
            'code': 0,
            'data': {
                'totalAmount': float(total_amount),
                'totalCount': total_count,
                'monthAmount': float(month_amount),
                'todayAmount': float(today_amount)
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/stats/detail', methods=['GET'])
@token_required
def get_detail_stats():
    """获取详细还款统计"""
    try:
        project_id = request.args.get('projectId')
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        collector_id = request.args.get('collectorId')
        
        query = db_session.query(PaymentRecord).filter(PaymentRecord.verify_status == 1)
        
        if project_id:
            from app.models.case import CasePool
            case_ids = db_session.query(CasePool.id).filter(
                CasePool.project_id == int(project_id)
            ).all()
            if case_ids:
                query = query.filter(PaymentRecord.case_id.in_([c[0] for c in case_ids]))
        
        if start_date:
            query = query.filter(PaymentRecord.payment_date >= start_date)
        if end_date:
            query = query.filter(PaymentRecord.payment_date <= end_date)
        if collector_id:
            query = query.filter(PaymentRecord.collector_id == int(collector_id))
        
        total_amount = db_session.query(func.sum(PaymentRecord.payment_amount)).filter(
            PaymentRecord.verify_status == 1
        ).scalar() or 0
        
        by_type = db_session.query(
            PaymentRecord.payment_type,
            func.sum(PaymentRecord.payment_amount).label('amount'),
            func.count(PaymentRecord.id).label('count')
        ).filter(PaymentRecord.verify_status == 1).group_by(PaymentRecord.payment_type).all()
        
        by_method = db_session.query(
            PaymentRecord.payment_method,
            func.sum(PaymentRecord.payment_amount).label('amount'),
            func.count(PaymentRecord.id).label('count')
        ).filter(PaymentRecord.verify_status == 1).group_by(PaymentRecord.payment_method).all()
        
        daily_stats = db_session.query(
            PaymentRecord.payment_date,
            func.sum(PaymentRecord.payment_amount).label('amount'),
            func.count(PaymentRecord.id).label('count')
        ).filter(PaymentRecord.verify_status == 1).group_by(PaymentRecord.payment_date).order_by(PaymentRecord.payment_date.desc()).limit(30).all()
        
        return {
            'code': 0,
            'data': {
                'totalAmount': float(total_amount),
                'byType': [{'type': item.payment_type, 'amount': float(item.amount), 'count': item.count} for item in by_type],
                'byMethod': [{'method': item.payment_method, 'amount': float(item.amount), 'count': item.count} for item in by_method],
                'dailyStats': [{'date': item.payment_date, 'amount': float(item.amount), 'count': item.count} for item in daily_stats]
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}
