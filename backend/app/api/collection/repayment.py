from flask import Blueprint, request, g
from app import db_session
from app.models.case import RepaymentRecord, CasePool, Project
from app.models.system import SysUser
from app.utils.auth import token_required, paginate_query
from datetime import datetime
from sqlalchemy import text

bp = Blueprint('repayment', __name__)

@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(RepaymentRecord).filter(RepaymentRecord.status == 1)
        
        project_id = request.args.get('projectId')
        if project_id:
            query = query.filter(RepaymentRecord.project_id == int(project_id))
        
        case_id = request.args.get('caseId')
        if case_id:
            query = query.filter(RepaymentRecord.case_id == int(case_id))
        
        start_date = request.args.get('startDate')
        if start_date:
            query = query.filter(RepaymentRecord.repayment_date >= start_date)
        
        end_date = request.args.get('endDate')
        if end_date:
            query = query.filter(RepaymentRecord.repayment_date <= end_date)
        
        repayment_type = request.args.get('repaymentType')
        if repayment_type:
            query = query.filter(RepaymentRecord.repayment_type == repayment_type)
        
        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(
                (RepaymentRecord.payer_name.like(f'%{keyword}%')) |
                (RepaymentRecord.repayment_no.like(f'%{keyword}%'))
            )
        
        query = query.order_by(RepaymentRecord.repayment_date.desc(), RepaymentRecord.created_at.desc())
        
        result = paginate_query(query, page, per_page)
        
        for item in result.get('list', []):
            case = db_session.query(CasePool).get(item.get('caseId'))
            if case:
                item['caseNo'] = case.case_no
                item['debtorName'] = case.debtor_name
            project = db_session.query(Project).get(item.get('projectId'))
            if project:
                item['projectName'] = project.project_name
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:repayment_id>', methods=['GET'])
@token_required
def get_detail(repayment_id):
    try:
        record = db_session.query(RepaymentRecord).get(repayment_id)
        
        if not record or record.status == 0:
            return {'code': 404, 'message': '回款记录不存在'}
        
        data = record.to_dict()
        
        case = db_session.query(CasePool).get(record.case_id)
        if case:
            data['caseNo'] = case.case_no
            data['debtorName'] = case.debtor_name
            data['debtAmount'] = float(case.debt_amount) if case.debt_amount else 0
        
        project = db_session.query(Project).get(record.project_id)
        if project:
            data['projectName'] = project.project_name
        
        return {'code': 0, 'data': data}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/create', methods=['POST'])
@token_required
def create():
    try:
        data = request.get_json()
        
        case_id = data.get('caseId')
        if not case_id:
            return {'code': 400, 'message': '请选择案件'}
        
        case = db_session.query(CasePool).get(case_id)
        if not case:
            return {'code': 400, 'message': '案件不存在'}
        
        amount = data.get('amount')
        if not amount or float(amount) <= 0:
            return {'code': 400, 'message': '回款金额必须大于0'}
        
        repayment_date = data.get('repaymentDate')
        if not repayment_date:
            return {'code': 400, 'message': '请选择回款日期'}
        
        count = db_session.query(RepaymentRecord).count()
        repayment_no = f"RP{datetime.now().strftime('%Y%m%d')}{str(count + 1).zfill(4)}"
        
        operator_name = ''
        if g.current_user_id:
            user = db_session.query(SysUser).get(g.current_user_id)
            if user:
                operator_name = user.real_name
        
        record = RepaymentRecord(
            case_id=case_id,
            project_id=case.project_id,
            repayment_no=repayment_no,
            amount=float(amount),
            principal_amount=float(data.get('principalAmount', 0)),
            interest_amount=float(data.get('interestAmount', 0)),
            penalty_amount=float(data.get('penaltyAmount', 0)),
            repayment_date=datetime.strptime(repayment_date, '%Y-%m-%d').date(),
            repayment_type=data.get('repaymentType'),
            payer_name=data.get('payerName'),
            payer_account=data.get('payerAccount'),
            receipt_no=data.get('receiptNo'),
            voucher_url=data.get('voucherUrl'),
            remark=data.get('remark'),
            operator_id=g.current_user_id,
            operator_name=operator_name
        )
        
        db_session.add(record)
        
        project = db_session.query(Project).get(case.project_id)
        if project:
            project.collected_amount = (project.collected_amount or 0) + float(amount)
        
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': record.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/update/<int:repayment_id>', methods=['PUT'])
@token_required
def update(repayment_id):
    try:
        record = db_session.query(RepaymentRecord).get(repayment_id)
        
        if not record or record.status == 0:
            return {'code': 404, 'message': '回款记录不存在'}
        
        data = request.get_json()
        
        old_amount = float(record.amount)
        new_amount = float(data.get('amount', old_amount))
        
        if new_amount <= 0:
            return {'code': 400, 'message': '回款金额必须大于0'}
        
        amount_diff = new_amount - old_amount
        
        record.amount = new_amount
        record.principal_amount = float(data.get('principalAmount', 0))
        record.interest_amount = float(data.get('interestAmount', 0))
        record.penalty_amount = float(data.get('penaltyAmount', 0))
        
        if data.get('repaymentDate'):
            record.repayment_date = datetime.strptime(data.get('repaymentDate'), '%Y-%m-%d').date()
        
        record.repayment_type = data.get('repaymentType')
        record.payer_name = data.get('payerName')
        record.payer_account = data.get('payerAccount')
        record.receipt_no = data.get('receiptNo')
        record.voucher_url = data.get('voucherUrl')
        record.remark = data.get('remark')
        
        if amount_diff != 0:
            project = db_session.query(Project).get(record.project_id)
            if project:
                project.collected_amount = (project.collected_amount or 0) + amount_diff
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功', 'data': record.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/delete/<int:repayment_id>', methods=['DELETE'])
@token_required
def delete(repayment_id):
    try:
        record = db_session.query(RepaymentRecord).get(repayment_id)
        
        if not record or record.status == 0:
            return {'code': 404, 'message': '回款记录不存在'}
        
        amount = float(record.amount)
        
        project = db_session.query(Project).get(record.project_id)
        if project:
            project.collected_amount = max(0, (project.collected_amount or 0) - amount)
        
        record.status = 0
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/statistics', methods=['GET'])
@token_required
def get_statistics():
    try:
        project_id = request.args.get('projectId')
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        
        sql = """
            SELECT 
                COUNT(*) as total_count,
                COALESCE(SUM(amount), 0) as total_amount,
                COALESCE(SUM(principal_amount), 0) as total_principal,
                COALESCE(SUM(interest_amount), 0) as total_interest,
                COALESCE(SUM(penalty_amount), 0) as total_penalty
            FROM repayment_record
            WHERE status = 1
        """
        params = {}
        
        if project_id:
            sql += " AND project_id = :project_id"
            params['project_id'] = int(project_id)
        
        if start_date:
            sql += " AND repayment_date >= :start_date"
            params['start_date'] = start_date
        
        if end_date:
            sql += " AND repayment_date <= :end_date"
            params['end_date'] = end_date
        
        result = db_session.execute(text(sql), params).fetchone()
        
        stats = {
            'totalCount': result[0] or 0,
            'totalAmount': float(result[1]) if result[1] else 0,
            'totalPrincipal': float(result[2]) if result[2] else 0,
            'totalInterest': float(result[3]) if result[3] else 0,
            'totalPenalty': float(result[4]) if result[4] else 0
        }
        
        chart_sql = """
            SELECT 
                DATE_FORMAT(repayment_date, '%Y-%m') as month,
                COUNT(*) as count,
                SUM(amount) as amount
            FROM repayment_record
            WHERE status = 1
        """
        chart_params = {}
        
        if project_id:
            chart_sql += " AND project_id = :project_id"
            chart_params['project_id'] = int(project_id)
        
        if start_date:
            chart_sql += " AND repayment_date >= :start_date"
            chart_params['start_date'] = start_date
        
        if end_date:
            chart_sql += " AND repayment_date <= :end_date"
            chart_params['end_date'] = end_date
        
        chart_sql += " GROUP BY DATE_FORMAT(repayment_date, '%Y-%m') ORDER BY month DESC LIMIT 12"
        
        chart_result = db_session.execute(text(chart_sql), chart_params).fetchall()
        
        stats['chartData'] = [{
            'month': row[0],
            'count': row[1],
            'amount': float(row[2]) if row[2] else 0
        } for row in chart_result]
        
        return {'code': 0, 'data': stats}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/project/<int:project_id>', methods=['GET'])
@token_required
def get_by_project(project_id):
    try:
        records = db_session.query(RepaymentRecord).filter(
            RepaymentRecord.project_id == project_id,
            RepaymentRecord.status == 1
        ).order_by(RepaymentRecord.repayment_date.desc()).all()
        
        list_data = []
        for r in records:
            item = r.to_dict()
            case = db_session.query(CasePool).get(r.case_id)
            if case:
                item['caseNo'] = case.case_no
                item['debtorName'] = case.debtor_name
            list_data.append(item)
        
        return {'code': 0, 'data': list_data}
    except Exception as e:
        return {'code': 400, 'message': str(e)}
