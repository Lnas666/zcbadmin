from flask import Blueprint, request, g
from app import db_session
from app.models.case import LawsuitCase, LawsuitProgress, LawsuitFeeDetail, CasePool
from app.models.system import SysUser
from app.utils.auth import token_required
from datetime import datetime, date
from sqlalchemy import or_

bp = Blueprint('lawsyer', __name__)


@bp.route('/case/list', methods=['GET'])
@token_required
def get_lawsuit_list():
    """获取诉讼案件列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        lawsuit_status = request.args.get('lawsuitStatus', '')
        lawsuit_stage = request.args.get('lawsuitStage', '')
        lawsuit_no = request.args.get('lawsuitNo', '')
        case_no = request.args.get('caseNo', '')
        debtor_name = request.args.get('debtorName', '')
        lawyer_id = request.args.get('lawyerId', '')
        
        query = db_session.query(LawsuitCase).filter(LawsuitCase.del_flag == 0)
        
        if lawsuit_status != '':
            query = query.filter(LawsuitCase.lawsuit_status == int(lawsuit_status))
        
        if lawsuit_stage:
            query = query.filter(LawsuitCase.lawsuit_stage == lawsuit_stage)
        
        if lawsuit_no:
            query = query.filter(LawsuitCase.lawsuit_no.like(f'%{lawsuit_no}%'))
        
        if case_no:
            query = query.filter(LawsuitCase.case_no.like(f'%{case_no}%'))
        
        if lawyer_id:
            query = query.filter(LawsuitCase.lawyer_id == int(lawyer_id))
        
        if debtor_name:
            case_ids = db_session.query(CasePool.id).filter(
                CasePool.debtor_name.like(f'%{debtor_name}%')
            ).all()
            if case_ids:
                query = query.filter(LawsuitCase.case_id.in_([c[0] for c in case_ids]))
            else:
                query = query.filter(LawsuitCase.case_id == -1)
        
        total = query.count()
        items = query.order_by(LawsuitCase.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        result_list = []
        for item in items:
            item_dict = item.to_dict()
            
            case = db_session.query(CasePool).get(item.case_id)
            if case:
                item_dict['debtorName'] = case.debtor_name
                item_dict['debtorPhone'] = case.debtor_phone
                item_dict['debtAmount'] = float(case.debt_amount) if case.debt_amount else 0
            
            result_list.append(item_dict)
        
        return {
            'code': 0,
            'data': {
                'list': result_list,
                'total': total,
                'page': page,
                'perPage': per_page
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/case/<int:lawsuit_id>', methods=['GET'])
@token_required
def get_lawsuit_detail(lawsuit_id):
    """获取诉讼案件详情"""
    try:
        lawsuit = db_session.query(LawsuitCase).get(lawsuit_id)
        
        if not lawsuit:
            return {'code': 404, 'message': '诉讼案件不存在'}
        
        result = lawsuit.to_dict()
        
        case = db_session.query(CasePool).get(lawsuit.case_id)
        if case:
            result['debtorName'] = case.debtor_name
            result['debtorPhone'] = case.debtor_phone
            result['debtorIdCard'] = case.debtor_id_card
            result['debtorAddress'] = case.debtor_address
            result['debtAmount'] = float(case.debt_amount) if case.debt_amount else 0
            result['debtPrincipal'] = float(case.debt_principal) if case.debt_principal else 0
            result['debtInterest'] = float(case.debt_interest) if case.debt_interest else 0
        
        progresses = db_session.query(LawsuitProgress).filter(
            LawsuitProgress.lawsuit_id == lawsuit_id
        ).order_by(LawsuitProgress.progress_time.desc()).all()
        result['progressList'] = [p.to_dict() for p in progresses]
        
        fees = db_session.query(LawsuitFeeDetail).filter(
            LawsuitFeeDetail.lawsuit_id == lawsuit_id
        ).order_by(LawsuitFeeDetail.created_at.desc()).all()
        result['feeList'] = [f.to_dict() for f in fees]
        
        total_fee = sum(float(f.fee_amount or 0) for f in fees)
        paid_fee = sum(float(f.fee_amount or 0) for f in fees if f.pay_status == 1)
        result['totalFee'] = total_fee
        result['paidFee'] = paid_fee
        result['unpaidFee'] = total_fee - paid_fee
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/case/create', methods=['POST'])
@token_required
def create_lawsuit():
    """创建诉讼案件"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        case_id = data.get('caseId')
        if not case_id:
            return {'code': 400, 'message': '请选择关联案件'}
        
        case = db_session.query(CasePool).get(case_id)
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        today = date.today()
        count = db_session.query(LawsuitCase).filter(
            LawsuitCase.lawsuit_no.like(f'LS{today.strftime("%Y%m%d")}%')
        ).count()
        lawsuit_no = f'LS{today.strftime("%Y%m%d")}{str(count + 1).zfill(4)}'
        
        lawsuit = LawsuitCase()
        lawsuit.lawsuit_no = lawsuit_no
        lawsuit.case_id = case_id
        lawsuit.case_no = case.case_no
        lawsuit.court_name = data.get('courtName', '')
        lawsuit.case_type = data.get('caseType', '')
        lawsuit.lawsuit_amount = data.get('lawsuitAmount', 0)
        lawsuit.lawsuit_status = 0
        lawsuit.lawsuit_stage = data.get('lawsuitStage', '立案申请')
        lawsuit.filing_date = data.get('filingDate')
        lawsuit.hearing_date = data.get('hearingDate')
        lawsuit.lawyer_id = data.get('lawyerId')
        lawsuit.lawyer_name = data.get('lawyerName', '')
        lawsuit.assistant_id = data.get('assistantId')
        lawsuit.assistant_name = data.get('assistantName', '')
        lawsuit.court_fee = data.get('courtFee', 0)
        lawsuit.lawyer_fee = data.get('lawyerFee', 0)
        lawsuit.other_fee = data.get('otherFee', 0)
        lawsuit.remark = data.get('remark', '')
        lawsuit.created_by = user_id
        
        db_session.add(lawsuit)
        
        case.lawsuit_id = lawsuit.id
        case.lawsuit_status = 1
        case.case_stage = '法务催收'
        
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功', 'data': lawsuit.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/case/<int:lawsuit_id>', methods=['PUT'])
@token_required
def update_lawsuit(lawsuit_id):
    """更新诉讼案件"""
    try:
        lawsuit = db_session.query(LawsuitCase).get(lawsuit_id)
        
        if not lawsuit:
            return {'code': 404, 'message': '诉讼案件不存在'}
        
        data = request.get_json()
        
        old_status = lawsuit.lawsuit_status
        new_status = data.get('lawsuitStatus', lawsuit.lawsuit_status)
        
        lawsuit.court_name = data.get('courtName', lawsuit.court_name)
        lawsuit.case_type = data.get('caseType', lawsuit.case_type)
        lawsuit.lawsuit_amount = data.get('lawsuitAmount', lawsuit.lawsuit_amount)
        lawsuit.lawsuit_status = new_status
        lawsuit.lawsuit_stage = data.get('lawsuitStage', lawsuit.lawsuit_stage)
        lawsuit.filing_date = data.get('filingDate', lawsuit.filing_date)
        lawsuit.hearing_date = data.get('hearingDate', lawsuit.hearing_date)
        lawsuit.judgment_date = data.get('judgmentDate', lawsuit.judgment_date)
        lawsuit.judgment_result = data.get('judgmentResult', lawsuit.judgment_result)
        lawsuit.execution_status = data.get('executionStatus', lawsuit.execution_status)
        lawsuit.lawyer_id = data.get('lawyerId', lawsuit.lawyer_id)
        lawsuit.lawyer_name = data.get('lawyerName', lawsuit.lawyer_name)
        lawsuit.assistant_id = data.get('assistantId', lawsuit.assistant_id)
        lawsuit.assistant_name = data.get('assistantName', lawsuit.assistant_name)
        lawsuit.court_fee = data.get('courtFee', lawsuit.court_fee)
        lawsuit.lawyer_fee = data.get('lawyerFee', lawsuit.lawyer_fee)
        lawsuit.other_fee = data.get('otherFee', lawsuit.other_fee)
        lawsuit.remark = data.get('remark', lawsuit.remark)
        
        if old_status != new_status and lawsuit.case_id:
            case = db_session.query(CasePool).get(lawsuit.case_id)
            if case:
                case.lawsuit_status = new_status + 1
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功', 'data': lawsuit.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/case/<int:lawsuit_id>', methods=['DELETE'])
@token_required
def delete_lawsuit(lawsuit_id):
    """删除诉讼案件"""
    try:
        lawsuit = db_session.query(LawsuitCase).get(lawsuit_id)
        
        if not lawsuit:
            return {'code': 404, 'message': '诉讼案件不存在'}
        
        lawsuit.del_flag = 1
        
        case = db_session.query(CasePool).get(lawsuit.case_id)
        if case:
            case.lawsuit_id = None
            case.lawsuit_status = 0
        
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/case/<int:lawsuit_id>/assign', methods=['POST'])
@token_required
def assign_lawyer(lawsuit_id):
    """分配律师"""
    try:
        lawsuit = db_session.query(LawsuitCase).get(lawsuit_id)
        
        if not lawsuit:
            return {'code': 404, 'message': '诉讼案件不存在'}
        
        data = request.get_json()
        
        lawyer_id = data.get('lawyerId')
        if not lawyer_id:
            return {'code': 400, 'message': '请选择律师'}
        
        lawyer = db_session.query(SysUser).get(lawyer_id)
        if not lawyer:
            return {'code': 404, 'message': '律师不存在'}
        
        lawsuit.lawyer_id = lawyer_id
        lawsuit.lawyer_name = lawyer.real_name
        lawsuit.assistant_id = data.get('assistantId')
        
        if data.get('assistantId'):
            assistant = db_session.query(SysUser).get(data.get('assistantId'))
            if assistant:
                lawsuit.assistant_name = assistant.real_name
        
        db_session.commit()
        
        return {'code': 0, 'message': '分配成功', 'data': lawsuit.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/progress/list', methods=['GET'])
@token_required
def get_progress_list():
    """获取诉讼进展列表"""
    try:
        lawsuit_id = request.args.get('lawsuitId')
        if not lawsuit_id:
            return {'code': 400, 'message': '缺少诉讼案件ID'}
        
        progresses = db_session.query(LawsuitProgress).filter(
            LawsuitProgress.lawsuit_id == int(lawsuit_id)
        ).order_by(LawsuitProgress.progress_time.desc()).all()
        
        return {'code': 0, 'data': [p.to_dict() for p in progresses]}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/progress/create', methods=['POST'])
@token_required
def create_progress():
    """添加诉讼进展"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        lawsuit_id = data.get('lawsuitId')
        if not lawsuit_id:
            return {'code': 400, 'message': '缺少诉讼案件ID'}
        
        lawsuit = db_session.query(LawsuitCase).get(lawsuit_id)
        if not lawsuit:
            return {'code': 404, 'message': '诉讼案件不存在'}
        
        user = db_session.query(SysUser).get(user_id)
        
        progress = LawsuitProgress()
        progress.lawsuit_id = lawsuit_id
        progress.lawsuit_no = lawsuit.lawsuit_no
        progress.progress_type = data.get('progressType', '')
        progress.progress_content = data.get('progressContent', '')
        progress.progress_time = data.get('progressTime', datetime.now())
        progress.attachments = data.get('attachments')
        progress.handler_id = user_id
        progress.handler_name = user.real_name if user else ''
        
        db_session.add(progress)
        
        if data.get('progressType'):
            lawsuit.lawsuit_stage = data.get('progressType')
        
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': progress.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/progress/<int:progress_id>', methods=['DELETE'])
@token_required
def delete_progress(progress_id):
    """删除诉讼进展"""
    try:
        progress = db_session.query(LawsuitProgress).get(progress_id)
        
        if not progress:
            return {'code': 404, 'message': '进展记录不存在'}
        
        db_session.delete(progress)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/fee/list', methods=['GET'])
@token_required
def get_fee_list():
    """获取诉讼费用列表"""
    try:
        lawsuit_id = request.args.get('lawsuitId')
        if not lawsuit_id:
            return {'code': 400, 'message': '缺少诉讼案件ID'}
        
        fees = db_session.query(LawsuitFeeDetail).filter(
            LawsuitFeeDetail.lawsuit_id == int(lawsuit_id)
        ).order_by(LawsuitFeeDetail.created_at.desc()).all()
        
        return {'code': 0, 'data': [f.to_dict() for f in fees]}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/fee/create', methods=['POST'])
@token_required
def create_fee():
    """添加诉讼费用"""
    try:
        data = request.get_json()
        
        lawsuit_id = data.get('lawsuitId')
        if not lawsuit_id:
            return {'code': 400, 'message': '缺少诉讼案件ID'}
        
        lawsuit = db_session.query(LawsuitCase).get(lawsuit_id)
        if not lawsuit:
            return {'code': 404, 'message': '诉讼案件不存在'}
        
        fee = LawsuitFeeDetail()
        fee.lawsuit_id = lawsuit_id
        fee.lawsuit_no = lawsuit.lawsuit_no
        fee.fee_type = data.get('feeType')
        fee.fee_amount = data.get('feeAmount')
        fee.fee_date = data.get('feeDate')
        fee.pay_status = data.get('payStatus', 0)
        fee.pay_time = data.get('payTime')
        fee.remark = data.get('remark', '')
        
        db_session.add(fee)
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': fee.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/fee/<int:fee_id>', methods=['PUT'])
@token_required
def update_fee(fee_id):
    """更新诉讼费用"""
    try:
        fee = db_session.query(LawsuitFeeDetail).get(fee_id)
        
        if not fee:
            return {'code': 404, 'message': '费用记录不存在'}
        
        data = request.get_json()
        
        fee.fee_type = data.get('feeType', fee.fee_type)
        fee.fee_amount = data.get('feeAmount', fee.fee_amount)
        fee.fee_date = data.get('feeDate', fee.fee_date)
        fee.pay_status = data.get('payStatus', fee.pay_status)
        fee.pay_time = data.get('payTime', fee.pay_time)
        fee.remark = data.get('remark', fee.remark)
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功', 'data': fee.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/fee/<int:fee_id>', methods=['DELETE'])
@token_required
def delete_fee(fee_id):
    """删除诉讼费用"""
    try:
        fee = db_session.query(LawsuitFeeDetail).get(fee_id)
        
        if not fee:
            return {'code': 404, 'message': '费用记录不存在'}
        
        db_session.delete(fee)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/fee/<int:fee_id>/pay', methods=['POST'])
@token_required
def pay_fee(fee_id):
    """缴费"""
    try:
        fee = db_session.query(LawsuitFeeDetail).get(fee_id)
        
        if not fee:
            return {'code': 404, 'message': '费用记录不存在'}
        
        fee.pay_status = 1
        fee.pay_time = datetime.now()
        
        db_session.commit()
        
        return {'code': 0, 'message': '缴费成功', 'data': fee.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/fee/<int:fee_id>/sync', methods=['POST'])
@token_required
def sync_fee_to_debt(fee_id):
    """同步费用到欠款"""
    try:
        fee = db_session.query(LawsuitFeeDetail).get(fee_id)
        
        if not fee:
            return {'code': 404, 'message': '费用记录不存在'}
        
        lawsuit = db_session.query(LawsuitCase).get(fee.lawsuit_id)
        if not lawsuit:
            return {'code': 404, 'message': '诉讼案件不存在'}
        
        case = db_session.query(CasePool).get(lawsuit.case_id)
        if case:
            case.debt_other = (case.debt_other or 0) + fee.fee_amount
        
        fee.sync_to_debt = 1
        fee.sync_time = datetime.now()
        
        db_session.commit()
        
        return {'code': 0, 'message': '同步成功', 'data': fee.to_dict()}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/lawyers', methods=['GET'])
@token_required
def get_lawyers():
    """获取律师列表"""
    try:
        from app.models.system import SysUser, SysUserRole, SysRole
        
        lawyer_role = db_session.query(SysRole).filter(
            or_(SysRole.role_code == 'lawyer', SysRole.role_code == 'lawyer_manager')
        ).all()
        
        if not lawyer_role:
            return {'code': 0, 'data': []}
        
        role_ids = [r.id for r in lawyer_role]
        
        user_ids = db_session.query(SysUserRole.user_id).filter(
            SysUserRole.role_id.in_(role_ids)
        ).distinct().all()
        
        if not user_ids:
            return {'code': 0, 'data': []}
        
        lawyers = db_session.query(SysUser).filter(
            SysUser.id.in_([u[0] for u in user_ids]),
            SysUser.status == 1
        ).all()
        
        return {'code': 0, 'data': [{'id': l.id, 'realName': l.real_name} for l in lawyers]}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}
