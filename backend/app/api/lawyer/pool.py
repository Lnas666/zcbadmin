from flask import Blueprint, request, g
from app import db_session
from app.models.case import LawsuitPool, LawsuitCase, CasePool
from app.models.system import SysUser
from app.utils.auth import token_required
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date
from decimal import Decimal

bp = Blueprint('lawsuit_pool', __name__)


@bp.route('/list', methods=['GET'])
@token_required
def get_pool_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        pool_no = request.args.get('poolNo', '')
        case_no = request.args.get('caseNo', '')
        debtor_name = request.args.get('debtorName', '')
        status = request.args.get('status', '')
        
        query = db_session.query(LawsuitPool).filter(LawsuitPool.del_flag == 0)
        
        if pool_no:
            query = query.filter(LawsuitPool.pool_no.like(f'%{pool_no}%'))
        if case_no:
            query = query.filter(LawsuitPool.case_no.like(f'%{case_no}%'))
        if debtor_name:
            query = query.filter(LawsuitPool.debtor_name.like(f'%{debtor_name}%'))
        if status != '':
            query = query.filter(LawsuitPool.status == int(status))
        
        total = query.count()
        items = query.order_by(LawsuitPool.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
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


@bp.route('/submit', methods=['POST'])
@token_required
def submit_to_pool():
    try:
        user_id = g.current_user_id
        user = db_session.query(SysUser).get(user_id)
        
        data = request.get_json()
        case_id = data.get('caseId')
        
        if not case_id:
            return {'code': 400, 'message': '请选择案件'}
        
        case = db_session.query(CasePool).get(case_id)
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        existing = db_session.query(LawsuitPool).filter(
            LawsuitPool.case_id == case_id,
            LawsuitPool.status == 0,
            LawsuitPool.del_flag == 0
        ).first()
        if existing:
            return {'code': 400, 'message': '该案件已在公海池中'}
        
        today = date.today()
        count = db_session.query(LawsuitPool).filter(
            LawsuitPool.pool_no.like(f'LP{today.strftime("%Y%m%d")}%')
        ).count()
        pool_no = f'LP{today.strftime("%Y%m%d")}{str(count + 1).zfill(4)}'
        
        pool = LawsuitPool(
            id=generate_distributed_id(),
            pool_no=pool_no,
            case_id=case_id,
            case_no=case.case_no,
            debtor_name=case.debtor_name,
            debtor_phone=case.debtor_phone,
            debt_amount=case.debt_amount or 0,
            overdue_days=case.overdue_days or 0,
            submitter_id=user_id,
            submitter_name=user.real_name if user else '',
            urgent_level=data.get('urgentLevel', 'P2'),
            status=0
        )
        
        case.lawsuit_status = 1
        
        db_session.add(pool)
        db_session.commit()
        
        return {'code': 0, 'message': '提交成功', 'data': pool.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:pool_id>/take', methods=['POST'])
@token_required
def take_case(pool_id):
    try:
        user_id = g.current_user_id
        user = db_session.query(SysUser).get(user_id)
        
        pool = db_session.query(LawsuitPool).get(pool_id)
        if not pool:
            return {'code': 404, 'message': '公海案件不存在'}
        
        if pool.status != 0:
            return {'code': 400, 'message': '该案件已被接案'}
        
        case = db_session.query(CasePool).get(pool.case_id)
        
        today = date.today()
        count = db_session.query(LawsuitCase).filter(
            LawsuitCase.lawsuit_no.like(f'LS{today.strftime("%Y%m%d")}%')
        ).count()
        lawsuit_no = f'LS{today.strftime("%Y%m%d")}{str(count + 1).zfill(4)}'
        
        lawsuit = LawsuitCase(
            id=generate_distributed_id(),
            lawsuit_no=lawsuit_no,
            case_id=pool.case_id,
            case_no=pool.case_no,
            lawyer_id=user_id,
            lawyer_name=user.real_name if user else '',
            lawsuit_status=0,
            lawsuit_stage=0,
            submit_time=datetime.now()
        )
        
        db_session.add(lawsuit)
        db_session.flush()
        
        pool.status = 1
        pool.lawyer_id = user_id
        pool.lawyer_name = user.real_name if user else ''
        pool.take_time = datetime.now()
        pool.lawsuit_id = lawsuit.id
        
        if case:
            case.lawsuit_status = 1
        
        db_session.commit()
        
        return {
            'code': 0,
            'message': '接案成功',
            'data': {
                'pool': pool.to_dict(),
                'lawsuit': lawsuit.to_dict()
            }
        }
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:pool_id>', methods=['DELETE'])
@token_required
def delete_pool(pool_id):
    try:
        pool = db_session.query(LawsuitPool).get(pool_id)
        if not pool:
            return {'code': 404, 'message': '公海案件不存在'}
        
        if pool.status == 1:
            return {'code': 400, 'message': '已接案的案件不能删除'}
        
        pool.del_flag = 1
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
