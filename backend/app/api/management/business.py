from flask import Blueprint, request, jsonify
from app.models.case import Case, Project
from app.models.user import User
from app.models.follow import FollowRecord
from app.models.payment import PaymentRecord
from app.extensions import db
from app.utils.auth import token_required
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
import calendar

bp = Blueprint('management_business', __name__, url_prefix='/management/business')

@bp.route('/rank', methods=['GET'])
@token_required
def get_rank():
    project_id = request.args.get('projectId')
    date_str = request.args.get('date')
    
    if not project_id or not date_str:
        return {'code': 400, 'message': '缺少参数'}
    
    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d')
        date_start = target_date.replace(hour=0, minute=0, second=0)
        date_end = target_date.replace(hour=23, minute=59, second=59)
    except:
        return {'code': 400, 'message': '日期格式错误'}
    
    project_members = db.session.query(User).join(
        Project, Project.manager_id == User.id
    ).filter(Project.id == int(project_id)).all()
    
    if not project_members:
        project = db.session.query(Project).filter(Project.id == int(project_id)).first()
        if project and project.manager_id:
            project_members = [db.session.query(User).filter(User.id == project.manager_id).first()]
    
    rank_list = []
    
    for member in project_members:
        if not member:
            continue
        
        follow_count = db.session.query(func.count(FollowRecord.id)).filter(
            and_(
                FollowRecord.handler_id == member.id,
                FollowRecord.created_at >= date_start,
                FollowRecord.created_at <= date_end
            )
        ).scalar() or 0
        
        record_count = db.session.query(func.count(FollowRecord.id)).filter(
            and_(
                FollowRecord.handler_id == member.id,
                FollowRecord.created_at >= date_start,
                FollowRecord.created_at <= date_end,
                FollowRecord.follow_content != None,
                FollowRecord.follow_content != ''
            )
        ).scalar() or 0
        
        payment_result = db.session.query(func.sum(PaymentRecord.payment_amount)).filter(
            and_(
                PaymentRecord.handler_id == member.id,
                PaymentRecord.created_at >= date_start,
                PaymentRecord.created_at <= date_end,
                PaymentRecord.verify_status == 1
            )
        ).scalar() or 0
        
        total_debt = db.session.query(func.sum(Case.debt_amount)).filter(
            Case.current_handler_id == member.id
        ).scalar() or 0
        
        total_paid = db.session.query(func.sum(PaymentRecord.payment_amount)).filter(
            and_(
                PaymentRecord.handler_id == member.id,
                PaymentRecord.verify_status == 1
            )
        ).scalar() or 0
        
        collect_rate = round(total_paid / total_debt * 100, 2) if total_debt > 0 else 0
        
        attendance_rate = 100 if follow_count > 0 else 0
        
        rank_list.append({
            'userId': member.id,
            'userName': member.real_name or member.username,
            'followCount': follow_count,
            'recordCount': record_count,
            'paymentAmount': float(payment_result) if payment_result else 0,
            'collectRate': collect_rate,
            'attendanceRate': attendance_rate
        })
    
    rank_list.sort(key=lambda x: x['paymentAmount'], reverse=True)
    
    return {'code': 0, 'data': rank_list}

@bp.route('/key-customers', methods=['GET'])
@token_required
def get_key_customers():
    project_id = request.args.get('projectId')
    
    if not project_id:
        return {'code': 400, 'message': '缺少项目ID'}
    
    key_cases = db.session.query(Case).filter(
        and_(
            Case.project_id == int(project_id),
            Case.del_flag == 0,
            Case.case_status == 1,
            or_(
                Case.debt_amount >= 50000,
                Case.overdue_days >= 180
            )
        )
    ).order_by(Case.debt_amount.desc()).limit(20).all()
    
    result = []
    for case in key_cases:
        last_follow = db.session.query(FollowRecord).filter(
            FollowRecord.case_id == case.id
        ).order_by(FollowRecord.created_at.desc()).first()
        
        collector = db.session.query(User).filter(User.id == case.current_handler_id).first()
        
        result.append({
            'caseId': str(case.id),
            'caseNo': case.case_no,
            'debtorName': case.debtor_name,
            'debtAmount': float(case.debt_amount) if case.debt_amount else 0,
            'collectorName': collector.real_name if collector else '-',
            'overdueDays': case.overdue_days or 0,
            'lastFollowTime': last_follow.created_at.strftime('%Y-%m-%d %H:%M') if last_follow else '-'
        })
    
    return {'code': 0, 'data': result}

@bp.route('/trend', methods=['GET'])
@token_required
def get_trend():
    project_id = request.args.get('projectId')
    days = request.args.get('days', 30, type=int)
    
    if not project_id:
        return {'code': 400, 'message': '缺少项目ID'}
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    dates = []
    follow_counts = []
    payment_counts = []
    payment_amounts = []
    
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.strftime('%Y-%m-%d')
        dates.append(date_str)
        
        day_start = current_date.replace(hour=0, minute=0, second=0)
        day_end = current_date.replace(hour=23, minute=59, second=59)
        
        follow_count = db.session.query(func.count(FollowRecord.id)).join(
            Case, Case.id == FollowRecord.case_id
        ).filter(
            and_(
                Case.project_id == int(project_id),
                FollowRecord.created_at >= day_start,
                FollowRecord.created_at <= day_end
            )
        ).scalar() or 0
        follow_counts.append(follow_count)
        
        payment_count = db.session.query(func.count(PaymentRecord.id)).join(
            Case, Case.id == PaymentRecord.case_id
        ).filter(
            and_(
                Case.project_id == int(project_id),
                PaymentRecord.created_at >= day_start,
                PaymentRecord.created_at <= day_end,
                PaymentRecord.verify_status == 1
            )
        ).scalar() or 0
        payment_counts.append(payment_count)
        
        payment_amount = db.session.query(func.sum(PaymentRecord.payment_amount)).join(
            Case, Case.id == PaymentRecord.case_id
        ).filter(
            and_(
                Case.project_id == int(project_id),
                PaymentRecord.created_at >= day_start,
                PaymentRecord.created_at <= day_end,
                PaymentRecord.verify_status == 1
            )
        ).scalar() or 0
        payment_amounts.append(float(payment_amount) if payment_amount else 0)
        
        current_date += timedelta(days=1)
    
    return {
        'code': 0,
        'data': {
            'dates': dates,
            'followCounts': follow_counts,
            'paymentCounts': payment_counts,
            'paymentAmounts': payment_amounts
        }
    }

@bp.route('/stage-stats', methods=['GET'])
@token_required
def get_stage_stats():
    project_id = request.args.get('projectId')
    
    if not project_id:
        return {'code': 400, 'message': '缺少项目ID'}
    
    status_counts = db.session.query(
        Case.case_status,
        func.count(Case.id)
    ).filter(
        and_(
            Case.project_id == int(project_id),
            Case.del_flag == 0
        )
    ).group_by(Case.case_status).all()
    
    status_map = {
        0: '待分配',
        1: '催收中',
        2: '已结案',
        3: '已暂停',
        4: '已停催'
    }
    
    color_map = {
        0: '#909399',
        1: '#e6a23c',
        2: '#67c23a',
        3: '#f56c6c',
        4: '#c0c4cc'
    }
    
    lawsuit_count = db.session.query(func.count(Case.id)).filter(
        and_(
            Case.project_id == int(project_id),
            Case.del_flag == 0,
            Case.lawsuit_status >= 1
        )
    ).scalar() or 0
    
    result_list = []
    for status, count in status_counts:
        result_list.append({
            'value': count,
            'name': status_map.get(status, '未知'),
            'itemStyle': {'color': color_map.get(status, '#909399')}
        })
    
    if lawsuit_count > 0:
        result_list.append({
            'value': lawsuit_count,
            'name': '已起诉',
            'itemStyle': {'color': '#f56c6c'}
        })
    
    return {'code': 0, 'data': {'list': result_list}}

@bp.route('/efficiency', methods=['GET'])
@token_required
def get_efficiency():
    project_id = request.args.get('projectId')
    stat_type = request.args.get('type', 'week')
    
    if not project_id:
        return {'code': 400, 'message': '缺少项目ID'}
    
    labels = []
    follow_counts = []
    valid_counts = []
    payment_counts = []
    
    if stat_type == 'week':
        end_date = datetime.now()
        for i in range(4):
            week_end = end_date - timedelta(weeks=i)
            week_start = week_end - timedelta(days=7)
            
            labels.insert(0, f'第{4-i}周')
            
            follow_count = db.session.query(func.count(FollowRecord.id)).join(
                Case, Case.id == FollowRecord.case_id
            ).filter(
                and_(
                    Case.project_id == int(project_id),
                    FollowRecord.created_at >= week_start,
                    FollowRecord.created_at <= week_end
                )
            ).scalar() or 0
            follow_counts.insert(0, follow_count)
            
            valid_count = db.session.query(func.count(FollowRecord.id)).join(
                Case, Case.id == FollowRecord.case_id
            ).filter(
                and_(
                    Case.project_id == int(project_id),
                    FollowRecord.created_at >= week_start,
                    FollowRecord.created_at <= week_end,
                    FollowRecord.follow_result.in_(['有效', '承诺还款', '部分还款'])
                )
            ).scalar() or 0
            valid_counts.insert(0, valid_count)
            
            payment_count = db.session.query(func.count(PaymentRecord.id)).join(
                Case, Case.id == PaymentRecord.case_id
            ).filter(
                and_(
                    Case.project_id == int(project_id),
                    PaymentRecord.created_at >= week_start,
                    PaymentRecord.created_at <= week_end,
                    PaymentRecord.verify_status == 1
                )
            ).scalar() or 0
            payment_counts.insert(0, payment_count)
    else:
        end_date = datetime.now()
        for i in range(6):
            month_end = end_date.replace(day=1) - timedelta(days=1) if i > 0 else end_date
            month_start = month_end.replace(day=1)
            
            labels.insert(0, month_start.strftime('%m月'))
            
            follow_count = db.session.query(func.count(FollowRecord.id)).join(
                Case, Case.id == FollowRecord.case_id
            ).filter(
                and_(
                    Case.project_id == int(project_id),
                    FollowRecord.created_at >= month_start,
                    FollowRecord.created_at <= month_end
                )
            ).scalar() or 0
            follow_counts.insert(0, follow_count)
            
            valid_count = db.session.query(func.count(FollowRecord.id)).join(
                Case, Case.id == FollowRecord.case_id
            ).filter(
                and_(
                    Case.project_id == int(project_id),
                    FollowRecord.created_at >= month_start,
                    FollowRecord.created_at <= month_end,
                    FollowRecord.follow_result.in_(['有效', '承诺还款', '部分还款'])
                )
            ).scalar() or 0
            valid_counts.insert(0, valid_count)
            
            payment_count = db.session.query(func.count(PaymentRecord.id)).join(
                Case, Case.id == PaymentRecord.case_id
            ).filter(
                and_(
                    Case.project_id == int(project_id),
                    PaymentRecord.created_at >= month_start,
                    PaymentRecord.created_at <= month_end,
                    PaymentRecord.verify_status == 1
                )
            ).scalar() or 0
            payment_counts.insert(0, payment_count)
            
            end_date = month_start - timedelta(days=1)
    
    return {
        'code': 0,
        'data': {
            'labels': labels,
            'followCounts': follow_counts,
            'validCounts': valid_counts,
            'paymentCounts': payment_counts
        }
    }

@bp.route('/expected-payments', methods=['GET'])
@token_required
def get_expected_payments():
    project_id = request.args.get('projectId')
    
    if not project_id:
        return {'code': 400, 'message': '缺少项目ID'}
    
    expected_cases = db.session.query(Case).filter(
        and_(
            Case.project_id == int(project_id),
            Case.del_flag == 0,
            Case.case_status == 1,
            Case.expected_payment_amount != None,
            Case.expected_payment_amount > 0
        )
    ).order_by(Case.expected_payment_date).all()
    
    result = []
    for case in expected_cases:
        collector = db.session.query(User).filter(User.id == case.current_handler_id).first()
        
        result.append({
            'caseId': str(case.id),
            'caseNo': case.case_no,
            'debtorName': case.debtor_name,
            'debtAmount': float(case.debt_amount) if case.debt_amount else 0,
            'expectedAmount': float(case.expected_payment_amount) if case.expected_payment_amount else 0,
            'expectedDate': case.expected_payment_date.strftime('%Y-%m-%d') if case.expected_payment_date else '-',
            'collectorName': collector.real_name if collector else '-',
            'remark': case.expected_payment_remark or '-',
            'createdAt': case.created_at.strftime('%Y-%m-%d %H:%M') if case.created_at else '-'
        })
    
    return {'code': 0, 'data': result}
