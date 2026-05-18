from flask import Blueprint, request, g
from app import db_session
from app.models.case import CasePool, Project, DebtorMaster, CollectionRecord, PaymentRecord, CommissionRecord, ImportLog, CaseContact, CaseAddress, CaseLog
from app.utils.auth import token_required, permission_required, paginate_query, generate_case_no
from app.utils.snowflake import generate_distributed_id
from app.utils.logger import log_error
from datetime import datetime
from sqlalchemy import text
import re
import json
import uuid
import threading

bp = Blueprint('case', __name__)

FIELD_NAME_CODE_MAP = {
    '债务人姓名': 'debtor_name', '客户姓名': 'debtor_name', '姓名': 'debtor_name', '债务人': 'debtor_name',
    '身份证号': 'debtor_id_card', '身份证': 'debtor_id_card', '证件号': 'debtor_id_card',
    '联系电话': 'debtor_phone', '手机号': 'debtor_phone', '电话': 'debtor_phone', '手机': 'debtor_phone',
    '地址': 'debtor_address', '家庭地址': 'debtor_address', '居住地址': 'debtor_address',
    '欠款金额': 'debt_amount', '欠款总额': 'debt_amount', '总欠款': 'debt_amount',
    '本金': 'debt_principal', '贷款本金': 'debt_principal',
    '利息': 'debt_interest', '贷款利息': 'debt_interest',
    '违约金': 'debt_penalty', '罚息': 'debt_penalty', '滞纳金': 'debt_penalty',
    '官费': 'debt_other', '其他费用': 'debt_other', '诉讼费': 'debt_other',
    '逾期天数': 'overdue_days', '逾期期数': 'overdue_days',
    '年化利率': 'annual_rate', '年利率': 'annual_rate', '利率': 'annual_rate',
    '逾期利率': 'overdue_rate', '罚息利率': 'overdue_rate',
    '开始逾期日期': 'overdue_start_date', '逾期开始日期': 'overdue_start_date', '逾期起始日': 'overdue_start_date',
    '案件编号': 'case_no', '案号': 'case_no',
    '备注': 'remark', '说明': 'remark', '备注信息': 'remark',
    '催收员': 'handler_name', '催收人员': 'handler_name',
    '催收阶段': 'case_stage', '案件阶段': 'case_stage',
    '案件状态': 'case_status', '状态': 'case_status',
    '委托日期': 'entrust_date', '委托时间': 'entrust_date',
    '到期日期': 'due_date', '到期时间': 'due_date',
    '最后还款日': 'last_pay_date', '最后还款日期': 'last_pay_date',
    '开户行': 'bank_name', '银行': 'bank_name',
    '银行卡号': 'bank_account', '银行账号': 'bank_account',
    '单位名称': 'company_name', '公司名称': 'company_name', '工作单位': 'company_name',
    '单位电话': 'company_phone', '公司电话': 'company_phone', '工作电话': 'company_phone',
    '单位地址': 'company_address', '公司地址': 'company_address', '工作地址': 'company_address',
    '家庭电话': 'home_phone', '住宅电话': 'home_phone',
    '紧急联系人': 'emergency_contact', '紧急联系人姓名': 'emergency_contact',
    '紧急电话': 'emergency_phone', '紧急联系人电话': 'emergency_phone',
    '关系': 'relation', '与紧急联系人关系': 'relation',
    '剩余本金': 'remaining_principal', '未还本金': 'remaining_principal',
    '剩余利息': 'remaining_interest', '未还利息': 'remaining_interest',
    '合同编号': 'contract_no', '合同号': 'contract_no',
    '产品类型': 'product_type', '产品名称': 'product_type',
    '贷款期限': 'loan_term', '借款期限': 'loan_term',
    '放款日期': 'loan_date', '放款时间': 'loan_date',
    '担保人': 'guarantor_name', '担保人姓名': 'guarantor_name',
    '担保人电话': 'guarantor_phone', '担保人联系方式': 'guarantor_phone',
    '代理人': 'agent_name', '代理人姓名': 'agent_name',
    '代理人电话': 'agent_phone', '代理人联系方式': 'agent_phone',
    '法院': 'court_name', '受理法院': 'court_name',
    '案由': 'case_reason', '案件事由': 'case_reason',
    '诉讼状态': 'lawsuit_status', '起诉状态': 'lawsuit_status',
    '执行状态': 'execution_status', '强制执行状态': 'execution_status',
    '联系人1姓名': 'contact_name_1', '联系人一姓名': 'contact_name_1',
    '联系人1关系': 'contact_relation_1', '联系人一关系': 'contact_relation_1',
    '联系人1电话': 'contact_phone_1', '联系人一电话': 'contact_phone_1',
    '联系人1地址': 'contact_address_1', '联系人一地址': 'contact_address_1',
    '联系人2姓名': 'contact_name_2', '联系人二姓名': 'contact_name_2',
    '联系人2关系': 'contact_relation_2', '联系人二关系': 'contact_relation_2',
    '联系人2电话': 'contact_phone_2', '联系人二电话': 'contact_phone_2',
    '联系人2地址': 'contact_address_2', '联系人二地址': 'contact_address_2',
    '联系人3姓名': 'contact_name_3', '联系人三姓名': 'contact_name_3',
    '联系人3关系': 'contact_relation_3', '联系人三关系': 'contact_relation_3',
    '联系人3电话': 'contact_phone_3', '联系人三电话': 'contact_phone_3',
    '联系人3地址': 'contact_address_3', '联系人三地址': 'contact_address_3',
    '联系人4姓名': 'contact_name_4', '联系人四姓名': 'contact_name_4',
    '联系人4关系': 'contact_relation_4', '联系人四关系': 'contact_relation_4',
    '联系人4电话': 'contact_phone_4', '联系人四电话': 'contact_phone_4',
    '联系人4地址': 'contact_address_4', '联系人四地址': 'contact_address_4',
    '联系人5姓名': 'contact_name_5', '联系人五姓名': 'contact_name_5',
    '联系人5关系': 'contact_relation_5', '联系人五关系': 'contact_relation_5',
    '联系人5电话': 'contact_phone_5', '联系人五电话': 'contact_phone_5',
    '联系人5地址': 'contact_address_5', '联系人五地址': 'contact_address_5',
    '地址1类型': 'address_type_1', '地址一类型': 'address_type_1',
    '地址1': 'address_1', '地址一': 'address_1',
    '地址1省份': 'province_1', '地址一省份': 'province_1',
    '地址1城市': 'city_1', '地址一城市': 'city_1',
    '地址1区县': 'district_1', '地址一区县': 'district_1',
    '地址2类型': 'address_type_2', '地址二类型': 'address_type_2',
    '地址2': 'address_2', '地址二': 'address_2',
    '地址2省份': 'province_2', '地址二省份': 'province_2',
    '地址2城市': 'city_2', '地址二城市': 'city_2',
    '地址2区县': 'district_2', '地址二区县': 'district_2',
    '地址3类型': 'address_type_3', '地址三类型': 'address_type_3',
    '地址3': 'address_3', '地址三': 'address_3',
    '地址3省份': 'province_3', '地址三省份': 'province_3',
    '地址3城市': 'city_3', '地址三城市': 'city_3',
    '地址3区县': 'district_3', '地址三区县': 'district_3'
}

def generate_field_code(field_name, existing_codes=None):
    """
    根据字段名称自动生成字段编码
    规则：
    1. 优先使用预定义映射表
    2. 移除特殊字符，转小写，用下划线连接
    3. 如果重复，添加数字后缀
    """
    if not field_name:
        return None
    
    if field_name in FIELD_NAME_CODE_MAP:
        base_code = FIELD_NAME_CODE_MAP[field_name]
    else:
        clean_name = re.sub(r'[^\w\u4e00-\u9fff]', '', field_name)
        base_code = clean_name.lower()
        base_code = re.sub(r'\s+', '_', base_code)
        base_code = re.sub(r'_+', '_', base_code).strip('_')
        
        if not base_code:
            base_code = 'field'
    
    if existing_codes is None:
        result = db_session.execute(
            text("SELECT field_code FROM import_field_config WHERE field_code LIKE :prefix"),
            {'prefix': base_code + '%'}
        )
        existing_codes = [row[0] for row in result.fetchall()]
    
    if base_code not in existing_codes:
        return base_code
    
    max_num = 0
    for code in existing_codes:
        if code == base_code:
            max_num = max(max_num, 1)
        elif code.startswith(base_code + '_'):
            try:
                num = int(code.split('_')[-1])
                max_num = max(max_num, num)
            except ValueError:
                pass
    
    if max_num == 0:
        return base_code + '_1'
    return f"{base_code}_{max_num + 1}"


def validate_phone(phone):
    """验证手机号格式"""
    if not phone:
        return True
    phones = str(phone).replace('；', ';').replace(',', ';').split(';')
    pattern = re.compile(r'^1[3-9]\d{9}$')
    for p in phones:
        p = p.strip()
        if p and not pattern.match(p):
            return False
    return True


def validate_id_card(id_card):
    """验证身份证号格式"""
    if not id_card:
        return True
    pattern = re.compile(r'^[1-9]\d{5}(19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$')
    return bool(pattern.match(str(id_card)))


def get_or_create_debtor(name, id_card, phone, address):
    """获取或创建债务人主记录"""
    debtor = None
    if id_card:
        debtor = db_session.query(DebtorMaster).filter(
            DebtorMaster.debtor_id_card == str(id_card)
        ).first()
    
    if not debtor:
        debtor_no = f"DB{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:4]}"
        debtor = DebtorMaster(
            id=generate_distributed_id(),
            debtor_no=debtor_no,
            debtor_name=str(name),
            debtor_id_card=str(id_card) if id_card else '',
            phones=[str(phone)] if phone else [],
            addresses=[{'address': str(address), 'type': 'home'}] if address else [],
            total_cases=0,
            total_debt=0
        )
        db_session.add(debtor)
        db_session.flush()
    else:
        phones = debtor.phones or []
        if phone and str(phone) not in phones:
            phones.append(str(phone))
            debtor.phones = phones
        
        addresses = debtor.addresses or []
        if address:
            exists = any(a.get('address') == str(address) for a in addresses)
            if not exists:
                addresses.append({'address': str(address), 'type': 'home'})
                debtor.addresses = addresses
    
    return debtor


def generate_unique_case_no(project_code, project_id):
    """生成唯一案件编号"""
    today = datetime.now().strftime('%Y%m%d')
    prefix = f"{project_code or 'CASE'}{today}"
    
    from sqlalchemy import func
    max_result = db_session.query(func.max(CasePool.case_no)).filter(
        CasePool.case_no.like(f"{prefix}%")
    ).scalar()
    
    if max_result:
        try:
            last_seq = int(max_result[len(prefix):])
            next_seq = last_seq + 1
        except:
            next_seq = 1
    else:
        next_seq = 1
    
    for attempt in range(100):
        case_no = f"{prefix}{str(next_seq + attempt).zfill(4)}"
        existing = db_session.query(CasePool).filter(CasePool.case_no == case_no).first()
        if not existing:
            return case_no
    
    import time
    return f"{prefix}{str(int(time.time() * 1000) % 10000).zfill(4)}"


@bp.route('/category-area-list', methods=['GET'])
@token_required
def get_category_area_list():
    """获取案件分类和区域列表（用于筛选）"""
    try:
        from sqlalchemy import distinct
        
        categories = db_session.query(distinct(CasePool.case_category)).filter(
            CasePool.del_flag == 0,
            CasePool.case_category != None,
            CasePool.case_category != ''
        ).all()
        category_list = sorted([c[0] for c in categories if c[0]])
        
        areas = db_session.query(distinct(CasePool.case_area)).filter(
            CasePool.del_flag == 0,
            CasePool.case_area != None,
            CasePool.case_area != ''
        ).all()
        area_list = sorted([a[0] for a in areas if a[0]])
        
        if not area_list:
            cases = db_session.query(CasePool.ext_fields).filter(
                CasePool.del_flag == 0,
                CasePool.ext_fields != None
            ).limit(1000).all()
            area_set = set()
            for case in cases:
                ext_fields = case[0] or {}
                if isinstance(ext_fields, str):
                    try:
                        import json
                        ext_fields = json.loads(ext_fields)
                    except:
                        ext_fields = {}
                for ext_key, ext_val in ext_fields.items():
                    if ('地区' in ext_key or '区域' in ext_key or '贷款发放机构地区' in ext_key):
                        if ext_val and isinstance(ext_val, str):
                            area_set.add(ext_val)
            area_list = sorted(list(area_set))
        
        return {
            'code': 0,
            'data': {
                'categories': category_list,
                'areas': area_list
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    """获取案件列表"""
    try:
        from app.utils.permission import get_data_scope_user_ids
        from sqlalchemy import func, and_
        
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        base_filter = [CasePool.del_flag == 0]
        
        user_ids = get_data_scope_user_ids(g.current_user_id)
        if user_ids is not None:
            from sqlalchemy import or_
            base_filter.append(
                or_(
                    CasePool.current_handler_id.in_(user_ids),
                    CasePool.visit_handler_id.in_(user_ids),
                    CasePool.created_by.in_(user_ids)
                )
            )
        
        case_nos = request.args.get('caseNos')
        if case_nos:
            case_no_list = [no.strip() for no in case_nos.split(',') if no.strip()]
            if case_no_list:
                if len(case_no_list) == 1:
                    base_filter.append(CasePool.case_no.like(f'%{case_no_list[0]}%'))
                else:
                    from sqlalchemy import or_
                    base_filter.append(or_(*[CasePool.case_no.like(f'%{no}%') for no in case_no_list]))
        
        case_no = request.args.get('caseNo')
        if case_no:
            base_filter.append(CasePool.case_no.like(f'%{case_no}%'))
        
        debtor_name = request.args.get('debtorName')
        if debtor_name:
            base_filter.append(CasePool.debtor_name.like(f'%{debtor_name}%'))
        
        debtor_phone = request.args.get('debtorPhone')
        if debtor_phone:
            base_filter.append(CasePool.debtor_phone.like(f'%{debtor_phone}%'))
        
        id_card = request.args.get('idCard')
        if id_card:
            base_filter.append(CasePool.debtor_id_card.like(f'%{id_card}%'))
        
        project_id = request.args.get('projectId')
        if project_id:
            base_filter.append(CasePool.project_id == project_id)
        
        case_status = request.args.get('caseStatus')
        if case_status is not None and case_status != '':
            base_filter.append(CasePool.case_status == int(case_status))
        
        case_stage = request.args.get('caseStage')
        if case_stage:
            base_filter.append(CasePool.case_stage == case_stage)
        
        handler_id = request.args.get('handlerId')
        if handler_id:
            base_filter.append(CasePool.current_handler_id == handler_id)
        
        case_category = request.args.get('caseCategory')
        if case_category:
            base_filter.append(CasePool.case_category == case_category)
        
        case_area = request.args.get('caseArea')
        if case_area:
            base_filter.append(CasePool.case_area == case_area)
        
        batch_no = request.args.get('batchNo')
        if batch_no:
            base_filter.append(CasePool.batch_no.like(f'%{batch_no}%'))
        
        lawsuit_status = request.args.get('lawsuitStatus')
        if lawsuit_status is not None and lawsuit_status != '':
            base_filter.append(CasePool.lawsuit_status == int(lawsuit_status))
        
        current_handler_id = request.args.get('currentHandlerId')
        if current_handler_id:
            base_filter.append(CasePool.current_handler_id == current_handler_id)
        
        visit_handler_id = request.args.get('visitHandlerId')
        if visit_handler_id:
            base_filter.append(CasePool.visit_handler_id == visit_handler_id)
        
        overdue_days_min = request.args.get('overdueDaysMin')
        if overdue_days_min:
            base_filter.append(CasePool.overdue_days >= int(overdue_days_min))
        
        overdue_days_max = request.args.get('overdueDaysMax')
        if overdue_days_max:
            base_filter.append(CasePool.overdue_days <= int(overdue_days_max))
        
        debt_amount_min = request.args.get('debtAmountMin')
        if debt_amount_min:
            base_filter.append(CasePool.debt_amount >= float(debt_amount_min))
        
        debt_amount_max = request.args.get('debtAmountMax')
        if debt_amount_max:
            base_filter.append(CasePool.debt_amount <= float(debt_amount_max))
        
        assign_time_start = request.args.get('assignTimeStart')
        if assign_time_start:
            base_filter.append(CasePool.assign_time >= assign_time_start)
        
        assign_time_end = request.args.get('assignTimeEnd')
        if assign_time_end:
            from datetime import timedelta
            end_date = datetime.strptime(assign_time_end, '%Y-%m-%d') + timedelta(days=1)
            base_filter.append(CasePool.assign_time < end_date)
        
        created_at_start = request.args.get('createdAtStart')
        if created_at_start:
            base_filter.append(CasePool.created_at >= created_at_start)
        
        created_at_end = request.args.get('createdAtEnd')
        if created_at_end:
            from datetime import timedelta
            end_date = datetime.strptime(created_at_end, '%Y-%m-%d') + timedelta(days=1)
            base_filter.append(CasePool.created_at < end_date)
        
        subquery = db_session.query(
            func.max(CasePool.id).label('max_id')
        ).filter(and_(*base_filter)).group_by(
            CasePool.project_id, 
            CasePool.debtor_id_card
        ).subquery()
        
        query = db_session.query(CasePool).filter(
            CasePool.id.in_(db_session.query(subquery.c.max_id))
        )
        
        sort_field = request.args.get('sortField', 'created_at')
        sort_order = request.args.get('sortOrder', 'desc')
        
        field_mapping = {
            'case_no': CasePool.case_no,
            'project_name': CasePool.project_name,
            'debtor_name': CasePool.debtor_name,
            'debtor_phone': CasePool.debtor_phone,
            'debt_amount': CasePool.debt_amount,
            'case_status': CasePool.case_status,
            'case_category': CasePool.case_category,
            'case_area': CasePool.case_area,
            'batch_no': CasePool.batch_no,
            'lawsuit_status': CasePool.lawsuit_status,
            'last_follow_time': CasePool.last_follow_time,
            'current_handler_name': CasePool.current_handler_name,
            'visit_handler_name': CasePool.visit_handler_name,
            'overdue_days': CasePool.overdue_days,
            'created_at': CasePool.created_at,
            'updated_at': CasePool.updated_at
        }
        
        order_column = field_mapping.get(sort_field, CasePool.created_at)
        if sort_order == 'asc':
            query = query.order_by(order_column.asc())
        else:
            query = query.order_by(order_column.desc())
        
        result = paginate_query(query, page, per_page)
        
        for item in result.get('list', []):
            if not item.get('caseArea'):
                ext_fields = item.get('extFields') or {}
                if isinstance(ext_fields, str):
                    try:
                        import json
                        ext_fields = json.loads(ext_fields)
                    except:
                        ext_fields = {}
                for ext_key, ext_val in ext_fields.items():
                    if '地区' in ext_key or '区域' in ext_key:
                        if ext_val and isinstance(ext_val, str):
                            item['caseArea'] = ext_val
                            break
                    if '贷款发放机构地区' in ext_key:
                        if ext_val and isinstance(ext_val, str):
                            item['caseArea'] = ext_val
                            break
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/related-cases', methods=['GET'])
@token_required
def get_related_cases():
    """获取关联案件（同一身份证的所有案件，不去重）"""
    try:
        id_card = request.args.get('idCard')
        if not id_card:
            return {'code': 400, 'message': '请提供身份证号'}
        
        cases = db_session.query(CasePool).filter(
            CasePool.debtor_id_card == id_card,
            CasePool.del_flag == 0
        ).order_by(CasePool.created_at.desc()).all()
        
        case_list = [case.to_dict() for case in cases]
        
        return {'code': 0, 'data': {'list': case_list, 'total': len(case_list)}}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-status', methods=['POST'])
@token_required
def batch_update_status():
    """批量修改案件状态"""
    try:
        data = request.get_json()
        case_ids = data.get('case_ids', [])
        case_status = data.get('case_status')
        
        if not case_ids:
            return {'code': 400, 'message': '请选择案件'}
        
        if case_status is None:
            return {'code': 400, 'message': '请选择状态'}
        
        db_session.query(CasePool).filter(
            CasePool.id.in_(case_ids),
            CasePool.del_flag == 0
        ).update({
            'case_status': case_status,
            'updated_at': datetime.now()
        }, synchronize_session=False)
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功修改 {len(case_ids)} 个案件状态'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-stage', methods=['POST'])
@token_required
def batch_update_stage():
    """批量修改案件阶段"""
    try:
        data = request.get_json()
        case_ids = data.get('case_ids', [])
        case_stage = data.get('case_stage', '')
        
        if not case_ids:
            return {'code': 400, 'message': '请选择案件'}
        
        if not case_stage:
            return {'code': 400, 'message': '请选择阶段'}
        
        db_session.query(CasePool).filter(
            CasePool.id.in_(case_ids),
            CasePool.del_flag == 0
        ).update({
            'case_stage': case_stage,
            'updated_at': datetime.now()
        }, synchronize_session=False)
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功修改 {len(case_ids)} 个案件阶段'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-transfer', methods=['POST'])
@token_required
def batch_transfer_cases():
    """批量转派案件"""
    try:
        data = request.get_json()
        from_handler_id = data.get('from_handler_id')
        to_handler_id = data.get('to_handler_id')
        
        if not from_handler_id or not to_handler_id:
            return {'code': 400, 'message': '请选择原处理人和新处理人'}
        
        if from_handler_id == to_handler_id:
            return {'code': 400, 'message': '原处理人和新处理人不能相同'}
        
        handler = db_session.query(SysUser).get(to_handler_id)
        if not handler or handler.del_flag == 1:
            return {'code': 400, 'message': '目标处理人不存在'}
        
        count = db_session.query(CasePool).filter(
            CasePool.current_handler_id == from_handler_id,
            CasePool.del_flag == 0
        ).update({
            'current_handler_id': to_handler_id,
            'current_handler_name': handler.real_name,
            'updated_at': datetime.now()
        }, synchronize_session=False)
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功转派 {count} 个案件'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-lawsuit', methods=['POST'])
@token_required
def batch_update_lawsuit():
    """批量更新起诉状态"""
    try:
        data = request.get_json()
        case_ids = data.get('case_ids', [])
        lawsuit_status = data.get('lawsuit_status')
        remark = data.get('remark', '')
        
        if not case_ids:
            return {'code': 400, 'message': '请选择案件'}
        
        if lawsuit_status is None:
            return {'code': 400, 'message': '请选择起诉状态'}
        
        db_session.query(CasePool).filter(
            CasePool.id.in_(case_ids),
            CasePool.del_flag == 0
        ).update({
            'lawsuit_status': lawsuit_status,
            'updated_at': datetime.now()
        }, synchronize_session=False)
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功更新 {len(case_ids)} 个案件起诉状态'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/lawsuit', methods=['GET'])
@token_required
def get_lawsuit_status(case_id):
    """获取案件起诉状态"""
    try:
        case = db_session.query(CasePool).get(case_id)
        if not case or case.del_flag == 1:
            return {'code': 404, 'message': '案件不存在'}
        
        return {
            'code': 0,
            'data': {
                'lawsuitId': case.lawsuit_id,
                'lawsuitStatus': case.lawsuit_status
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-visit', methods=['POST'])
@token_required
def batch_create_visit():
    """批量创建外访任务"""
    try:
        data = request.get_json()
        case_ids = data.get('case_ids', [])
        visit_type = data.get('visit_type', '')
        visit_address = data.get('visit_address', '')
        visit_date = data.get('visit_date', '')
        
        if not case_ids:
            return {'code': 400, 'message': '请选择案件'}
        
        if not visit_type:
            return {'code': 400, 'message': '请选择外访类型'}
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        for case_id in case_ids:
            case = db_session.query(CasePool).get(case_id)
            if case:
                record = CollectionRecord(
                    id=generate_distributed_id(),
                    case_id=case_id,
                    case_no=case.case_no,
                    debtor_name=case.debtor_name,
                    debtor_phone=case.debtor_phone,
                    follow_type='外访',
                    follow_result=f'外访任务-{visit_type}',
                    follow_content=f'外访类型: {visit_type}\n外访地址: {visit_address or case.debtor_address or "待确认"}\n计划日期: {visit_date or "待定"}',
                    handler_id=g.current_user_id,
                    handler_name=user.real_name if user else '',
                    created_at=datetime.now()
                )
                db_session.add(record)
                case.last_follow_time = datetime.now()
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功创建 {len(case_ids)} 个外访任务'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-stop', methods=['POST'])
@token_required
def batch_stop_collection():
    """批量停催"""
    try:
        data = request.get_json()
        case_ids = data.get('case_ids', [])
        
        if not case_ids:
            return {'code': 400, 'message': '请选择要停催的案件'}
        
        cases = db_session.query(CasePool).filter(
            CasePool.id.in_(case_ids),
            CasePool.del_flag == 0
        ).all()
        
        can_stop = [c for c in cases if c.case_status == 1]
        if not can_stop:
            return {'code': 400, 'message': '所选案件不在催收中，无法停催'}
        
        for case in can_stop:
            case.case_status = 4
            case.case_stage = '停催'
            case.updated_at = datetime.now()
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功停催 {len(can_stop)} 个案件'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-delete', methods=['POST'])
@token_required
def batch_delete_cases():
    """批量删除案件（真删除）"""
    try:
        data = request.get_json()
        case_ids = data.get('case_ids', [])
        
        if not case_ids:
            return {'code': 400, 'message': '请选择要删除的案件'}
        
        cases = db_session.query(CasePool).filter(
            CasePool.id.in_(case_ids)
        ).all()
        
        if not cases:
            return {'code': 400, 'message': '未找到要删除的案件'}
        
        deleted_count = len(cases)
        
        for case in cases:
            db_session.delete(case)
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功删除 {deleted_count} 个案件'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/my-list', methods=['GET'])
@token_required
def get_my_list():
    """获取我的案件列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        from app.models.system import SysUser, SysUserRole, SysRole
        user = db_session.query(SysUser).get(g.current_user_id)
        user_roles = db_session.query(SysRole).join(
            SysUserRole, SysUserRole.role_id == SysRole.id
        ).filter(SysUserRole.user_id == g.current_user_id).all()
        role_codes = [r.role_code for r in user_roles]
        
        query = db_session.query(CasePool).filter(CasePool.del_flag == 0)
        
        if 'phone_collector' in role_codes and 'visit_collector' not in role_codes:
            query = query.filter(CasePool.current_handler_id == g.current_user_id)
        elif 'visit_collector' in role_codes and 'phone_collector' not in role_codes:
            query = query.filter(CasePool.visit_handler_id == g.current_user_id)
        elif 'phone_collector' in role_codes and 'visit_collector' in role_codes:
            query = query.filter(
                (CasePool.current_handler_id == g.current_user_id) |
                (CasePool.visit_handler_id == g.current_user_id)
            )
        else:
            query = query.filter(CasePool.current_handler_id == g.current_user_id)
        
        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(
                (CasePool.case_no.like(f'%{keyword}%')) |
                (CasePool.debtor_name.like(f'%{keyword}%')) |
                (CasePool.debtor_phone.like(f'%{keyword}%'))
            )
        
        case_status = request.args.get('caseStatus')
        if case_status:
            query = query.filter(CasePool.case_status == case_status)
        
        query = query.order_by(CasePool.created_at.desc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/stats', methods=['GET'])
@token_required
def get_stats():
    """获取案件统计"""
    try:
        from sqlalchemy import func
        
        project_id = request.args.get('projectId')
        handler_id = request.args.get('handlerId')
        
        base_query = db_session.query(CasePool).filter(CasePool.del_flag == 0)
        
        if project_id:
            base_query = base_query.filter(CasePool.project_id == int(project_id))
        if handler_id:
            base_query = base_query.filter(CasePool.current_handler_id == int(handler_id))
        
        total_count = base_query.count()
        
        status_stats = base_query.with_entities(
            CasePool.case_status,
            func.count(CasePool.id).label('count')
        ).group_by(CasePool.case_status).all()
        
        stage_stats = base_query.with_entities(
            CasePool.case_stage,
            func.count(CasePool.id).label('count')
        ).group_by(CasePool.case_stage).all()
        
        category_stats = base_query.with_entities(
            CasePool.case_category,
            func.count(CasePool.id).label('count')
        ).group_by(CasePool.case_category).all()
        
        total_debt = base_query.with_entities(
            func.sum(CasePool.debt_amount)
        ).scalar() or 0
        
        today = datetime.now().strftime('%Y-%m-%d')
        today_count = base_query.filter(
            func.date(CasePool.created_at) == today
        ).count()
        
        month_start = datetime.now().replace(day=1).strftime('%Y-%m-%d')
        month_count = base_query.filter(
            CasePool.created_at >= month_start
        ).count()
        
        overdue_30 = base_query.filter(CasePool.overdue_days > 30).count()
        overdue_60 = base_query.filter(CasePool.overdue_days > 60).count()
        overdue_90 = base_query.filter(CasePool.overdue_days > 90).count()
        
        return {
            'code': 0,
            'data': {
                'totalCount': total_count,
                'todayCount': today_count,
                'monthCount': month_count,
                'totalDebt': float(total_debt),
                'byStatus': {item.case_status: item.count for item in status_stats},
                'byStage': {item.case_stage: item.count for item in stage_stats},
                'byCategory': {item.case_category: item.count for item in category_stats},
                'overdueStats': {
                    'overdue30': overdue_30,
                    'overdue60': overdue_60,
                    'overdue90': overdue_90
                }
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>', methods=['GET'])
@token_required
def get_detail(case_id):
    """获取案件详情"""
    try:
        case = db_session.query(CasePool).get(case_id)
        
        if not case or case.del_flag == 1:
            return {'code': 404, 'message': '案件不存在'}
        
        result = case.to_dict()
        
        ext_fields = case.ext_fields or {}
        
        def extract_amount_from_ext(key_names):
            for key in key_names:
                for ext_key, ext_val in ext_fields.items():
                    if key in ext_key:
                        try:
                            return float(ext_val)
                        except:
                            pass
            return None
        
        def extract_date_from_ext(key_names):
            for key in key_names:
                for ext_key, ext_val in ext_fields.items():
                    if key in ext_key and ext_val:
                        for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%Y年%m月%d日']:
                            try:
                                return datetime.strptime(str(ext_val).strip(), fmt).date().isoformat()
                            except:
                                pass
            return None
        
        if result.get('debtPrincipal', 0) == 0:
            val = extract_amount_from_ext(['本金', '贷款本金'])
            if val is not None:
                result['debtPrincipal'] = val
        
        if result.get('debtInterest', 0) == 0:
            val = extract_amount_from_ext(['利息', '贷款利息'])
            if val is not None:
                result['debtInterest'] = val
        
        if result.get('debtPenalty', 0) == 0:
            val = extract_amount_from_ext(['违约金', '罚息', '滞纳金'])
            if val is not None:
                result['debtPenalty'] = val
        
        if result.get('debtOther', 0) == 0:
            val = extract_amount_from_ext(['官费', '其他费用', '诉讼费'])
            if val is not None:
                result['debtOther'] = val
        
        if result.get('annualRate', 0) == 0:
            val = extract_amount_from_ext(['年化利率', '年利率', '利率'])
            if val is not None:
                result['annualRate'] = val
        
        if result.get('overdueRate', 0) == 0:
            val = extract_amount_from_ext(['逾期利率', '罚息利率'])
            if val is not None:
                result['overdueRate'] = val
        
        if not result.get('loanDate'):
            val = extract_date_from_ext(['放款日期', '贷款日期'])
            if val:
                result['loanDate'] = val
        
        if not result.get('dueDate'):
            val = extract_date_from_ext(['到期日期', '到期时间'])
            if val:
                result['dueDate'] = val
        
        if not result.get('overdueStartDate'):
            val = extract_date_from_ext(['逾期开始', '开始逾期'])
            if val:
                result['overdueStartDate'] = val
        
        if not result.get('caseArea'):
            for ext_key, ext_val in ext_fields.items():
                if '地区' in ext_key or '区域' in ext_key:
                    if ext_val and isinstance(ext_val, str):
                        result['caseArea'] = ext_val
                        break
                if '贷款发放机构地区' in ext_key:
                    if ext_val and isinstance(ext_val, str):
                        result['caseArea'] = ext_val
                        break
        
        records = db_session.query(CollectionRecord).filter(
            CollectionRecord.case_id == case_id
        ).order_by(CollectionRecord.created_at.desc()).limit(100).all()
        result['followList'] = [r.to_dict() for r in records]
        
        payments = db_session.query(PaymentRecord).filter(
            PaymentRecord.case_id == case_id
        ).order_by(PaymentRecord.created_at.desc()).all()
        result['paymentRecords'] = [p.to_dict() for p in payments]
        
        result['archiveFiles'] = []
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>', methods=['PUT'])
@token_required
def update_case(case_id):
    """更新案件信息"""
    try:
        case = db_session.query(CasePool).get(case_id)
        
        if not case or case.del_flag == 1:
            return {'code': 404, 'message': '案件不存在'}
        
        data = request.get_json()
        
        if 'case_category' in data:
            case.case_category = data['case_category']
        
        if 'case_area' in data:
            case.case_area = data['case_area']
        
        if 'case_stage' in data:
            case.case_stage = data['case_stage']
        
        if 'remark' in data:
            case.remark = data['remark']
        
        case.updated_at = datetime.now()
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/assign', methods=['POST'])
@token_required
def assign():
    """分配案件"""
    try:
        data = request.get_json()
        
        case_ids = data.get('case_ids', [])
        handler_id = data.get('handler_id')
        assign_type = data.get('assign_type', 'phone')
        
        if not case_ids:
            return {'code': 400, 'message': '请选择要分配的案件'}
        
        if not handler_id:
            return {'code': 400, 'message': '请选择处理人'}
        
        from app.models.system import SysUser
        handler = db_session.query(SysUser).get(handler_id)
        if not handler:
            return {'code': 400, 'message': '处理人不存在'}
        
        if handler.status != 1:
            return {'code': 400, 'message': '该处理人已停用'}
        
        success_count = 0
        skip_count = 0
        
        for case_id in case_ids:
            case = db_session.query(CasePool).get(case_id)
            if case:
                if case.case_status == 2:
                    skip_count += 1
                    continue
                
                if assign_type == 'phone':
                    old_handler_id = case.current_handler_id
                    old_handler_name = case.current_handler_name
                    
                    case.current_handler_id = handler_id
                    case.current_handler_name = handler.real_name
                else:
                    old_handler_id = case.visit_handler_id
                    old_handler_name = case.visit_handler_name
                    
                    case.visit_handler_id = handler_id
                    case.visit_handler_name = handler.real_name
                
                case.case_status = 1
                case.assign_time = datetime.now()
                case.updated_at = datetime.now()
                
                try:
                    from sqlalchemy import text
                    db_session.execute(text("""
                        INSERT INTO case_assign_history 
                        (case_id, case_no, old_handler_id, old_handler_name, new_handler_id, new_handler_name, assign_type, created_by, created_at)
                        VALUES (:case_id, :case_no, :old_handler_id, :old_handler_name, :new_handler_id, :new_handler_name, :assign_type_val, :created_by, NOW())
                    """), {
                        'case_id': case.id,
                        'case_no': case.case_no,
                        'old_handler_id': old_handler_id,
                        'old_handler_name': old_handler_name,
                        'new_handler_id': handler_id,
                        'new_handler_name': handler.real_name,
                        'assign_type_val': assign_type,
                        'created_by': g.current_user_id
                    })
                except:
                    pass
                
                success_count += 1
        
        db_session.commit()
        
        assign_text = '电催' if assign_type == 'phone' else '外访'
        msg = f'成功分配{success_count}个案件到{assign_text}'
        if skip_count > 0:
            msg += f'，跳过{skip_count}个已结案案件'
        
        return {'code': 0, 'message': msg}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-assign', methods=['POST'])
@token_required
def batch_assign():
    """批量分配案件（支持多人分配、平均分配、智能分配）"""
    try:
        data = request.get_json()
        
        case_ids = data.get('case_ids', [])
        handler_ids = data.get('handler_ids', [])
        assign_type = data.get('assign_type', 'phone')
        assign_mode = data.get('assign_mode', 'single')
        select_mode = data.get('select_mode', 'manual')
        query_params = data.get('query_params')
        
        if select_mode == 'allPages' and query_params:
            query = db_session.query(CasePool).filter(CasePool.del_flag == 0)
            
            if query_params.get('caseNo'):
                query = query.filter(CasePool.case_no.ilike(f"%{query_params['caseNo']}%"))
            if query_params.get('debtorName'):
                query = query.filter(CasePool.debtor_name.ilike(f"%{query_params['debtorName']}%"))
            if query_params.get('debtorPhone'):
                query = query.filter(CasePool.debtor_phone.ilike(f"%{query_params['debtorPhone']}%"))
            if query_params.get('caseStatus') is not None:
                query = query.filter(CasePool.case_status == query_params['caseStatus'])
            if query_params.get('projectId'):
                query = query.filter(CasePool.project_id == query_params['projectId'])
            
            case_ids = [c.id for c in query.all()]
        
        if not case_ids:
            return {'code': 400, 'message': '请选择要分配的案件'}
        
        if not handler_ids:
            return {'code': 400, 'message': '请选择处理人'}
        
        from app.models.system import SysUser
        handlers = db_session.query(SysUser).filter(SysUser.id.in_(handler_ids)).all()
        if not handlers:
            return {'code': 400, 'message': '处理人不存在'}
        
        for handler in handlers:
            if handler.status != 1:
                return {'code': 400, 'message': f'处理人 {handler.real_name} 已停用'}
        
        cases = db_session.query(CasePool).filter(CasePool.id.in_(case_ids)).all()
        valid_cases = [c for c in cases if c.case_status != 2]
        
        if not valid_cases:
            return {'code': 400, 'message': '没有可分配的案件（所选案件已结案）'}
        
        assign_result = {h.id: [] for h in handlers}
        
        manual_assigns = data.get('manual_assigns', {})
        ratio_assigns = data.get('ratio_assigns', {})
        
        if assign_mode == 'single':
            handler_id = handler_ids[0]
            handler = next((h for h in handlers if h.id == handler_id), None)
            for case in valid_cases:
                assign_result[handler_id].append(case)
        
        elif assign_mode == 'manual':
            total_cases = len(valid_cases)
            use_ratio = False
            
            if ratio_assigns:
                total_ratio = sum(float(v) for v in ratio_assigns.values())
                if abs(total_ratio - 100) < 0.01:
                    use_ratio = True
            
            if use_ratio:
                case_index = 0
                for handler_id in handler_ids:
                    ratio = float(ratio_assigns.get(str(handler_id), 0))
                    assign_count = round((ratio / 100) * total_cases)
                    for i in range(assign_count):
                        if case_index < len(valid_cases):
                            assign_result[handler_id].append(valid_cases[case_index])
                            case_index += 1
            else:
                case_index = 0
                for handler_id in handler_ids:
                    assign_count = int(manual_assigns.get(str(handler_id), 0))
                    for i in range(assign_count):
                        if case_index < len(valid_cases):
                            assign_result[handler_id].append(valid_cases[case_index])
                            case_index += 1
        
        elif assign_mode == 'average':
            case_count = len(valid_cases)
            handler_count = len(handler_ids)
            base_count = case_count // handler_count
            remainder = case_count % handler_count
            
            case_index = 0
            for i, handler_id in enumerate(handler_ids):
                count = base_count + (1 if i < remainder else 0)
                for j in range(count):
                    if case_index < len(valid_cases):
                        assign_result[handler_id].append(valid_cases[case_index])
                        case_index += 1
        
        elif assign_mode == 'smart':
            handler_case_counts = {}
            for handler_id in handler_ids:
                if assign_type == 'phone':
                    count = db_session.query(CasePool).filter(
                        CasePool.current_handler_id == handler_id,
                        CasePool.case_status == 1,
                        CasePool.del_flag == 0
                    ).count()
                else:
                    count = db_session.query(CasePool).filter(
                        CasePool.visit_handler_id == handler_id,
                        CasePool.case_status == 1,
                        CasePool.del_flag == 0
                    ).count()
                handler_case_counts[handler_id] = count
            
            for case in valid_cases:
                min_handler_id = min(handler_case_counts.keys(), key=lambda x: handler_case_counts[x])
                assign_result[min_handler_id].append(case)
                handler_case_counts[min_handler_id] += 1
        
        success_count = 0
        for handler_id, assigned_cases in assign_result.items():
            if not assigned_cases:
                continue
            
            handler = next((h for h in handlers if h.id == handler_id), None)
            if not handler:
                continue
            
            for case in assigned_cases:
                if assign_type == 'phone':
                    old_handler_id = case.current_handler_id
                    old_handler_name = case.current_handler_name
                    case.current_handler_id = handler_id
                    case.current_handler_name = handler.real_name
                else:
                    old_handler_id = case.visit_handler_id
                    old_handler_name = case.visit_handler_name
                    case.visit_handler_id = handler_id
                    case.visit_handler_name = handler.real_name
                
                case.case_status = 1
                case.assign_time = datetime.now()
                case.updated_at = datetime.now()
                
                try:
                    from sqlalchemy import text
                    db_session.execute(text("""
                        INSERT INTO case_assign_history 
                        (case_id, case_no, old_handler_id, old_handler_name, new_handler_id, new_handler_name, assign_type, created_by, created_at)
                        VALUES (:case_id, :case_no, :old_handler_id, :old_handler_name, :new_handler_id, :new_handler_name, :assign_type_val, :created_by, NOW())
                    """), {
                        'case_id': case.id,
                        'case_no': case.case_no,
                        'old_handler_id': old_handler_id,
                        'old_handler_name': old_handler_name,
                        'new_handler_id': handler_id,
                        'new_handler_name': handler.real_name,
                        'assign_type_val': assign_type,
                        'created_by': g.current_user_id
                    })
                except:
                    pass
                
                success_count += 1
        
        db_session.commit()
        
        assign_text = '电催' if assign_type == 'phone' else '外访'
        mode_text = {'single': '单人分配', 'average': '平均分配', 'smart': '智能分配'}.get(assign_mode, '分配')
        
        result_details = []
        for handler_id, assigned_cases in assign_result.items():
            if assigned_cases:
                handler = next((h for h in handlers if h.id == handler_id), None)
                result_details.append(f"{handler.real_name}: {len(assigned_cases)}案")
        
        msg = f'{mode_text}成功，共{success_count}个案件分配到{assign_text}。' + '、'.join(result_details)
        
        return {'code': 0, 'message': msg}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/auto-assign', methods=['POST'])
@token_required
def auto_assign():
    """自动分配案件"""
    try:
        data = request.get_json()
        
        case_ids = data.get('case_ids', [])
        handler_ids = data.get('handler_ids', [])
        rule = data.get('rule', 'count')
        
        if not case_ids:
            return {'code': 400, 'message': '请选择要分配的案件'}
        
        if not handler_ids:
            return {'code': 400, 'message': '请选择处理人'}
        
        from app.models.system import SysUser
        handlers = db_session.query(SysUser).filter(
            SysUser.id.in_(handler_ids),
            SysUser.status == 1
        ).all()
        
        if not handlers:
            return {'code': 400, 'message': '没有可用的处理人'}
        
        cases = db_session.query(CasePool).filter(
            CasePool.id.in_(case_ids),
            CasePool.case_status != 2
        ).all()
        
        if not cases:
            return {'code': 400, 'message': '没有可分配的案件（已结案案件不能分配）'}
        
        handler_case_counts = {}
        for h in handlers:
            count = db_session.query(CasePool).filter(
                CasePool.current_handler_id == h.id,
                CasePool.case_status == 1,
                CasePool.del_flag == 0
            ).count()
            handler_case_counts[h.id] = count
        
        if rule == 'count':
            for case in cases:
                min_handler_id = min(handler_case_counts, key=handler_case_counts.get)
                handler = next(h for h in handlers if h.id == min_handler_id)
                
                old_handler_id = case.current_handler_id
                old_handler_name = case.current_handler_name
                
                case.current_handler_id = handler.id
                case.current_handler_name = handler.real_name
                case.case_status = 1
                case.assign_time = datetime.now()
                case.updated_at = datetime.now()
                
                handler_case_counts[handler.id] += 1
                
                try:
                    from sqlalchemy import text
                    db_session.execute(text("""
                        INSERT INTO case_assign_history 
                        (case_id, case_no, old_handler_id, old_handler_name, new_handler_id, new_handler_name, assign_type, created_by, created_at)
                        VALUES (:case_id, :case_no, :old_handler_id, :old_handler_name, :new_handler_id, :new_handler_name, 'auto', :created_by, NOW())
                    """), {
                        'case_id': case.id,
                        'case_no': case.case_no,
                        'old_handler_id': old_handler_id,
                        'old_handler_name': old_handler_name,
                        'new_handler_id': handler.id,
                        'new_handler_name': handler.real_name,
                        'created_by': g.current_user_id
                    })
                except:
                    pass
                    
        elif rule == 'amount':
            sorted_cases = sorted(cases, key=lambda x: x.debt_amount or 0, reverse=True)
            handler_amounts = {h.id: 0 for h in handlers}
            
            for case in sorted_cases:
                min_handler_id = min(handler_amounts, key=handler_amounts.get)
                handler = next(h for h in handlers if h.id == min_handler_id)
                
                old_handler_id = case.current_handler_id
                old_handler_name = case.current_handler_name
                
                case.current_handler_id = handler.id
                case.current_handler_name = handler.real_name
                case.case_status = 1
                case.assign_time = datetime.now()
                case.updated_at = datetime.now()
                
                handler_amounts[handler.id] += case.debt_amount or 0
                
                try:
                    from sqlalchemy import text
                    db_session.execute(text("""
                        INSERT INTO case_assign_history 
                        (case_id, case_no, old_handler_id, old_handler_name, new_handler_id, new_handler_name, assign_type, created_by, created_at)
                        VALUES (:case_id, :case_no, :old_handler_id, :old_handler_name, :new_handler_id, :new_handler_name, 'auto', :created_by, NOW())
                    """), {
                        'case_id': case.id,
                        'case_no': case.case_no,
                        'old_handler_id': old_handler_id,
                        'old_handler_name': old_handler_name,
                        'new_handler_id': handler.id,
                        'new_handler_name': handler.real_name,
                        'created_by': g.current_user_id
                    })
                except:
                    pass
        else:
            for i, case in enumerate(cases):
                handler = handlers[i % len(handlers)]
                case.current_handler_id = handler.id
                case.current_handler_name = handler.real_name
                case.case_status = 1
                case.assign_time = datetime.now()
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功分配{len(cases)}个案件'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/template', methods=['GET'])
@token_required
def download_template():
    """下载导入模板"""
    try:
        import pandas as pd
        from io import BytesIO
        from flask import send_file
        
        data = {
            '债务人姓名': ['张三'],
            '身份证号': ['110101199001011234'],
            '联系电话': ['13800138000'],
            '地址': ['北京市朝阳区'],
            '欠款金额': [10000],
            '本金': [8000],
            '利息': [2000],
            '逾期天数': [30]
        }
        
        df = pd.DataFrame(data)
        
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='案件导入模板')
        
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'案件导入模板_{datetime.now().strftime("%Y%m%d")}.xlsx'
        )
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/parse-excel', methods=['POST'])
@token_required
def parse_excel():
    """解析Excel文件，返回列信息"""
    try:
        if 'file' not in request.files:
            return {'code': 400, 'message': '请上传文件'}
        
        file = request.files['file']
        
        import pandas as pd
        df = pd.read_excel(file)
        
        system_fields = {
            'debtor_name': '债务人姓名',
            'debtor_id_card': '身份证号',
            'debtor_phone': '联系电话',
            'debtor_address': '地址',
            'debt_amount': '欠款金额',
            'debt_principal': '本金',
            'debt_interest': '利息',
            'debt_penalty': '违约金/罚息',
            'overdue_days': '逾期天数',
            'case_no': '案件编号',
            'remark': '备注'
        }
        
        columns = []
        for col in df.columns:
            sample_values = df[col].dropna().head(3).tolist()
            sample_str = ', '.join([str(v) for v in sample_values[:2]]) if sample_values else ''
            
            suggested_field = ''
            field_type = 'extra'
            col_lower = str(col).lower()
            if '姓名' in col or 'name' in col_lower:
                suggested_field = 'debtor_name'
                field_type = 'system'
            elif '身份证' in col or 'id' in col_lower:
                suggested_field = 'debtor_id_card'
                field_type = 'system'
            elif '电话' in col or '手机' in col or 'phone' in col_lower:
                suggested_field = 'debtor_phone'
                field_type = 'system'
            elif '地址' in col or 'address' in col_lower:
                suggested_field = 'debtor_address'
                field_type = 'system'
            elif '欠款' in col or '金额' in col or 'amount' in col_lower:
                suggested_field = 'debt_amount'
                field_type = 'system'
            elif '本金' in col or 'principal' in col_lower:
                suggested_field = 'debt_principal'
                field_type = 'system'
            elif '利息' in col or 'interest' in col_lower:
                suggested_field = 'debt_interest'
                field_type = 'system'
            elif '违约' in col or '罚息' in col:
                suggested_field = 'debt_penalty'
                field_type = 'system'
            elif '逾期' in col or 'overdue' in col_lower:
                suggested_field = 'overdue_days'
                field_type = 'system'
            
            columns.append({
                'name': str(col),
                'suggestedField': suggested_field,
                'suggestedFieldLabel': system_fields.get(suggested_field, ''),
                'fieldType': field_type,
                'sampleValue': sample_str
            })
        
        return {'code': 0, 'data': {'columns': columns, 'systemFields': system_fields}}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


def _do_import_cases_background(file_path, project_id, field_mapping_str, import_type, no_rule_id, task_id, user_id, user_name, file_name, batch_no=''):
    """后台执行案件导入"""
    from app import db_session as bg_db_session
    import pandas as pd
    import os
    
    try:
        start_time = datetime.now()
        
        try:
            field_mapping = json.loads(field_mapping_str) if field_mapping_str else {}
        except:
            field_mapping = {}
        
        field_configs = bg_db_session.execute(
            text("SELECT field_code, field_name, is_required FROM import_field_config WHERE status = 1")
        ).fetchall()
        
        field_config_map = {f[1]: f[0] for f in field_configs}
        required_fields = {f[0]: f[1] for f in field_configs if f[2] == 1}
        
        project = bg_db_session.query(Project).get(project_id)
        if not project:
            bg_db_session.execute(
                text("UPDATE import_progress SET status = 'failed', message = '项目不存在' WHERE task_id = :task_id"),
                {'task_id': task_id}
            )
            bg_db_session.commit()
            return
        
        no_rule = None
        if no_rule_id:
            no_rule = bg_db_session.execute(
                text("SELECT id, prefix, date_format, seq_length, start_seq, current_seq, reset_cycle, sep_char FROM case_no_rule WHERE id = :id AND status = 1"),
                {'id': int(no_rule_id)}
            ).fetchone()
        
        df = pd.read_excel(file_path)
        df.columns = [str(col).strip() for col in df.columns]
        total_rows = len(df)
        
        bg_db_session.execute(
            text("UPDATE import_progress SET total = :total, message = '正在导入...' WHERE task_id = :task_id"),
            {'task_id': task_id, 'total': total_rows}
        )
        bg_db_session.commit()
        
        mapped_columns = set(field_mapping.keys())
        extra_columns = [col for col in df.columns if col not in mapped_columns]
        
        debtor_cache = {}
        
        insert_count = 0
        update_count = 0
        fail_count = 0
        duplicate_count = 0
        errors = []
        
        batch_no = f"IMP{datetime.now().strftime('%Y%m%d%H%M%S')}"
        batch_size = 50
        batch_count = 0
        progress_update_interval = 5
        last_progress_update = 0
        
        for index, row in df.iterrows():
            try:
                row_data = {}
                for excel_col, system_field in field_mapping.items():
                    if system_field and excel_col in row.index:
                        row_data[system_field] = row.get(excel_col)
                
                ext_fields = {}
                for col in extra_columns:
                    value = row.get(col)
                    if pd.notna(value):
                        if isinstance(value, float):
                            if value == int(value):
                                ext_fields[col] = int(value)
                            else:
                                ext_fields[col] = value
                        else:
                            ext_fields[col] = str(value)
                
                if not row_data:
                    for col in df.columns:
                        col_lower = str(col).lower()
                        col_str = str(col)
                        
                        if col_str in field_config_map:
                            row_data[field_config_map[col_str]] = row.get(col)
                        elif col_str in FIELD_NAME_CODE_MAP:
                            row_data[FIELD_NAME_CODE_MAP[col_str]] = row.get(col)
                        elif '姓名' in col_str or 'name' in col_lower:
                            row_data['debtor_name'] = row.get(col)
                        elif '身份证' in col_str or 'id' in col_lower:
                            row_data['debtor_id_card'] = row.get(col)
                        elif '电话' in col_str or '手机' in col_str or 'phone' in col_lower:
                            row_data['debtor_phone'] = row.get(col)
                        elif '地址' in col_str or 'address' in col_lower:
                            row_data['debtor_address'] = row.get(col)
                        elif '欠款' in col_str or '金额' in col_str or 'amount' in col_lower:
                            row_data['debt_amount'] = row.get(col)
                        elif '本金' in col_str:
                            row_data['debt_principal'] = row.get(col)
                        elif '利息' in col_str:
                            row_data['debt_interest'] = row.get(col)
                        elif '违约' in col_str or '罚息' in col_str:
                            row_data['debt_penalty'] = row.get(col)
                        elif '官费' in col_str or '其他费用' in col_str:
                            row_data['debt_other'] = row.get(col)
                        elif '逾期天数' in col_str or '逾期期数' in col_str:
                            row_data['overdue_days'] = row.get(col)
                        elif '年化利率' in col_str or '年利率' in col_str or '利率' in col_str:
                            row_data['annual_rate'] = row.get(col)
                        elif '逾期利率' in col_str or '罚息利率' in col_str:
                            row_data['overdue_rate'] = row.get(col)
                        elif '放款日期' in col_str or '贷款日期' in col_str:
                            row_data['loan_date'] = row.get(col)
                        elif '到期日期' in col_str or 'due' in col_lower:
                            row_data['due_date'] = row.get(col)
                        elif '逾期开始' in col_str or '开始逾期' in col_str:
                            row_data['overdue_start_date'] = row.get(col)
                
                name = str(row_data.get('debtor_name', '') or '').strip()
                
                if 'debtor_name' in required_fields and not name:
                    fail_count += 1
                    errors.append({
                        'row': index + 2,
                        'name': '',
                        'phone': str(row_data.get('debtor_phone', '')),
                        'error': f'{required_fields["debtor_name"]}不能为空',
                        'detail': 'Excel第{}行，{}字段为空，请检查数据'.format(index + 2, required_fields["debtor_name"])
                    })
                    continue
                
                amount = row_data.get('debt_amount', 0)
                
                if 'debt_amount' in required_fields and (not amount or (isinstance(amount, (int, float)) and amount <= 0)):
                    fail_count += 1
                    errors.append({
                        'row': index + 2,
                        'name': name,
                        'phone': str(row_data.get('debtor_phone', '')),
                        'error': f'{required_fields["debt_amount"]}必须大于0',
                        'detail': 'Excel第{}行，客户【{}】的{}为{}，金额必须为正数'.format(index + 2, name, required_fields["debt_amount"], amount)
                    })
                    continue
                
                id_card = str(row_data.get('debtor_id_card', '') or '').strip()
                phone = str(row_data.get('debtor_phone', '') or '').strip()
                address = str(row_data.get('debtor_address', '') or '').strip()
                
                if id_card and not validate_id_card(id_card):
                    fail_count += 1
                    errors.append({
                        'row': index + 2,
                        'name': name,
                        'phone': phone,
                        'error': '身份证号格式不正确',
                        'detail': 'Excel第{}行，客户【{}】的身份证号【{}】格式错误'.format(index + 2, name, id_card)
                    })
                    continue
                
                if phone and not validate_phone(phone):
                    fail_count += 1
                    errors.append({
                        'row': index + 2,
                        'name': name,
                        'phone': phone,
                        'error': '手机号格式不正确',
                        'detail': 'Excel第{}行，客户【{}】的手机号【{}】格式错误'.format(index + 2, name, phone)
                    })
                    continue
                
                case_no_val = row_data.get('case_no')
                if case_no_val and not pd.isna(case_no_val):
                    case_no_val = str(case_no_val).strip()
                    existing_case = bg_db_session.query(CasePool).filter(
                        CasePool.case_no == case_no_val,
                        CasePool.del_flag == 0
                    ).first()
                    
                    if existing_case:
                        if import_type == 'add':
                            duplicate_count += 1
                            errors.append({
                                'row': index + 2,
                                'name': name,
                                'phone': phone,
                                'error': '案件编号已存在',
                                'detail': 'Excel第{}行，案件编号【{}】已存在，跳过导入'.format(index + 2, case_no_val)
                            })
                            continue
                        elif import_type in ['update', 'addOrUpdate']:
                            existing_case.debtor_name = name
                            existing_case.debtor_phone = phone
                            existing_case.debtor_address = address
                            if id_card:
                                existing_case.debtor_id_card = id_card
                            
                            principal = row_data.get('debt_principal', 0)
                            interest = row_data.get('debt_interest', 0)
                            penalty = row_data.get('debt_penalty', 0)
                            other = row_data.get('debt_other', 0)
                            overdue_days = row_data.get('overdue_days', 0)
                            
                            try:
                                existing_case.debt_amount = float(amount) if amount else 0
                                existing_case.debt_principal = float(principal) if principal else 0
                                existing_case.debt_interest = float(interest) if interest else 0
                                existing_case.debt_penalty = float(penalty) if penalty else 0
                                existing_case.debt_other = float(other) if other else 0
                                existing_case.overdue_days = int(overdue_days) if overdue_days else 0
                            except (ValueError, TypeError):
                                pass
                            
                            annual_rate = row_data.get('annual_rate')
                            if annual_rate and not pd.isna(annual_rate):
                                try:
                                    existing_case.annual_rate = float(annual_rate)
                                except (ValueError, TypeError):
                                    pass
                            
                            overdue_rate = row_data.get('overdue_rate')
                            if overdue_rate and not pd.isna(overdue_rate):
                                try:
                                    existing_case.overdue_rate = float(overdue_rate)
                                except (ValueError, TypeError):
                                    pass
                            
                            loan_date = row_data.get('loan_date')
                            if loan_date and not pd.isna(loan_date):
                                try:
                                    if isinstance(loan_date, str):
                                        existing_case.loan_date = datetime.strptime(loan_date, '%Y-%m-%d').date()
                                    else:
                                        existing_case.loan_date = loan_date
                                except:
                                    pass
                            
                            due_date = row_data.get('due_date')
                            if due_date and not pd.isna(due_date):
                                try:
                                    if isinstance(due_date, str):
                                        existing_case.due_date = datetime.strptime(due_date, '%Y-%m-%d').date()
                                    else:
                                        existing_case.due_date = due_date
                                except:
                                    pass
                            
                            overdue_start_date = row_data.get('overdue_start_date')
                            if overdue_start_date and not pd.isna(overdue_start_date):
                                try:
                                    if isinstance(overdue_start_date, str):
                                        existing_case.overdue_start_date = datetime.strptime(overdue_start_date, '%Y-%m-%d').date()
                                    else:
                                        existing_case.overdue_start_date = overdue_start_date
                                except:
                                    pass
                            
                            remark = row_data.get('remark')
                            if remark and not pd.isna(remark):
                                existing_case.remark = str(remark)
                            
                            if ext_fields:
                                existing_case.ext_fields = ext_fields
                            existing_case.updated_at = datetime.now()
                            update_count += 1
                            continue
                
                same_project_cases_count = 0
                other_project_cases = []
                if id_card:
                    same_project_cases = bg_db_session.query(CasePool).filter(
                        CasePool.project_id == project_id,
                        CasePool.debtor_id_card == id_card,
                        CasePool.del_flag == 0
                    ).all()
                    same_project_cases_count = len(same_project_cases)
                    
                    other_project_cases = bg_db_session.query(CasePool).filter(
                        CasePool.project_id != project_id,
                        CasePool.debtor_id_card == id_card,
                        CasePool.del_flag == 0
                    ).limit(5).all()
                
                if import_type == 'update':
                    duplicate_count += 1
                    continue
                
                debtor = None
                if id_card and id_card in debtor_cache:
                    debtor = debtor_cache[id_card]
                elif id_card:
                    debtor = bg_db_session.query(DebtorMaster).filter(
                        DebtorMaster.debtor_id_card == str(id_card)
                    ).first()
                    if debtor:
                        debtor_cache[id_card] = debtor
                
                if not debtor:
                    debtor_no = f"DB{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:4]}"
                    debtor = DebtorMaster(
                        id=generate_distributed_id(),
                        debtor_no=debtor_no,
                        debtor_name=str(name),
                        debtor_id_card=str(id_card) if id_card else '',
                        phones=[str(phone)] if phone else [],
                        addresses=[{'address': str(address), 'type': 'home'}] if address else [],
                        total_cases=0,
                        total_debt=0
                    )
                    bg_db_session.add(debtor)
                    bg_db_session.flush()
                    if id_card:
                        debtor_cache[id_card] = debtor
                
                if not case_no_val or pd.isna(case_no_val):
                    if no_rule:
                        prefix = no_rule[1] or ''
                        date_format = no_rule[2] or '%Y%m%d'
                        seq_length = no_rule[4] or 4
                        start_seq = no_rule[5] or 1
                        sep_char = no_rule[7] or ''
                        
                        date_str = datetime.now().strftime(date_format)
                        
                        bg_db_session.execute(
                            text("UPDATE case_no_rule SET current_seq = current_seq + 1 WHERE id = :id"),
                            {'id': no_rule[0]}
                        )
                        
                        rule_info = bg_db_session.execute(
                            text("SELECT current_seq FROM case_no_rule WHERE id = :id"),
                            {'id': no_rule[0]}
                        ).fetchone()
                        current_seq = rule_info[0] if rule_info else start_seq
                        
                        seq_str = str(current_seq).zfill(seq_length)
                        case_no_val = f"{prefix}{sep_char}{date_str}{sep_char}{seq_str}"
                    else:
                        case_no_val = generate_case_no(project.project_code, project_id)
                    
                    existing_case = bg_db_session.query(CasePool).filter(CasePool.case_no == str(case_no_val)).first()
                    if existing_case:
                        case_no_val = f"{case_no_val}_{datetime.now().strftime('%H%M%S')}"
                
                debt_amount_val = 0
                try:
                    debt_amount_val = float(amount) if amount else 0
                except (ValueError, TypeError):
                    debt_amount_val = 0
                
                case_ext_fields = ext_fields.copy() if ext_fields else {}
                if same_project_cases_count > 0:
                    case_ext_fields['_same_project_count'] = same_project_cases_count
                if other_project_cases:
                    case_ext_fields['_other_projects'] = [
                        {'project': c.project_name, 'case_no': c.case_no} 
                        for c in other_project_cases
                    ]
                
                excel_batch_no = row_data.get('batch_no')
                if excel_batch_no and not pd.isna(excel_batch_no):
                    excel_batch_no = str(excel_batch_no).strip()
                else:
                    excel_batch_no = None
                
                final_batch_no = excel_batch_no or batch_no
                
                distributed_id = generate_distributed_id()
                
                case = CasePool(
                    id=distributed_id,
                    case_no=str(case_no_val),
                    project_id=project_id,
                    project_name=project.project_name,
                    debtor_id=debtor.id,
                    debtor_name=name,
                    debtor_id_card=id_card,
                    debtor_phone=phone,
                    debtor_address=address,
                    debt_amount=debt_amount_val,
                    debt_principal=float(row_data.get('debt_principal', 0) or 0),
                    debt_interest=float(row_data.get('debt_interest', 0) or 0),
                    debt_penalty=float(row_data.get('debt_penalty', 0) or 0),
                    debt_other=float(row_data.get('debt_other', 0) or 0),
                    overdue_days=int(row_data.get('overdue_days', 0) or 0),
                    case_status=0,
                    case_stage='待分配',
                    ext_fields=case_ext_fields if case_ext_fields else None,
                    remark=str(row_data.get('remark', '') or ''),
                    batch_no=final_batch_no,
                    created_by=user_id
                )
                
                bg_db_session.add(case)
                
                debtor.total_cases = (debtor.total_cases or 0) + 1
                debtor.total_debt = (debtor.total_debt or 0) + debt_amount_val
                
                insert_count += 1
                batch_count += 1
                
                if index - last_progress_update >= progress_update_interval:
                    try:
                        bg_db_session.execute(
                            text("UPDATE import_progress SET current = :current, insert_count = :insert_count, update_count = :update_count, fail = :fail, message = :message WHERE task_id = :task_id"),
                            {'task_id': task_id, 'current': index + 1, 'insert_count': insert_count, 'update_count': update_count, 'fail': fail_count, 'message': f'正在导入... {index + 1}/{total_rows}'}
                        )
                        bg_db_session.commit()
                        last_progress_update = index
                    except:
                        pass
                
                if batch_count >= batch_size:
                    try:
                        bg_db_session.commit()
                        batch_count = 0
                    except Exception as e:
                        bg_db_session.rollback()
                        batch_count = 0
                        raise e
                
            except Exception as e:
                bg_db_session.rollback()
                fail_count += 1
                batch_count = 0
                error_detail = str(e)
                
                if 'Duplicate entry' in error_detail and 'case_no' in error_detail:
                    error_detail = '案件编号重复'
                elif 'Duplicate entry' in error_detail:
                    error_detail = f'数据重复: {error_detail[:50]}'
                
                errors.append({
                    'row': index + 2,
                    'name': str(row_data.get('debtor_name', '')),
                    'phone': str(row_data.get('debtor_phone', '')),
                    'error': error_detail[:100],
                    'detail': 'Excel第{}行，客户【{}】导入失败，原因：{}'.format(
                        index + 2, 
                        str(row_data.get('debtor_name', '')) or '未知', 
                        error_detail
                    )
                })
        
        if insert_count > 0:
            project.total_cases = (project.total_cases or 0) + insert_count
        
        try:
            import_log = ImportLog(
                batch_no=batch_no,
                project_id=project_id,
                file_name=file_name,
                total_count=insert_count + update_count + fail_count + duplicate_count,
                success_count=insert_count,
                fail_count=fail_count,
                duplicate_count=duplicate_count,
                error_data=errors if errors else None,
                status=1,
                created_by=user_id
            )
            bg_db_session.add(import_log)
        except:
            pass
        
        bg_db_session.commit()
        
        try:
            import_time = int((datetime.now() - start_time).total_seconds())
            bg_db_session.execute(
                text("""
                    INSERT INTO import_history (import_type, project_id, project_name, file_name, file_size,
                        total_count, success_count, fail_count, update_count, duplicate_count, import_time,
                        status, mapping_config, operator_id, operator_name, created_at)
                    VALUES ('case', :project_id, :project_name, :file_name, :file_size,
                        :total, :success, :fail, :update, :duplicate, :import_time,
                        1, :mapping, :operator_id, :operator_name, NOW())
                """),
                {
                    'project_id': project_id,
                    'project_name': project.project_name if project else '',
                    'file_name': file_name,
                    'file_size': 0,
                    'total': insert_count + update_count + fail_count + duplicate_count,
                    'success': insert_count,
                    'fail': fail_count,
                    'update': update_count,
                    'duplicate': duplicate_count,
                    'import_time': import_time,
                    'mapping': field_mapping_str,
                    'operator_id': user_id,
                    'operator_name': user_name
                }
            )
            bg_db_session.commit()
        except Exception as e:
            log_error(f"保存导入历史失败: {e}", module='case')
        
        try:
            bg_db_session.execute(
                text("UPDATE import_progress SET current = :current, insert_count = :insert_count, update_count = :update_count, fail = :fail, status = 'completed', message = :message WHERE task_id = :task_id"),
                {'task_id': task_id, 'current': total_rows, 'insert_count': insert_count, 'update_count': update_count, 'fail': fail_count, 'message': f'导入完成，新增{insert_count}条，更新{update_count}条，失败{fail_count}条'}
            )
            bg_db_session.commit()
        except:
            pass
        
        try:
            os.remove(file_path)
        except:
            pass
        
    except Exception as e:
        try:
            bg_db_session.rollback()
            bg_db_session.execute(
                text("UPDATE import_progress SET status = 'failed', message = :message WHERE task_id = :task_id"),
                {'task_id': task_id, 'message': str(e)[:200]}
            )
            bg_db_session.commit()
        except:
            pass
        
        try:
            os.remove(file_path)
        except:
            pass


@bp.route('/import', methods=['POST'])
@token_required
def import_cases():
    """导入案件（异步）"""
    try:
        import os
        import tempfile
        
        if 'file' not in request.files:
            return {'code': 400, 'message': '请上传文件'}
        
        file = request.files['file']
        project_id = request.form.get('project_id') or request.form.get('projectId')
        field_mapping_str = request.form.get('field_mapping') or request.form.get('mapping', '{}')
        import_type = request.form.get('import_type', 'addOrUpdate')
        no_rule_id = request.form.get('no_rule_id')
        batch_no = request.form.get('batch_no', '') or request.form.get('batchNo', '')
        
        try:
            field_mapping = json.loads(field_mapping_str) if field_mapping_str else {}
        except:
            field_mapping = {}
        
        if not project_id:
            projects = db_session.query(Project).filter(Project.status == 1, Project.del_flag == 0).first()
            if projects:
                project_id = projects.id
            else:
                return {'code': 400, 'message': '请选择项目或先创建项目'}
        else:
            project = db_session.query(Project).get(project_id)
            if not project:
                return {'code': 400, 'message': '项目不存在'}
        
        temp_dir = tempfile.gettempdir()
        temp_file_path = os.path.join(temp_dir, f"import_{datetime.now().strftime('%Y%m%d%H%M%S')}_{str(uuid.uuid4())[:8]}.xlsx")
        file.save(temp_file_path)
        
        import pandas as pd
        df = pd.read_excel(temp_file_path)
        total_rows = len(df)
        
        task_id = f"TASK{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:8]}"
        
        db_session.execute(
            text("INSERT INTO import_progress (task_id, total, current, success, fail, status, message) VALUES (:task_id, :total, 0, 0, 0, 'processing', '正在准备导入...')"),
            {'task_id': task_id, 'total': total_rows}
        )
        db_session.commit()
        
        thread = threading.Thread(
            target=_do_import_cases_background,
            args=(temp_file_path, int(project_id), field_mapping_str, import_type, no_rule_id, task_id, g.current_user_id, g.current_user_name, file.filename, batch_no)
        )
        thread.daemon = True
        thread.start()
        
        return {
            'code': 0,
            'data': {
                'taskId': task_id,
                'total': total_rows
            },
            'message': '导入任务已启动'
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/export', methods=['GET'])
@token_required
def export_cases():
    """导出案件"""
    try:
        import pandas as pd
        from io import BytesIO
        from flask import send_file
        from app.models.case import RepaymentRecord, LawsuitCase, LawsuitProgress
        
        field_mapping = {
            'caseNo': ('案件编号', 'case_no'),
            'projectName': ('项目名称', 'project_name'),
            'debtorName': ('债务人姓名', 'debtor_name'),
            'debtorIdCard': ('身份证号', 'debtor_id_card'),
            'debtorPhone': ('联系电话', 'debtor_phone'),
            'debtorAddress': ('地址', 'debtor_address'),
            'debtAmount': ('欠款金额', 'debt_amount'),
            'debtPrincipal': ('本金', 'debt_principal'),
            'debtInterest': ('利息', 'debt_interest'),
            'debtPenalty': ('违约金', 'debt_penalty'),
            'overdueDays': ('逾期天数', 'overdue_days'),
            'caseStatus': ('案件状态', 'case_status'),
            'caseStage': ('案件阶段', 'case_stage'),
            'handlerName': ('催收员', 'current_handler_name'),
            'homeAddress': ('家庭地址', 'home_address'),
            'workUnit': ('工作单位', 'work_unit'),
            'province': ('省份', 'province'),
            'city': ('城市', 'city'),
            'remark': ('备注', 'remark'),
            'lastFollowTime': ('最后跟进', 'last_follow_time'),
            'createdAt': ('创建时间', 'created_at'),
            'assignTime': ('分配时间', 'assign_time')
        }
        
        status_map = {0: '待分配', 1: '催收中', 2: '已结案', 3: '已核销'}
        
        file_format = request.args.get('format', 'xlsx')
        all_fields = request.args.get('all_fields', 'false') == 'true'
        fields_param = request.args.get('fields', '')
        
        if file_format == 'json' and all_fields:
            selected_fields = list(field_mapping.keys())
        else:
            selected_fields = fields_param.split(',') if fields_param else list(field_mapping.keys())
        
        include_follow = request.args.get('include_follow', 'false') == 'true'
        follow_fields = request.args.get('follow_fields', '').split(',') if include_follow else []
        
        include_repayment = request.args.get('include_repayment', 'false') == 'true'
        repayment_fields = request.args.get('repayment_fields', '').split(',') if include_repayment else []
        
        include_lawsuit = request.args.get('include_lawsuit', 'false') == 'true'
        lawsuit_fields = request.args.get('lawsuit_fields', '').split(',') if include_lawsuit else []
        
        query = db_session.query(CasePool).filter(CasePool.del_flag == 0)
        
        case_ids = request.args.get('case_ids', '')
        if case_ids:
            ids = [int(x) for x in case_ids.split(',')]
            query = query.filter(CasePool.id.in_(ids))
        else:
            case_nos = request.args.get('case_nos', '')
            if case_nos:
                query = query.filter(CasePool.case_no.in_(case_nos.split(',')))
            
            debtor_name = request.args.get('debtor_name', '')
            if debtor_name:
                query = query.filter(CasePool.debtor_name.like(f'%{debtor_name}%'))
            
            debtor_phone = request.args.get('debtor_phone', '')
            if debtor_phone:
                query = query.filter(CasePool.debtor_phone.like(f'%{debtor_phone}%'))
            
            id_card = request.args.get('id_card', '')
            if id_card:
                query = query.filter(CasePool.debtor_id_card.like(f'%{id_card}%'))
            
            project_id = request.args.get('project_id', '')
            if project_id:
                query = query.filter(CasePool.project_id == int(project_id))
            
            case_status = request.args.get('case_status', '')
            if case_status:
                query = query.filter(CasePool.case_status == int(case_status))
            
            case_stage = request.args.get('case_stage', '')
            if case_stage:
                query = query.filter(CasePool.case_stage == case_stage)
            
            handler_id = request.args.get('handler_id', '')
            if handler_id:
                query = query.filter(CasePool.current_handler_id == int(handler_id))
            
            overdue_days_min = request.args.get('overdue_days_min', '')
            if overdue_days_min:
                query = query.filter(CasePool.overdue_days >= int(overdue_days_min))
            
            overdue_days_max = request.args.get('overdue_days_max', '')
            if overdue_days_max:
                query = query.filter(CasePool.overdue_days <= int(overdue_days_max))
            
            debt_amount_min = request.args.get('debt_amount_min', '')
            if debt_amount_min:
                query = query.filter(CasePool.debt_amount >= float(debt_amount_min))
            
            debt_amount_max = request.args.get('debt_amount_max', '')
            if debt_amount_max:
                query = query.filter(CasePool.debt_amount <= float(debt_amount_max))
            
            assign_time_start = request.args.get('assign_start', '')
            if assign_time_start:
                query = query.filter(CasePool.assign_time >= assign_time_start)
            
            assign_time_end = request.args.get('assign_end', '')
            if assign_time_end:
                query = query.filter(CasePool.assign_time <= assign_time_end + ' 23:59:59')
            
            created_at_start = request.args.get('created_start', '')
            if created_at_start:
                query = query.filter(CasePool.created_at >= created_at_start)
            
            created_at_end = request.args.get('created_end', '')
            if created_at_end:
                query = query.filter(CasePool.created_at <= created_at_end + ' 23:59:59')
        
        query = query.limit(5000)
        cases = query.all()
        
        case_id_list = [c.id for c in cases]
        
        follow_data = {}
        if include_follow and case_id_list:
            records = db_session.query(CollectionRecord).filter(
                CollectionRecord.case_id.in_(case_id_list)
            ).order_by(CollectionRecord.follow_time.desc()).all()
            for r in records:
                if r.case_id not in follow_data:
                    follow_data[r.case_id] = []
                follow_item = {}
                if 'followType' in follow_fields:
                    follow_item['跟进方式'] = r.follow_type
                if 'followResult' in follow_fields:
                    follow_item['跟进结果'] = r.follow_result
                if 'followContent' in follow_fields:
                    follow_item['跟进内容'] = r.follow_content
                if 'followTime' in follow_fields:
                    follow_item['跟进时间'] = r.follow_time.strftime('%Y-%m-%d %H:%M') if r.follow_time else ''
                if 'operatorName' in follow_fields:
                    follow_item['操作人'] = r.operator_name
                follow_data[r.case_id].append(follow_item)
        
        repayment_data = {}
        if include_repayment and case_id_list:
            records = db_session.query(RepaymentRecord).filter(
                RepaymentRecord.case_id.in_(case_id_list)
            ).order_by(RepaymentRecord.repayment_date.desc()).all()
            for r in records:
                if r.case_id not in repayment_data:
                    repayment_data[r.case_id] = []
                repayment_item = {}
                if 'amount' in repayment_fields:
                    repayment_item['还款金额'] = float(r.amount) if r.amount else 0
                if 'repaymentDate' in repayment_fields:
                    repayment_item['还款日期'] = r.repayment_date.isoformat() if r.repayment_date else ''
                if 'repaymentType' in repayment_fields:
                    repayment_item['还款方式'] = r.repayment_type
                if 'payerName' in repayment_fields:
                    repayment_item['付款人'] = r.payer_name
                if 'operatorName' in repayment_fields:
                    repayment_item['操作人'] = r.operator_name
                repayment_data[r.case_id].append(repayment_item)
        
        lawsuit_data = {}
        if include_lawsuit and case_id_list:
            lawsuit_cases = db_session.query(LawsuitCase).filter(
                LawsuitCase.case_id.in_(case_id_list)
            ).all()
            lawsuit_case_ids = [lc.id for lc in lawsuit_cases]
            case_lawsuit_map = {lc.case_id: lc.id for lc in lawsuit_cases}
            
            if lawsuit_case_ids:
                progresses = db_session.query(LawsuitProgress).filter(
                    LawsuitProgress.lawsuit_case_id.in_(lawsuit_case_ids)
                ).order_by(LawsuitProgress.created_at.desc()).all()
                
                for p in progresses:
                    case_id = None
                    for cid, lid in case_lawsuit_map.items():
                        if lid == p.lawsuit_case_id:
                            case_id = cid
                            break
                    if case_id:
                        if case_id not in lawsuit_data:
                            lawsuit_data[case_id] = []
                        lawsuit_item = {}
                        if 'lawsuitStage' in lawsuit_fields:
                            lawsuit_item['诉讼阶段'] = p.stage
                        if 'lawsuitStatus' in lawsuit_fields:
                            lawsuit_item['诉讼状态'] = p.status
                        if 'courtName' in lawsuit_fields:
                            lawsuit_item['法院名称'] = p.court_name
                        if 'caseNo' in lawsuit_fields:
                            lawsuit_item['案号'] = p.case_no
                        if 'filingDate' in lawsuit_fields:
                            lawsuit_item['立案日期'] = p.filing_date.isoformat() if p.filing_date else ''
                        if 'updateTime' in lawsuit_fields:
                            lawsuit_item['更新时间'] = p.updated_at.strftime('%Y-%m-%d %H:%M') if p.updated_at else ''
                        lawsuit_data[case_id].append(lawsuit_item)
        
        if file_format == 'json':
            json_data = []
            for case in cases:
                case_dict = {}
                for field in selected_fields:
                    if field in field_mapping:
                        label, attr = field_mapping[field]
                        value = getattr(case, attr, '')
                        if attr == 'case_status':
                            value = status_map.get(value, value)
                        elif attr in ['debt_amount', 'debt_principal', 'debt_interest', 'debt_penalty']:
                            value = float(value) if value else 0
                        elif attr in ['created_at', 'last_follow_time', 'assign_time']:
                            value = value.strftime('%Y-%m-%d %H:%M:%S') if value else ''
                        case_dict[label] = value
                
                if include_follow:
                    case_dict['跟进记录'] = follow_data.get(case.id, [])
                if include_repayment:
                    case_dict['还款记录'] = repayment_data.get(case.id, [])
                if include_lawsuit:
                    case_dict['起诉进度'] = lawsuit_data.get(case.id, [])
                
                json_data.append(case_dict)
            
            output = BytesIO()
            output.write(json.dumps(json_data, ensure_ascii=False, indent=2).encode('utf-8'))
            output.seek(0)
            
            return send_file(
                output,
                mimetype='application/json',
                as_attachment=True,
                download_name=f'案件导出_{datetime.now().strftime("%Y%m%d%H%M%S")}.json'
            )
        else:
            data = []
            for case in cases:
                row = {}
                for field in selected_fields:
                    if field in field_mapping:
                        label, attr = field_mapping[field]
                        value = getattr(case, attr, '')
                        if attr == 'case_status':
                            value = status_map.get(value, value)
                        elif attr in ['debt_amount', 'debt_principal', 'debt_interest', 'debt_penalty']:
                            value = float(value) if value else 0
                        elif attr in ['created_at', 'last_follow_time', 'assign_time']:
                            value = value.strftime('%Y-%m-%d %H:%M:%S') if value else ''
                        row[label] = value
                
                if include_follow:
                    follows = follow_data.get(case.id, [])
                    for i, f in enumerate(follows[:5]):
                        for k, v in f.items():
                            row[f'跟进{i+1}_{k}'] = v
                    if len(follows) > 5:
                        row['跟进记录数'] = len(follows)
                
                if include_repayment:
                    repayments = repayment_data.get(case.id, [])
                    for i, r in enumerate(repayments[:5]):
                        for k, v in r.items():
                            row[f'还款{i+1}_{k}'] = v
                    if len(repayments) > 5:
                        row['还款记录数'] = len(repayments)
                
                if include_lawsuit:
                    lawsuits = lawsuit_data.get(case.id, [])
                    for i, l in enumerate(lawsuits[:5]):
                        for k, v in l.items():
                            row[f'起诉{i+1}_{k}'] = v
                    if len(lawsuits) > 5:
                        row['起诉进度数'] = len(lawsuits)
                
                data.append(row)
            
            df = pd.DataFrame(data)
            
            output = BytesIO()
            engine = 'openpyxl' if file_format == 'xlsx' else 'xlwt'
            ext = 'xlsx' if file_format == 'xlsx' else 'xls'
            
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='案件列表')
            
            output.seek(0)
            
            return send_file(
                output,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=f'案件导出_{datetime.now().strftime("%Y%m%d%H%M%S")}.{ext}'
            )
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


# ==================== 联系人管理 ====================

@bp.route('/<int:case_id>/contacts', methods=['GET'])
@token_required
def get_contacts(case_id):
    """获取案件联系人列表"""
    try:
        contacts = db_session.query(CaseContact).filter(
            CaseContact.case_id == case_id
        ).order_by(CaseContact.is_primary.desc(), CaseContact.created_at.desc()).all()
        return {'code': 0, 'data': [c.to_dict() for c in contacts]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/contacts', methods=['POST'])
@token_required
def add_contact(case_id):
    """新增联系人"""
    try:
        data = request.get_json()
        
        contact_name = str(data.get('contactName', '') or '').strip()
        contact_phone = str(data.get('contactPhone', '') or '').strip()
        
        if not contact_name:
            return {'code': 400, 'message': '联系人姓名不能为空'}
        
        if not contact_phone:
            return {'code': 400, 'message': '联系人手机号不能为空'}
        
        if len(contact_phone) != 11 or not contact_phone.isdigit() or not contact_phone.startswith('1'):
            return {'code': 400, 'message': '手机号必须为11位数字且以1开头'}
        
        contact = CaseContact(
            id=generate_distributed_id(),
            case_id=case_id,
            contact_name=contact_name,
            contact_relation=data.get('contactRelation', ''),
            contact_phone=contact_phone,
            contact_address=data.get('contactAddress', ''),
            is_primary=data.get('isPrimary', 0),
            remark=data.get('remark', ''),
            created_at=datetime.now()
        )
        
        if contact.is_primary == 1:
            db_session.query(CaseContact).filter(
                CaseContact.case_id == case_id,
                CaseContact.is_primary == 1
            ).update({'is_primary': 0})
        
        db_session.add(contact)
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': {'id': contact.id}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/contacts/<int:contact_id>', methods=['PUT'])
@token_required
def update_contact(case_id, contact_id):
    """更新联系人"""
    try:
        contact = db_session.query(CaseContact).filter(
            CaseContact.id == contact_id,
            CaseContact.case_id == case_id
        ).first()
        
        if not contact:
            return {'code': 404, 'message': '联系人不存在'}
        
        data = request.get_json()
        
        contact_name = str(data.get('contactName', '') or '').strip()
        contact_phone = str(data.get('contactPhone', '') or '').strip()
        
        if not contact_name:
            return {'code': 400, 'message': '联系人姓名不能为空'}
        
        if not contact_phone:
            return {'code': 400, 'message': '联系人手机号不能为空'}
        
        if len(contact_phone) != 11 or not contact_phone.isdigit() or not contact_phone.startswith('1'):
            return {'code': 400, 'message': '手机号必须为11位数字且以1开头'}
        
        if data.get('isPrimary') == 1:
            db_session.query(CaseContact).filter(
                CaseContact.case_id == case_id,
                CaseContact.is_primary == 1
            ).update({'is_primary': 0})
        
        contact.contact_name = contact_name
        contact.contact_relation = data.get('contactRelation', contact.contact_relation)
        contact.contact_phone = contact_phone
        contact.contact_address = data.get('contactAddress', contact.contact_address)
        contact.is_primary = data.get('isPrimary', contact.is_primary)
        contact.remark = data.get('remark', contact.remark)
        contact.updated_at = datetime.now()
        
        db_session.commit()
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/contacts/<int:contact_id>', methods=['DELETE'])
@token_required
def delete_contact(case_id, contact_id):
    """删除联系人"""
    try:
        contact = db_session.query(CaseContact).filter(
            CaseContact.id == contact_id,
            CaseContact.case_id == case_id
        ).first()
        
        if not contact:
            return {'code': 404, 'message': '联系人不存在'}
        
        db_session.delete(contact)
        db_session.commit()
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 地址管理 ====================

@bp.route('/<int:case_id>/addresses', methods=['GET'])
@token_required
def get_addresses(case_id):
    """获取案件地址列表"""
    try:
        addresses = db_session.query(CaseAddress).filter(
            CaseAddress.case_id == case_id
        ).order_by(CaseAddress.is_valid.desc(), CaseAddress.created_at.desc()).all()
        return {'code': 0, 'data': [a.to_dict() for a in addresses]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/addresses', methods=['POST'])
@token_required
def add_address(case_id):
    """新增地址"""
    try:
        data = request.get_json()
        
        address = CaseAddress(
            id=generate_distributed_id(),
            case_id=case_id,
            address_type=data.get('addressType', ''),
            address=data.get('address', ''),
            province=data.get('province', ''),
            city=data.get('city', ''),
            district=data.get('district', ''),
            is_valid=data.get('isValid', 1),
            remark=data.get('remark', ''),
            created_at=datetime.now()
        )
        
        db_session.add(address)
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': {'id': address.id}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/addresses/<int:address_id>', methods=['PUT'])
@token_required
def update_address(case_id, address_id):
    """更新地址"""
    try:
        address = db_session.query(CaseAddress).filter(
            CaseAddress.id == address_id,
            CaseAddress.case_id == case_id
        ).first()
        
        if not address:
            return {'code': 404, 'message': '地址不存在'}
        
        data = request.get_json()
        
        address.address_type = data.get('addressType', address.address_type)
        address.address = data.get('address', address.address)
        address.province = data.get('province', address.province)
        address.city = data.get('city', address.city)
        address.district = data.get('district', address.district)
        address.is_valid = data.get('isValid', address.is_valid)
        address.remark = data.get('remark', address.remark)
        address.updated_at = datetime.now()
        
        db_session.commit()
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/addresses/<int:address_id>', methods=['DELETE'])
@token_required
def delete_address(case_id, address_id):
    """删除地址"""
    try:
        address = db_session.query(CaseAddress).filter(
            CaseAddress.id == address_id,
            CaseAddress.case_id == case_id
        ).first()
        
        if not address:
            return {'code': 404, 'message': '地址不存在'}
        
        db_session.delete(address)
        db_session.commit()
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 案件日志 ====================

@bp.route('/<int:case_id>/logs', methods=['GET'])
@token_required
def get_logs(case_id):
    """获取案件日志列表"""
    try:
        logs = db_session.query(CaseLog).filter(
            CaseLog.case_id == case_id
        ).order_by(CaseLog.created_at.desc()).limit(100).all()
        return {'code': 0, 'data': [l.to_dict() for l in logs]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/logs', methods=['POST'])
@token_required
def add_log(case_id):
    """新增案件日志"""
    try:
        data = request.get_json()
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        log = CaseLog(
            id=generate_distributed_id(),
            case_id=case_id,
            log_type=data.get('logType', ''),
            log_content=data.get('logContent', ''),
            operator_id=g.current_user_id,
            operator_name=user.real_name if user else '',
            created_at=datetime.now()
        )
        
        db_session.add(log)
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': {'id': log.id}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 官费明细 ====================

@bp.route('/<int:case_id>/official-fees', methods=['GET'])
@token_required
def get_official_fees(case_id):
    """获取官费明细列表"""
    try:
        from app.models.case import CaseOfficialFee
        fees = db_session.query(CaseOfficialFee).filter(
            CaseOfficialFee.case_id == case_id
        ).order_by(CaseOfficialFee.created_at.desc()).all()
        
        total_amount = sum(float(f.fee_amount or 0) for f in fees if f.status == 'paid')
        
        return {
            'code': 0,
            'data': [f.to_dict() for f in fees],
            'totalAmount': total_amount
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/official-fees', methods=['POST'])
@token_required
def add_official_fee(case_id):
    """新增官费明细"""
    try:
        from app.models.case import CaseOfficialFee
        data = request.get_json()
        
        fee = CaseOfficialFee(
            case_id=case_id,
            fee_type=data.get('feeType', ''),
            fee_amount=data.get('feeAmount', 0),
            apply_date=datetime.strptime(data['applyDate'], '%Y-%m-%d').date() if data.get('applyDate') else None,
            pay_date=datetime.strptime(data['payDate'], '%Y-%m-%d').date() if data.get('payDate') else None,
            status=data.get('status', 'applied'),
            remark=data.get('remark', ''),
            created_at=datetime.now()
        )
        
        db_session.add(fee)
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': {'id': fee.id}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/official-fees/<int:fee_id>', methods=['PUT'])
@token_required
def update_official_fee(case_id, fee_id):
    """更新官费明细"""
    try:
        from app.models.case import CaseOfficialFee
        fee = db_session.query(CaseOfficialFee).filter(
            CaseOfficialFee.id == fee_id,
            CaseOfficialFee.case_id == case_id
        ).first()
        
        if not fee:
            return {'code': 404, 'message': '记录不存在'}
        
        data = request.get_json()
        
        fee.fee_type = data.get('feeType', fee.fee_type)
        fee.fee_amount = data.get('feeAmount', fee.fee_amount)
        fee.apply_date = datetime.strptime(data['applyDate'], '%Y-%m-%d').date() if data.get('applyDate') else fee.apply_date
        fee.pay_date = datetime.strptime(data['payDate'], '%Y-%m-%d').date() if data.get('payDate') else fee.pay_date
        fee.status = data.get('status', fee.status)
        fee.remark = data.get('remark', fee.remark)
        fee.updated_at = datetime.now()
        
        db_session.commit()
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/official-fees/<int:fee_id>', methods=['DELETE'])
@token_required
def delete_official_fee(case_id, fee_id):
    """删除官费明细"""
    try:
        from app.models.case import CaseOfficialFee
        fee = db_session.query(CaseOfficialFee).filter(
            CaseOfficialFee.id == fee_id,
            CaseOfficialFee.case_id == case_id
        ).first()
        
        if not fee:
            return {'code': 404, 'message': '记录不存在'}
        
        db_session.delete(fee)
        db_session.commit()
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/follow', methods=['POST'])
@token_required
def add_follow(case_id):
    """新增跟进记录"""
    try:
        data = request.get_json()
        
        case = db_session.query(CasePool).get(case_id)
        if not case or case.del_flag == 1:
            return {'code': 404, 'message': '案件不存在'}
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        record = CollectionRecord(
            id=generate_distributed_id(),
            case_id=case_id,
            case_no=case.case_no,
            debtor_name=case.debtor_name,
            debtor_phone=case.debtor_phone,
            follow_type=data.get('followType', ''),
            follow_category=data.get('followCategory', ''),
            follow_result=data.get('followResult', ''),
            contact_name=data.get('contactName', ''),
            contact_relation=data.get('contactRelation', ''),
            contact_phone=data.get('contactPhone', ''),
            call_duration=data.get('callDuration', 0),
            call_status=data.get('callStatus', 0),
            promise_amount=data.get('promiseAmount', 0),
            promise_date=datetime.strptime(data.get('promiseDate'), '%Y-%m-%d').date() if data.get('promiseDate') else None,
            follow_content=data.get('followContent', ''),
            next_follow_time=datetime.strptime(data.get('nextFollowTime'), '%Y-%m-%d %H:%M:%S') if data.get('nextFollowTime') else None,
            location=data.get('location', ''),
            visit_photos=data.get('visitPhotos'),
            handler_id=g.current_user_id,
            handler_name=user.real_name if user else '',
            created_at=datetime.now()
        )
        
        db_session.add(record)
        
        case.last_follow_time = datetime.now()
        case.total_call = (case.total_call or 0) + (1 if data.get('followType') == '电话' else 0)
        case.total_visit = (case.total_visit or 0) + (1 if data.get('followType') == '外访' else 0)
        
        log = CaseLog(
            id=generate_distributed_id(),
            case_id=case_id,
            log_type='跟进记录',
            log_content=f"{data.get('followType', '')} - {data.get('followResult', '')}: {data.get('followContent', '')}",
            operator_id=g.current_user_id,
            operator_name=user.real_name if user else '',
            created_at=datetime.now()
        )
        db_session.add(log)
        
        db_session.commit()
        
        return {'code': 0, 'message': '跟进记录添加成功', 'data': {'id': record.id}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/payment', methods=['POST'])
@token_required
def add_payment(case_id):
    """新增还款登记"""
    try:
        data = request.get_json()
        
        case = db_session.query(CasePool).get(case_id)
        if not case or case.del_flag == 1:
            return {'code': 404, 'message': '案件不存在'}
        
        from app.models.system import SysUser, SysUserRole
        user = db_session.query(SysUser).get(g.current_user_id)
        
        from decimal import Decimal
        import uuid
        payment_no = f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
        
        payment = PaymentRecord(
            id=generate_distributed_id(),
            payment_no=payment_no,
            case_id=case_id,
            case_no=case.case_no,
            payment_amount=Decimal(str(data.get('amount', 0))),
            principal_amount=Decimal(str(data.get('principalAmount', 0))),
            interest_amount=Decimal(str(data.get('interestAmount', 0))),
            penalty_amount=Decimal(str(data.get('penaltyAmount', 0))),
            lawsuit_fee=Decimal(str(data.get('lawsuitFee', 0))),
            payment_type=data.get('paymentType', ''),
            payment_method=data.get('paymentMethod', ''),
            payment_date=datetime.strptime(data.get('paymentDate'), '%Y-%m-%d').date() if data.get('paymentDate') else datetime.now().date(),
            payment_voucher=data.get('paymentVoucher', ''),
            verify_status=0,
            remark=data.get('remark', ''),
            collector_id=g.current_user_id,
            collector_name=user.real_name if user else '',
            is_settled=data.get('isSettled', 0),
            commission_user_id=data.get('commissionUserId'),
            commission_user_name=data.get('commissionUserName', ''),
            created_at=datetime.now()
        )
        
        db_session.add(payment)
        db_session.flush()
        
        log = CaseLog(
            id=generate_distributed_id(),
            case_id=case_id,
            log_type='还款登记',
            log_content=f"还款类型: {data.get('paymentType', '')}, 还款金额: {data.get('amount', 0)}元, 方式: {data.get('paymentMethod', '')}",
            operator_id=g.current_user_id,
            operator_name=user.real_name if user else '',
            created_at=datetime.now()
        )
        db_session.add(log)
        
        finance_users = db_session.query(SysUser).join(
            SysUserRole, SysUser.id == SysUserRole.user_id
        ).filter(
            SysUserRole.role_id.in_([8, 9]),
            SysUser.del_flag == 0
        ).all()
        
        if finance_users:
            from app.models.workflow import Notification
            for finance_user in finance_users:
                notify = Notification(
                    id=generate_distributed_id(),
                    title=f'还款待确认：{payment_no}',
                    content=f'案件编号：{case.case_no}，客户：{case.debtor_name}，还款金额：{data.get("amount", 0)}元，还款类型：{data.get("paymentType", "")}，请确认还款有效性。',
                    notification_type='payment',
                    priority=1,
                    sender_id=g.current_user_id,
                    sender_name=user.real_name if user else '',
                    receiver_id=finance_user.id,
                    extra_data=json.dumps({
                        'payment_id': payment.id,
                        'payment_no': payment_no,
                        'case_id': case_id,
                        'case_no': case.case_no
                    })
                )
                db_session.add(notify)
        
        db_session.commit()
        
        return {'code': 0, 'message': '还款登记成功，已通知财务人员', 'data': {'id': payment.id}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/payments', methods=['GET'])
@token_required
def get_payments(case_id):
    """获取历史还款记录"""
    try:
        case = db_session.query(CasePool).get(case_id)
        if not case or case.del_flag == 1:
            return {'code': 404, 'message': '案件不存在'}
        
        payments = db_session.query(PaymentRecord).filter(
            PaymentRecord.case_id == case_id
        ).order_by(PaymentRecord.payment_date.desc()).all()
        
        return {'code': 0, 'message': 'success', 'data': [p.to_dict() for p in payments]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/payment/<payment_id>/verify', methods=['POST'])
@token_required
def verify_payment(payment_id):
    """确认还款（财务确认）"""
    try:
        data = request.get_json()
        
        payment = db_session.query(PaymentRecord).get(int(payment_id))
        if not payment:
            return {'code': 404, 'message': '还款记录不存在'}
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        payment.verify_status = 1
        payment.verify_time = datetime.now()
        payment.verify_user_id = g.current_user_id
        payment.verify_user_name = user.real_name if user else ''
        payment.verify_remark = data.get('remark', '')
        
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
        
        return {'code': 0, 'message': '还款确认成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/payment/<payment_id>/commission', methods=['POST'])
@token_required
def set_payment_commission(payment_id):
    """设置还款提成分配"""
    try:
        data = request.get_json()
        commission_list = data.get('commissionList', [])
        
        if not commission_list:
            return {'code': 400, 'message': '提成分配列表不能为空'}
        
        payment = db_session.query(PaymentRecord).get(int(payment_id))
        if not payment:
            return {'code': 404, 'message': '还款记录不存在'}
        
        if payment.verify_status != 1:
            return {'code': 400, 'message': '还款尚未确认，无法分配提成'}
        
        from app.models.system import SysUser
        from app.models.case import CommissionRecord
        import uuid
        
        user = db_session.query(SysUser).get(g.current_user_id)
        created_commissions = []
        
        for item in commission_list:
            user_id = item.get('userId')
            commission_rate = float(item.get('commissionRate', 0))
            
            if not user_id or commission_rate <= 0:
                continue
            
            commission_user = db_session.query(SysUser).get(user_id)
            if not commission_user:
                continue
            
            commission_amount = float(payment.payment_amount) * commission_rate / 100
            
            commission_no = f"CM{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
            
            commission = CommissionRecord(
                id=generate_distributed_id(),
                commission_no=commission_no,
                user_id=user_id,
                user_name=commission_user.real_name,
                payment_id=payment_id,
                payment_no=payment.payment_no,
                case_id=payment.case_id,
                case_no=payment.case_no,
                payment_amount=payment.payment_amount,
                commission_rate=commission_rate,
                commission_amount=commission_amount,
                commission_type='催收提成',
                confirm_status=0,
                salary_month=datetime.now().strftime('%Y-%m'),
                remark=item.get('remark', ''),
                created_at=datetime.now()
            )
            db_session.add(commission)
            created_commissions.append({
                'userId': user_id,
                'userName': commission_user.real_name,
                'commissionRate': commission_rate,
                'commissionAmount': commission_amount
            })
        
        log = CaseLog(
            id=generate_distributed_id(),
            case_id=payment.case_id,
            log_type='提成分配',
            log_content=f'还款单号：{payment.payment_no}，已分配提成给 {len(created_commissions)} 人',
            operator_id=g.current_user_id,
            operator_name=user.real_name if user else '',
            created_at=datetime.now()
        )
        db_session.add(log)
        
        db_session.commit()
        
        return {'code': 0, 'message': '提成分配成功', 'data': created_commissions}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/payment/<payment_id>/commissions', methods=['GET'])
@token_required
def get_payment_commissions(payment_id):
    """获取还款的提成分配列表"""
    try:
        from app.models.case import CommissionRecord
        
        commissions = db_session.query(CommissionRecord).filter(
            CommissionRecord.payment_id == int(payment_id)
        ).all()
        
        return {'code': 0, 'message': 'success', 'data': [c.to_dict() for c in commissions]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/customer/list', methods=['GET'])
@token_required
def get_customer_list():
    """获取客户列表"""
    try:
        from app.models.case import DebtorMaster
        from sqlalchemy import or_
        
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        keyword = request.args.get('keyword', '')
        
        query = db_session.query(DebtorMaster)
        
        if keyword:
            query = query.filter(
                or_(
                    DebtorMaster.debtor_name.like(f'%{keyword}%'),
                    DebtorMaster.debtor_id_card.like(f'%{keyword}%'),
                    DebtorMaster.phones.like(f'%{keyword}%')
                )
            )
        
        total = query.count()
        items = query.order_by(DebtorMaster.id.desc()).offset((page - 1) * per_page).limit(per_page).all()
        
        customer_list = []
        for item in items:
            phone = ''
            if item.phones and len(item.phones) > 0:
                phone = item.phones[0] if isinstance(item.phones[0], str) else item.phones[0].get('phone', '')
            
            customer_list.append({
                'id': item.id,
                'customerName': item.debtor_name,
                'idCard': item.debtor_id_card,
                'phone': phone
            })
        
        return {
            'code': 0,
            'data': {
                'list': customer_list,
                'total': total,
                'page': page,
                'perPage': per_page
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:case_id>/settle', methods=['POST'])
@token_required
def settle_case(case_id):
    """结清案件"""
    try:
        case = db_session.query(CasePool).get(case_id)
        if not case or case.del_flag == 1:
            return {'code': 404, 'message': '案件不存在'}
        
        if case.case_status == 2:
            return {'code': 400, 'message': '案件已结清'}
        
        from app.models.system import SysUser
        user = db_session.query(SysUser).get(g.current_user_id)
        
        data = request.get_json() or {}
        settle_remark = data.get('remark', '')
        
        case.case_status = 2
        case.finish_time = datetime.now()
        
        log = CaseLog(
            id=generate_distributed_id(),
            case_id=case_id,
            log_type='案件结清',
            log_content=f'案件已结清。备注: {settle_remark}' if settle_remark else '案件已结清',
            operator_id=g.current_user_id,
            operator_name=user.real_name if user else '',
            created_at=datetime.now()
        )
        db_session.add(log)
        
        db_session.commit()
        
        return {'code': 0, 'message': '案件结清成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/import-config', methods=['GET'])
@token_required
def get_import_configs():
    """获取导入映射配置列表"""
    try:
        configs = db_session.execute(
            text("SELECT id, name, mapping, remark, created_at FROM import_mapping_config WHERE user_id = :user_id ORDER BY created_at DESC"),
            {'user_id': g.current_user_id}
        ).fetchall()
        
        result = []
        for config in configs:
            mapping_data = config[2] if isinstance(config[2], dict) else json.loads(config[2]) if config[2] else {}
            result.append({
                'id': config[0],
                'name': config[1],
                'mapping': mapping_data,
                'remark': config[3] or '',
                'createdAt': config[4].isoformat() if config[4] else None
            })
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/import-config', methods=['POST'])
@token_required
def save_import_config():
    """保存导入映射配置"""
    try:
        data = request.get_json()
        name = data.get('name')
        mapping = data.get('mapping', {})
        remark = data.get('remark', '')
        
        if not name:
            return {'code': 400, 'message': '请输入配置名称'}
        
        db_session.execute(
            text("INSERT INTO import_mapping_config (name, mapping, remark, user_id, created_at) VALUES (:name, :mapping, :remark, :user_id, NOW())"),
            {'name': name, 'mapping': json.dumps(mapping), 'remark': remark, 'user_id': g.current_user_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '保存成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/import-config/<int:config_id>', methods=['DELETE'])
@token_required
def delete_import_config(config_id):
    """删除导入映射配置"""
    try:
        db_session.execute(
            text("DELETE FROM import_mapping_config WHERE id = :id AND user_id = :user_id"),
            {'id': config_id, 'user_id': g.current_user_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/no-rule', methods=['GET'])
@token_required
def get_no_rules():
    """获取案件编号规则列表"""
    try:
        project_id = request.args.get('project_id')
        
        sql = "SELECT id, rule_name, rule_code, project_id, prefix, date_format, seq_length, start_seq, current_seq, reset_cycle, sep_char, description, is_default, status FROM case_no_rule WHERE status = 1"
        params = {}
        
        if project_id:
            sql += " AND (project_id IS NULL OR project_id = :project_id)"
            params['project_id'] = int(project_id)
        
        sql += " ORDER BY is_default DESC, created_at DESC"
        
        rules = db_session.execute(text(sql), params).fetchall()
        
        result = []
        for rule in rules:
            result.append({
                'id': rule[0],
                'ruleName': rule[1],
                'ruleCode': rule[2],
                'projectId': rule[3],
                'prefix': rule[4] or '',
                'dateFormat': rule[5] or '',
                'seqLength': rule[6],
                'startSeq': rule[7],
                'currentSeq': rule[8],
                'resetCycle': rule[9] or 'none',
                'sepChar': rule[10] or '',
                'description': rule[11] or '',
                'isDefault': rule[12] == 1,
                'status': rule[13]
            })
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/no-rule', methods=['POST'])
@token_required
def create_no_rule():
    """创建案件编号规则"""
    try:
        data = request.get_json()
        
        rule_name = data.get('ruleName')
        rule_code = data.get('ruleCode')
        project_id = data.get('projectId')
        prefix = data.get('prefix', '')
        date_format = data.get('dateFormat', '')
        seq_length = data.get('seqLength', 4)
        start_seq = data.get('startSeq', 1)
        reset_cycle = data.get('resetCycle', 'none')
        sep_char = data.get('sepChar', '')
        description = data.get('description', '')
        is_default = 1 if data.get('isDefault') else 0
        
        if not rule_name or not rule_code:
            return {'code': 400, 'message': '规则名称和编码不能为空'}
        
        if is_default:
            db_session.execute(
                text("UPDATE case_no_rule SET is_default = 0 WHERE project_id <=> :project_id"),
                {'project_id': project_id}
            )
        
        db_session.execute(
            text("""
                INSERT INTO case_no_rule (rule_name, rule_code, project_id, prefix, date_format, seq_length, start_seq, current_seq, reset_cycle, sep_char, description, is_default, status, created_by)
                VALUES (:rule_name, :rule_code, :project_id, :prefix, :date_format, :seq_length, :start_seq, 0, :reset_cycle, :sep_char, :description, :is_default, 1, :user_id)
            """),
            {
                'rule_name': rule_name, 'rule_code': rule_code, 'project_id': project_id,
                'prefix': prefix, 'date_format': date_format, 'seq_length': seq_length,
                'start_seq': start_seq, 'reset_cycle': reset_cycle, 'sep_char': sep_char,
                'description': description, 'is_default': is_default, 'user_id': g.current_user_id
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/no-rule/<int:rule_id>', methods=['PUT'])
@token_required
def update_no_rule(rule_id):
    """更新案件编号规则"""
    try:
        data = request.get_json()
        
        rule_name = data.get('ruleName')
        prefix = data.get('prefix', '')
        date_format = data.get('dateFormat', '')
        seq_length = data.get('seqLength', 4)
        start_seq = data.get('startSeq', 1)
        reset_cycle = data.get('resetCycle', 'none')
        sep_char = data.get('sepChar', '')
        description = data.get('description', '')
        is_default = 1 if data.get('isDefault') else 0
        status = 1 if data.get('status', True) else 0
        
        if is_default:
            rule_info = db_session.execute(
                text("SELECT project_id FROM case_no_rule WHERE id = :id"),
                {'id': rule_id}
            ).fetchone()
            
            if rule_info:
                db_session.execute(
                    text("UPDATE case_no_rule SET is_default = 0 WHERE project_id <=> :project_id"),
                    {'project_id': rule_info[0]}
                )
        
        db_session.execute(
            text("""
                UPDATE case_no_rule 
                SET rule_name = :rule_name, prefix = :prefix, date_format = :date_format,
                    seq_length = :seq_length, start_seq = :start_seq, reset_cycle = :reset_cycle,
                    sep_char = :sep_char, description = :description, is_default = :is_default, status = :status
                WHERE id = :id
            """),
            {
                'rule_name': rule_name, 'prefix': prefix, 'date_format': date_format,
                'seq_length': seq_length, 'start_seq': start_seq, 'reset_cycle': reset_cycle,
                'sep_char': sep_char, 'description': description, 'is_default': is_default,
                'status': status, 'id': rule_id
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/no-rule/<int:rule_id>', methods=['DELETE'])
@token_required
def delete_no_rule(rule_id):
    """删除案件编号规则"""
    try:
        db_session.execute(
            text("UPDATE case_no_rule SET status = 0 WHERE id = :id"),
            {'id': rule_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/no-rule/generate', methods=['POST'])
@token_required
def generate_case_no():
    """根据规则生成案件编号"""
    try:
        data = request.get_json()
        rule_id = data.get('ruleId')
        count = data.get('count', 1)
        
        if not rule_id:
            return {'code': 400, 'message': '请选择编号规则'}
        
        rule = db_session.execute(
            text("SELECT id, prefix, date_format, seq_length, start_seq, current_seq, reset_cycle, sep_char FROM case_no_rule WHERE id = :id AND status = 1"),
            {'id': rule_id}
        ).fetchone()
        
        if not rule:
            return {'code': 400, 'message': '编号规则不存在'}
        
        prefix = rule[1] or ''
        date_format = rule[2] or ''
        seq_length = rule[3]
        start_seq = rule[4]
        current_seq = rule[5]
        reset_cycle = rule[6] or 'none'
        sep_char = rule[7] or ''
        
        now = datetime.now()
        date_str = ''
        if date_format:
            date_str = now.strftime(date_format.replace('YYYY', '%Y').replace('MM', '%m').replace('DD', '%d'))
        
        need_reset = False
        if reset_cycle == 'daily':
            last_date = db_session.execute(
                text("SELECT DATE(updated_at) FROM case_no_rule WHERE id = :id"),
                {'id': rule_id}
            ).fetchone()
            if last_date and last_date[0] and last_date[0] < now.date():
                need_reset = True
        elif reset_cycle == 'monthly':
            last_date = db_session.execute(
                text("SELECT DATE(updated_at) FROM case_no_rule WHERE id = :id"),
                {'id': rule_id}
            ).fetchone()
            if last_date and last_date[0] and (last_date[0].year < now.year or last_date[0].month < now.month):
                need_reset = True
        elif reset_cycle == 'yearly':
            last_date = db_session.execute(
                text("SELECT DATE(updated_at) FROM case_no_rule WHERE id = :id"),
                {'id': rule_id}
            ).fetchone()
            if last_date and last_date[0] and last_date[0].year < now.year:
                need_reset = True
        
        if need_reset or current_seq == 0:
            current_seq = start_seq
        else:
            current_seq = current_seq + 1
        
        case_nos = []
        for i in range(count):
            seq_str = str(current_seq + i).zfill(seq_length)
            
            parts = [prefix] if prefix else []
            if date_str:
                parts.append(date_str)
            parts.append(seq_str)
            
            case_no = sep_char.join(parts) if sep_char else ''.join(parts)
            case_nos.append(case_no)
        
        new_current_seq = current_seq + count - 1
        db_session.execute(
            text("UPDATE case_no_rule SET current_seq = :current_seq WHERE id = :id"),
            {'current_seq': new_current_seq, 'id': rule_id}
        )
        db_session.commit()
        
        return {'code': 0, 'data': {'caseNos': case_nos, 'firstNo': case_nos[0] if case_nos else ''}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/no-rule/preview', methods=['POST'])
@token_required
def preview_case_no():
    """预览案件编号格式"""
    try:
        data = request.get_json()
        
        prefix = data.get('prefix', '')
        date_format = data.get('dateFormat', '')
        seq_length = data.get('seqLength', 4)
        start_seq = data.get('startSeq', 1)
        sep_char = data.get('sepChar', '')
        
        now = datetime.now()
        date_str = ''
        if date_format:
            date_str = now.strftime(date_format.replace('YYYY', '%Y').replace('MM', '%m').replace('DD', '%d'))
        
        seq_str = str(start_seq).zfill(seq_length)
        
        parts = [prefix] if prefix else []
        if date_str:
            parts.append(date_str)
        parts.append(seq_str)
        
        case_no = sep_char.join(parts) if sep_char else ''.join(parts)
        
        examples = []
        for i in range(3):
            seq = str(start_seq + i).zfill(seq_length)
            parts = [prefix] if prefix else []
            if date_str:
                parts.append(date_str)
            parts.append(seq)
            example = sep_char.join(parts) if sep_char else ''.join(parts)
            examples.append(example)
        
        return {'code': 0, 'data': {'preview': case_no, 'examples': examples}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/no-rule/check-unique', methods=['POST'])
@token_required
def check_case_no_unique():
    """检查案件编号唯一性"""
    try:
        data = request.get_json()
        case_nos = data.get('caseNos', [])
        
        if not case_nos:
            return {'code': 0, 'data': {'unique': True, 'duplicates': []}}
        
        placeholders = ','.join([f':no_{i}' for i in range(len(case_nos))])
        params = {f'no_{i}': no for i, no in enumerate(case_nos)}
        
        existing = db_session.execute(
            text(f"SELECT case_no FROM case_pool WHERE case_no IN ({placeholders}) AND del_flag = 0"),
            params
        ).fetchall()
        
        duplicates = [row[0] for row in existing]
        
        return {'code': 0, 'data': {'unique': len(duplicates) == 0, 'duplicates': duplicates}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/import-progress/<task_id>', methods=['GET'])
@token_required
def get_import_progress(task_id):
    """获取导入进度"""
    try:
        result = db_session.execute(
            text("SELECT total, current, insert_count, update_count, fail, status, message FROM import_progress WHERE task_id = :task_id"),
            {'task_id': task_id}
        ).fetchone()
        
        if not result:
            return {'code': 404, 'message': '任务不存在'}
        
        return {
            'code': 0,
            'data': {
                'total': result[0] or 0,
                'current': result[1] or 0,
                'insert_count': result[2] or 0,
                'update_count': result[3] or 0,
                'fail': result[4] or 0,
                'status': result[5] or 'processing',
                'message': result[6] or '',
                'percent': int((result[1] or 0) / (result[0] or 1) * 100) if result[0] else 0
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/import-error', methods=['GET'])
@token_required
def download_import_error():
    """下载导入错误数据"""
    try:
        import pandas as pd
        from io import BytesIO
        from flask import send_file, Response
        
        project_id = request.args.get('project_id')
        
        query = db_session.query(ImportLog)
        if project_id:
            try:
                query = query.filter(ImportLog.project_id == int(project_id))
            except (ValueError, TypeError):
                pass
        
        import_log = query.filter(ImportLog.error_data.isnot(None)).order_by(ImportLog.created_at.desc()).first()
        
        if not import_log or not import_log.error_data:
            return jsonify({'code': 400, 'message': '没有错误数据'})
        
        error_data = import_log.error_data
        if isinstance(error_data, str):
            try:
                error_data = json.loads(error_data)
            except json.JSONDecodeError:
                return jsonify({'code': 400, 'message': '错误数据格式异常'})
        
        if not error_data or not isinstance(error_data, list):
            return jsonify({'code': 400, 'message': '没有错误数据'})
        
        if isinstance(error_data[0], dict):
            df = pd.DataFrame(error_data)
            rename_cols = {
                'row': '行号',
                'name': '姓名',
                'phone': '电话',
                'error': '错误原因'
            }
            if 'detail' in df.columns:
                rename_cols['detail'] = '详细信息'
            df = df.rename(columns=rename_cols)
        else:
            if len(error_data) > 0 and len(error_data[0]) >= 4:
                df = pd.DataFrame(error_data, columns=['行号', '姓名', '电话', '错误原因'])
            else:
                df = pd.DataFrame(error_data)
        
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='错误数据')
        
        output.seek(0)
        
        response = Response(
            output.getvalue(),
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={
                'Content-Disposition': f'attachment; filename=import_error_{datetime.now().strftime("%Y%m%d")}.xlsx'
            }
        )
        
        return response
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'code': 400, 'message': str(e)})


@bp.route('/template', methods=['GET'])
@token_required
def download_case_template():
    """下载案件导入模板"""
    try:
        import pandas as pd
        from io import BytesIO
        from flask import send_file
        from openpyxl.styles import Font
        
        columns = [
            '客户姓名', '手机号', '身份证号', '欠款金额', '本金', '利息', 
            '违约金', '逾期天数', '省份', '城市', '家庭地址', '工作单位', '备注'
        ]
        
        sample_data = [
            '张三', '13800138000', '110101199001011234', '10000.00', '8000.00', '1500.00',
            '500.00', '30', '北京市', '北京市', '朝阳区某某街道', '某某公司', '备注信息'
        ]
        
        df = pd.DataFrame([sample_data], columns=columns)
        
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='案件导入模板')
            
            worksheet = writer.sheets['案件导入模板']
            
            for idx, col in enumerate(columns, 1):
                worksheet.cell(row=1, column=idx).font = Font(bold=True)
        
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'案件导入模板_{datetime.now().strftime("%Y%m%d")}.xlsx'
        )
        
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/field-config/preview', methods=['POST'])
@token_required
def preview_field_code():
    """预览字段编码"""
    try:
        data = request.get_json()
        field_name = data.get('fieldName')
        
        if not field_name:
            return {'code': 400, 'message': '字段名称不能为空'}
        
        field_code = generate_field_code(field_name)
        
        return {'code': 0, 'data': {'fieldCode': field_code}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/field-config', methods=['GET'])
@token_required
def get_field_configs():
    """获取导入字段配置列表"""
    try:
        configs = db_session.execute(
            text("SELECT id, field_code, field_name, field_type, is_required, remark, sort_order, status FROM import_field_config WHERE status = 1 ORDER BY sort_order ASC")
        ).fetchall()
        
        result = []
        for config in configs:
            result.append({
                'id': config[0],
                'fieldCode': config[1],
                'fieldName': config[2],
                'fieldType': config[3],
                'isRequired': config[4] == 1,
                'remark': config[5] or '',
                'sortOrder': config[6],
                'status': config[7]
            })
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/field-config', methods=['POST'])
@token_required
def create_field_config():
    """创建导入字段配置"""
    try:
        data = request.get_json()
        
        field_name = data.get('fieldName')
        field_type = data.get('fieldType', 'text')
        is_required = 1 if data.get('isRequired') else 0
        remark = data.get('remark', '')
        sort_order = data.get('sortOrder', 0)
        
        if not field_name:
            return {'code': 400, 'message': '字段名称不能为空'}
        
        field_code = generate_field_code(field_name)
        
        db_session.execute(
            text("INSERT INTO import_field_config (field_code, field_name, field_type, is_required, remark, sort_order, status, created_by) VALUES (:field_code, :field_name, :field_type, :is_required, :remark, :sort_order, 1, :user_id)"),
            {'field_code': field_code, 'field_name': field_name, 'field_type': field_type, 'is_required': is_required, 'remark': remark, 'sort_order': sort_order, 'user_id': g.current_user_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功', 'data': {'fieldCode': field_code}}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/field-config/<int:config_id>', methods=['PUT'])
@token_required
def update_field_config(config_id):
    """更新导入字段配置"""
    try:
        data = request.get_json()
        
        field_name = data.get('fieldName')
        field_type = data.get('fieldType', 'text')
        is_required = 1 if data.get('isRequired') else 0
        remark = data.get('remark', '')
        sort_order = data.get('sortOrder', 0)
        status = 1 if data.get('status', True) else 0
        
        db_session.execute(
            text("UPDATE import_field_config SET field_name = :field_name, field_type = :field_type, is_required = :is_required, remark = :remark, sort_order = :sort_order, status = :status WHERE id = :id"),
            {'field_name': field_name, 'field_type': field_type, 'is_required': is_required, 'remark': remark, 'sort_order': sort_order, 'status': status, 'id': config_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/field-config/<int:config_id>', methods=['DELETE'])
@token_required
def delete_field_config(config_id):
    """删除导入字段配置"""
    try:
        db_session.execute(
            text("UPDATE import_field_config SET status = 0 WHERE id = :id"),
            {'id': config_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 催收员业绩报表 ====================

@bp.route('/performance/report', methods=['GET'])
@token_required
def get_performance_report():
    """获取催收员业绩报表"""
    try:
        from sqlalchemy import func
        from app.models.system import SysUser, SysDept
        
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        dept_id = request.args.get('deptId')
        
        if not start_date:
            from datetime import timedelta
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        
        query = db_session.query(SysUser).filter(
            SysUser.del_flag == 0,
            SysUser.status == 1,
            SysUser.user_type != 2
        )
        
        if dept_id:
            query = query.filter(SysUser.dept_id == dept_id)
        
        users = query.all()
        
        performance_list = []
        for user in users:
            case_count = db_session.query(CasePool).filter(
                CasePool.current_handler_id == user.id,
                CasePool.del_flag == 0
            ).count()
            
            follow_count = db_session.query(CollectionRecord).filter(
                CollectionRecord.handler_id == user.id,
                CollectionRecord.created_at >= start_dt,
                CollectionRecord.created_at < end_dt
            ).count()
            
            payment_amount = db_session.query(func.sum(PaymentRecord.payment_amount)).filter(
                PaymentRecord.collector_id == user.id,
                PaymentRecord.payment_date >= start_dt.date(),
                PaymentRecord.payment_date < end_dt.date()
            ).scalar() or 0
            
            promise_amount = db_session.query(func.sum(CollectionRecord.promise_amount)).filter(
                CollectionRecord.handler_id == user.id,
                CollectionRecord.created_at >= start_dt,
                CollectionRecord.created_at < end_dt
            ).scalar() or 0
            
            settle_count = db_session.query(CasePool).filter(
                CasePool.current_handler_id == user.id,
                CasePool.case_status == 2,
                CasePool.finish_time >= start_dt,
                CasePool.finish_time < end_dt
            ).count()
            
            performance_list.append({
                'userId': user.id,
                'userName': user.real_name,
                'deptName': user.dept_name or '',
                'caseCount': case_count,
                'followCount': follow_count,
                'paymentAmount': float(payment_amount or 0),
                'promiseAmount': float(promise_amount or 0),
                'settleCount': settle_count,
                'avgFollowPerCase': round(follow_count / case_count, 2) if case_count > 0 else 0
            })
        
        performance_list.sort(key=lambda x: x['paymentAmount'], reverse=True)
        
        total_stats = {
            'totalCases': sum(p['caseCount'] for p in performance_list),
            'totalFollows': sum(p['followCount'] for p in performance_list),
            'totalPayment': sum(p['paymentAmount'] for p in performance_list),
            'totalPromise': sum(p['promiseAmount'] for p in performance_list),
            'totalSettle': sum(p['settleCount'] for p in performance_list)
        }
        
        return {
            'code': 0,
            'data': {
                'list': performance_list,
                'total': total_stats
            }
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'code': 400, 'message': str(e)}


@bp.route('/performance/trend', methods=['GET'])
@token_required
def get_performance_trend():
    """获取业绩趋势数据"""
    try:
        from sqlalchemy import func
        from datetime import timedelta
        
        user_id = request.args.get('userId')
        days = int(request.args.get('days', 30))
        
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        trend_data = []
        current_date = start_date
        while current_date <= end_date:
            payment_query = db_session.query(func.sum(PaymentRecord.payment_amount)).filter(
                PaymentRecord.payment_date == current_date
            )
            
            if user_id:
                payment_query = payment_query.filter(PaymentRecord.collector_id == int(user_id))
            
            payment_amount = payment_query.scalar() or 0
            
            follow_query = db_session.query(func.count(CollectionRecord.id)).filter(
                CollectionRecord.created_at >= datetime.combine(current_date, datetime.min.time()),
                CollectionRecord.created_at < datetime.combine(current_date + timedelta(days=1), datetime.min.time())
            )
            
            if user_id:
                follow_query = follow_query.filter(CollectionRecord.handler_id == int(user_id))
            
            follow_count = follow_query.scalar() or 0
            
            trend_data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'paymentAmount': float(payment_amount or 0),
                'followCount': follow_count
            })
            
            current_date += timedelta(days=1)
        
        return {'code': 0, 'data': trend_data}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


# ==================== 跟进模板 ====================

@bp.route('/follow-template', methods=['GET'])
@token_required
def get_follow_templates():
    """获取跟进模板列表"""
    try:
        templates = db_session.execute(
            text("""
                SELECT id, template_name, template_type, template_content, 
                       follow_result, next_action, is_default, use_count, created_at
                FROM follow_template 
                WHERE status = 1 AND (created_by = :user_id OR is_public = 1)
                ORDER BY use_count DESC, created_at DESC
            """),
            {'user_id': g.current_user_id}
        ).fetchall()
        
        result = []
        for t in templates:
            result.append({
                'id': t[0],
                'templateName': t[1],
                'templateType': t[2],
                'templateContent': t[3],
                'followResult': t[4],
                'nextAction': t[5],
                'isDefault': t[6],
                'useCount': t[7],
                'createdAt': t[8].isoformat() if t[8] else None
            })
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/follow-template', methods=['POST'])
@token_required
def create_follow_template():
    """创建跟进模板"""
    try:
        data = request.get_json()
        
        template_name = data.get('templateName')
        template_type = data.get('templateType', '电话')
        template_content = data.get('templateContent', '')
        follow_result = data.get('followResult', '')
        next_action = data.get('nextAction', '')
        is_default = 1 if data.get('isDefault') else 0
        is_public = 1 if data.get('isPublic') else 0
        
        if not template_name:
            return {'code': 400, 'message': '模板名称不能为空'}
        
        if is_default:
            db_session.execute(
                text("UPDATE follow_template SET is_default = 0 WHERE template_type = :type AND created_by = :user_id"),
                {'type': template_type, 'user_id': g.current_user_id}
            )
        
        db_session.execute(
            text("""
                INSERT INTO follow_template (template_name, template_type, template_content, 
                    follow_result, next_action, is_default, is_public, created_by, status, use_count, created_at)
                VALUES (:name, :type, :content, :result, :action, :default, :public, :user_id, 1, 0, NOW())
            """),
            {
                'name': template_name, 'type': template_type, 'content': template_content,
                'result': follow_result, 'action': next_action, 'default': is_default,
                'public': is_public, 'user_id': g.current_user_id
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/follow-template/<int:template_id>', methods=['PUT'])
@token_required
def update_follow_template(template_id):
    """更新跟进模板"""
    try:
        data = request.get_json()
        
        template_name = data.get('templateName')
        template_type = data.get('templateType', '电话')
        template_content = data.get('templateContent', '')
        follow_result = data.get('followResult', '')
        next_action = data.get('nextAction', '')
        is_default = 1 if data.get('isDefault') else 0
        is_public = 1 if data.get('isPublic') else 0
        
        if is_default:
            db_session.execute(
                text("UPDATE follow_template SET is_default = 0 WHERE template_type = :type AND created_by = :user_id"),
                {'type': template_type, 'user_id': g.current_user_id}
            )
        
        db_session.execute(
            text("""
                UPDATE follow_template 
                SET template_name = :name, template_type = :type, template_content = :content,
                    follow_result = :result, next_action = :action, is_default = :default, is_public = :public
                WHERE id = :id
            """),
            {
                'name': template_name, 'type': template_type, 'content': template_content,
                'result': follow_result, 'action': next_action, 'default': is_default,
                'public': is_public, 'id': template_id
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/follow-template/<int:template_id>', methods=['DELETE'])
@token_required
def delete_follow_template(template_id):
    """删除跟进模板"""
    try:
        db_session.execute(
            text("UPDATE follow_template SET status = 0 WHERE id = :id"),
            {'id': template_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 客户画像 ====================

@bp.route('/customer/<int:debtor_id>/profile', methods=['GET'])
@token_required
def get_customer_profile(debtor_id):
    """获取客户画像"""
    try:
        from app.models.case import DebtorMaster
        from sqlalchemy import func
        
        debtor = db_session.query(DebtorMaster).get(debtor_id)
        if not debtor:
            return {'code': 404, 'message': '客户不存在'}
        
        cases = db_session.query(CasePool).filter(
            CasePool.debtor_id == debtor_id,
            CasePool.del_flag == 0
        ).all()
        
        total_cases = len(cases)
        total_debt = sum(float(c.debt_amount or 0) for c in cases)
        
        follow_records = db_session.query(CollectionRecord).filter(
            CollectionRecord.case_id.in_([c.id for c in cases])
        ).count() if cases else 0
        
        promise_count = db_session.query(CollectionRecord).filter(
            CollectionRecord.case_id.in_([c.id for c in cases]),
            CollectionRecord.promise_amount > 0
        ).count() if cases else 0
        
        promise_keep_count = 0
        if cases:
            for case in cases:
                promises = db_session.query(CollectionRecord).filter(
                    CollectionRecord.case_id == case.id,
                    CollectionRecord.promise_amount > 0
                ).all()
                for p in promises:
                    if p.promise_date:
                        payments = db_session.query(PaymentRecord).filter(
                            PaymentRecord.case_id == case.id,
                            PaymentRecord.payment_date <= p.promise_date
                        ).all()
                        if sum(float(pay.payment_amount or 0) for pay in payments) >= float(p.promise_amount or 0):
                            promise_keep_count += 1
        
        promise_keep_rate = round(promise_keep_count / promise_count * 100, 2) if promise_count > 0 else 0
        
        contact_types = {}
        if cases:
            contacts = db_session.query(CaseContact).filter(
                CaseContact.case_id.in_([c.id for c in cases])
            ).all()
            for c in contacts:
                relation = c.contact_relation or '其他'
                contact_types[relation] = contact_types.get(relation, 0) + 1
        
        follow_types = {}
        if cases:
            records = db_session.query(CollectionRecord).filter(
                CollectionRecord.case_id.in_([c.id for c in cases])
            ).all()
            for r in records:
                ftype = r.follow_type or '其他'
                follow_types[ftype] = follow_types.get(ftype, 0) + 1
        
        risk_level = '低'
        if total_cases > 3 or promise_keep_rate < 50:
            risk_level = '高'
        elif total_cases > 1 or promise_keep_rate < 70:
            risk_level = '中'
        
        profile = {
            'debtorId': debtor_id,
            'debtorName': debtor.debtor_name,
            'idCard': debtor.debtor_id_card,
            'phones': debtor.phones or [],
            'addresses': debtor.addresses or [],
            'totalCases': total_cases,
            'totalDebt': total_debt,
            'followCount': follow_records,
            'promiseCount': promise_count,
            'promiseKeepCount': promise_keep_count,
            'promiseKeepRate': promise_keep_rate,
            'contactTypes': contact_types,
            'followTypes': follow_types,
            'riskLevel': risk_level,
            'tags': []
        }
        
        if risk_level == '高':
            profile['tags'].append('高风险')
        if promise_keep_rate >= 80:
            profile['tags'].append('守信客户')
        if total_cases > 2:
            profile['tags'].append('多次欠款')
        if follow_records > 10:
            profile['tags'].append('频繁跟进')
        
        return {'code': 0, 'data': profile}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'code': 400, 'message': str(e)}


@bp.route('/customer/<int:debtor_id>/tags', methods=['POST'])
@token_required
def update_customer_tags(debtor_id):
    """更新客户标签"""
    try:
        data = request.get_json()
        tags = data.get('tags', [])
        
        db_session.execute(
            text("UPDATE debtor_master SET tags = :tags WHERE id = :id"),
            {'tags': json.dumps(tags), 'id': debtor_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 导入历史 ====================

@bp.route('/import-history', methods=['GET'])
@token_required
def get_import_history():
    """获取导入历史记录"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        project_id = request.args.get('projectId')
        
        offset = (page - 1) * per_page
        
        where_sql = "WHERE 1=1"
        params = {}
        
        if project_id:
            where_sql += " AND project_id = :project_id"
            params['project_id'] = int(project_id)
        
        total = db_session.execute(
            text(f"SELECT COUNT(*) FROM import_history {where_sql}"),
            params
        ).scalar()
        
        records = db_session.execute(
            text(f"""
                SELECT id, import_type, project_id, project_name, file_name, file_size,
                    total_count, success_count, fail_count, update_count, duplicate_count,
                    import_time, status, operator_name, created_at
                FROM import_history 
                {where_sql}
                ORDER BY created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {**params, 'limit': per_page, 'offset': offset}
        ).fetchall()
        
        list_data = []
        for r in records:
            list_data.append({
                'id': r[0],
                'importType': r[1],
                'projectId': r[2],
                'projectName': r[3],
                'fileName': r[4],
                'fileSize': r[5],
                'totalCount': r[6],
                'successCount': r[7],
                'failCount': r[8],
                'updateCount': r[9],
                'duplicateCount': r[10],
                'importTime': r[11],
                'status': r[12],
                'operatorName': r[13],
                'createdAt': r[14].isoformat() if r[14] else None
            })
        
        return {'code': 0, 'data': {'list': list_data, 'total': total}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


# ==================== 导出模板 ====================

@bp.route('/export-template', methods=['GET'])
@token_required
def get_export_templates():
    """获取导出模板列表"""
    try:
        templates = db_session.execute(
            text("""
                SELECT id, template_name, export_type, filter_config, field_config, 
                    format, is_default, use_count, created_at
                FROM export_template
                WHERE status = 1 AND (created_by = :user_id OR is_default = 1)
                ORDER BY use_count DESC, created_at DESC
            """),
            {'user_id': g.current_user_id}
        ).fetchall()
        
        result = []
        for t in templates:
            result.append({
                'id': t[0],
                'templateName': t[1],
                'exportType': t[2],
                'filterConfig': json.loads(t[3]) if t[3] else {},
                'fieldConfig': json.loads(t[4]) if t[4] else {},
                'format': t[5],
                'isDefault': t[6],
                'useCount': t[7],
                'createdAt': t[8].isoformat() if t[8] else None
            })
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/export-template', methods=['POST'])
@token_required
def create_export_template():
    """创建导出模板"""
    try:
        data = request.get_json()
        
        template_name = data.get('templateName')
        export_type = data.get('exportType', 'case')
        filter_config = data.get('filterConfig', {})
        field_config = data.get('fieldConfig', {})
        format_type = data.get('format', 'xlsx')
        is_default = 1 if data.get('isDefault') else 0
        
        if not template_name:
            return {'code': 400, 'message': '模板名称不能为空'}
        
        if is_default:
            db_session.execute(
                text("UPDATE export_template SET is_default = 0 WHERE export_type = :type AND created_by = :user_id"),
                {'type': export_type, 'user_id': g.current_user_id}
            )
        
        db_session.execute(
            text("""
                INSERT INTO export_template (template_name, export_type, filter_config, field_config,
                    format, is_default, use_count, created_by, status, created_at)
                VALUES (:name, :type, :filter, :field, :format, :default, 0, :user_id, 1, NOW())
            """),
            {
                'name': template_name, 'type': export_type,
                'filter': json.dumps(filter_config), 'field': json.dumps(field_config),
                'format': format_type, 'default': is_default, 'user_id': g.current_user_id
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/export-template/<int:template_id>', methods=['PUT'])
@token_required
def update_export_template(template_id):
    """更新导出模板"""
    try:
        data = request.get_json()
        
        template_name = data.get('templateName')
        filter_config = data.get('filterConfig', {})
        field_config = data.get('fieldConfig', {})
        format_type = data.get('format', 'xlsx')
        is_default = 1 if data.get('isDefault') else 0
        
        if is_default:
            db_session.execute(
                text("UPDATE export_template SET is_default = 0 WHERE export_type = 'case' AND created_by = :user_id"),
                {'user_id': g.current_user_id}
            )
        
        db_session.execute(
            text("""
                UPDATE export_template 
                SET template_name = :name, filter_config = :filter, field_config = :field,
                    format = :format, is_default = :default
                WHERE id = :id
            """),
            {
                'name': template_name, 'filter': json.dumps(filter_config),
                'field': json.dumps(field_config), 'format': format_type,
                'default': is_default, 'id': template_id
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/export-template/<int:template_id>', methods=['DELETE'])
@token_required
def delete_export_template(template_id):
    """删除导出模板"""
    try:
        db_session.execute(
            text("UPDATE export_template SET status = 0 WHERE id = :id"),
            {'id': template_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


# ==================== 导出历史 ====================

@bp.route('/export-history', methods=['GET'])
@token_required
def get_export_history():
    """获取导出历史记录"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        offset = (page - 1) * per_page
        
        total = db_session.execute(
            text("SELECT COUNT(*) FROM export_history")
        ).scalar()
        
        records = db_session.execute(
            text("""
                SELECT id, export_type, template_name, format, total_count, 
                    file_size, export_time, operator_name, created_at
                FROM export_history 
                ORDER BY created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {'limit': per_page, 'offset': offset}
        ).fetchall()
        
        list_data = []
        for r in records:
            list_data.append({
                'id': r[0],
                'exportType': r[1],
                'templateName': r[2],
                'format': r[3],
                'totalCount': r[4],
                'fileSize': r[5],
                'exportTime': r[6],
                'operatorName': r[7],
                'createdAt': r[8].isoformat() if r[8] else None
            })
        
        return {'code': 0, 'data': {'list': list_data, 'total': total}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}
 