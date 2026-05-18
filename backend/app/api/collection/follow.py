from flask import Blueprint, request, g
from app import db_session
from app.models.case import CollectionRecord
from app.utils.auth import token_required, paginate_query
from app.utils.snowflake import generate_distributed_id
from datetime import datetime

bp = Blueprint('follow', __name__)


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    """获取跟进记录列表"""
    try:
        from app.utils.permission import get_data_scope_user_ids
        from sqlalchemy import or_
        
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(CollectionRecord)
        
        user_ids = get_data_scope_user_ids(g.current_user_id)
        if user_ids is not None:
            query = query.filter(CollectionRecord.handler_id.in_(user_ids))
        
        case_no = request.args.get('caseNo')
        if case_no:
            query = query.filter(CollectionRecord.case_no.like(f'%{case_no}%'))
        
        debtor_name = request.args.get('debtorName')
        if debtor_name:
            query = query.filter(CollectionRecord.debtor_name.like(f'%{debtor_name}%'))
        
        follow_type = request.args.get('followType')
        if follow_type:
            query = query.filter(CollectionRecord.follow_type == follow_type)
        
        follow_result = request.args.get('followResult')
        if follow_result:
            query = query.filter(CollectionRecord.follow_result == follow_result)
        
        handler_id = request.args.get('handlerId')
        if handler_id:
            query = query.filter(CollectionRecord.handler_id == handler_id)
        
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        if start_date and end_date:
            query = query.filter(CollectionRecord.created_at.between(start_date, end_date))
        
        query = query.order_by(CollectionRecord.created_at.desc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
def create():
    """新增跟进记录"""
    try:
        data = request.get_json()
        
        if not data.get('case_id'):
            return {'code': 400, 'message': '案件ID不能为空'}
        
        from app.models.case import CasePool
        case = db_session.query(CasePool).get(data.get('case_id'))
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        record = CollectionRecord(
            id=generate_distributed_id(),
            case_id=data.get('case_id'),
            case_no=case.case_no,
            debtor_name=case.debtor_name,
            debtor_phone=case.debtor_phone,
            follow_type=data.get('follow_type', '电话'),
            follow_result=data.get('follow_result', ''),
            follow_content=data.get('follow_content', ''),
            promise_amount=data.get('promise_amount', 0),
            promise_date=data.get('promise_date'),
            next_follow_time=data.get('next_follow_time'),
            handler_id=g.current_user_id,
            handler_name=user.real_name if user else '',
            created_at=datetime.now()
        )
        
        db_session.add(record)
        
        case.last_follow_time = datetime.now()
        if data.get('promise_amount') and data.get('promise_date'):
            case.promise_amount = data.get('promise_amount')
            case.promise_date = data.get('promise_date')
        
        db_session.commit()
        
        return {'code': 0, 'message': '跟进成功', 'data': {'id': record.id}}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:record_id>', methods=['PUT'])
@token_required
def update(record_id):
    """更新跟进记录"""
    try:
        record = db_session.query(CollectionRecord).get(record_id)
        
        if not record:
            return {'code': 404, 'message': '跟进记录不存在'}
        
        data = request.get_json()
        
        if 'follow_type' in data:
            record.follow_type = data['follow_type']
        
        if 'follow_result' in data:
            record.follow_result = data['follow_result']
        
        if 'follow_content' in data:
            record.follow_content = data['follow_content']
        
        if 'promise_amount' in data:
            record.promise_amount = data['promise_amount']
        
        if 'promise_date' in data:
            record.promise_date = data['promise_date']
        
        if 'next_follow_time' in data:
            record.next_follow_time = data['next_follow_time']
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:record_id>', methods=['DELETE'])
@token_required
def delete(record_id):
    """删除跟进记录"""
    try:
        record = db_session.query(CollectionRecord).get(record_id)
        
        if not record:
            return {'code': 404, 'message': '跟进记录不存在'}
        
        db_session.delete(record)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/stats', methods=['GET'])
@token_required
def get_stats():
    """获取跟进统计"""
    try:
        from sqlalchemy import func
        
        case_id = request.args.get('caseId')
        
        query = db_session.query(CollectionRecord)
        if case_id:
            query = query.filter(CollectionRecord.case_id == case_id)
        
        total = query.count()
        
        type_stats = db_session.query(
            CollectionRecord.follow_type,
            func.count(CollectionRecord.id).label('count')
        )
        if case_id:
            type_stats = type_stats.filter(CollectionRecord.case_id == case_id)
        type_stats = type_stats.group_by(CollectionRecord.follow_type).all()
        
        result_stats = db_session.query(
            CollectionRecord.follow_result,
            func.count(CollectionRecord.id).label('count')
        )
        if case_id:
            result_stats = result_stats.filter(CollectionRecord.case_id == case_id)
        result_stats = result_stats.group_by(CollectionRecord.follow_result).all()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'byType': {item.follow_type: item.count for item in type_stats},
                'byResult': {item.follow_result: item.count for item in result_stats}
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}
