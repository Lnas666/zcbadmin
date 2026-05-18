from flask import Blueprint, request, g, send_file
from app import db_session
from app.models.case import DocTemplate, DocRecord, CasePool
from app.utils.auth import token_required
from datetime import datetime
import os
import re
import io

bp = Blueprint('document', __name__)

TEMPLATE_TYPES = [
    {'value': '催收函', 'label': '催收函'},
    {'value': '律师函', 'label': '律师函'},
    {'value': '调解协议', 'label': '调解协议'},
    {'value': '还款协议', 'label': '还款协议'},
    {'value': '起诉状', 'label': '起诉状'},
    {'value': '其他', 'label': '其他'}
]

@bp.route('/template/types', methods=['GET'])
@token_required
def get_template_types():
    return {'code': 0, 'data': TEMPLATE_TYPES}

@bp.route('/template/list', methods=['GET'])
@token_required
def get_template_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        template_name = request.args.get('templateName', '')
        template_type = request.args.get('templateType', '')
        status = request.args.get('status', '')
        
        query = db_session.query(DocTemplate)
        
        if template_name:
            query = query.filter(DocTemplate.template_name.like(f'%{template_name}%'))
        if template_type:
            query = query.filter(DocTemplate.template_type == template_type)
        if status != '':
            query = query.filter(DocTemplate.status == int(status))
        
        total = query.count()
        items = query.order_by(DocTemplate.sort.asc(), DocTemplate.created_at.desc()) \
            .offset((page - 1) * per_page).limit(per_page).all()
        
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

@bp.route('/template/<int:template_id>', methods=['GET'])
@token_required
def get_template(template_id):
    try:
        template = db_session.query(DocTemplate).filter(DocTemplate.id == template_id).first()
        if not template:
            return {'code': 404, 'message': '模板不存在'}
        return {'code': 0, 'data': template.to_dict()}
    except Exception as e:
        return {'code': 400, 'message': str(e)}

@bp.route('/template/create', methods=['POST'])
@token_required
def create_template():
    try:
        data = request.get_json()
        user_id = g.current_user_id
        
        template = DocTemplate(
            template_name=data.get('templateName'),
            template_code=data.get('templateCode', ''),
            template_type=data.get('templateType'),
            template_content=data.get('templateContent', ''),
            variables=data.get('variables', []),
            description=data.get('description', ''),
            status=data.get('status', 1),
            sort=data.get('sort', 0),
            created_by=user_id
        )
        
        db_session.add(template)
        db_session.commit()
        
        return {'code': 0, 'data': template.to_dict(), 'message': '创建成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/template/<int:template_id>', methods=['PUT'])
@token_required
def update_template(template_id):
    try:
        template = db_session.query(DocTemplate).filter(DocTemplate.id == template_id).first()
        if not template:
            return {'code': 404, 'message': '模板不存在'}
        
        data = request.get_json()
        
        if 'templateName' in data:
            template.template_name = data['templateName']
        if 'templateCode' in data:
            template.template_code = data['templateCode']
        if 'templateType' in data:
            template.template_type = data['templateType']
        if 'templateContent' in data:
            template.template_content = data['templateContent']
        if 'variables' in data:
            template.variables = data['variables']
        if 'description' in data:
            template.description = data['description']
        if 'status' in data:
            template.status = data['status']
        if 'sort' in data:
            template.sort = data['sort']
        
        db_session.commit()
        
        return {'code': 0, 'data': template.to_dict(), 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/template/<int:template_id>', methods=['DELETE'])
@token_required
def delete_template(template_id):
    try:
        template = db_session.query(DocTemplate).filter(DocTemplate.id == template_id).first()
        if not template:
            return {'code': 404, 'message': '模板不存在'}
        
        db_session.delete(template)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/record/list', methods=['GET'])
@token_required
def get_record_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        template_type = request.args.get('templateType', '')
        case_no = request.args.get('caseNo', '')
        debtor_name = request.args.get('debtorName', '')
        
        query = db_session.query(DocRecord)
        
        if template_type:
            query = query.filter(DocRecord.template_type == template_type)
        if case_no:
            query = query.filter(DocRecord.case_no.like(f'%{case_no}%'))
        if debtor_name:
            query = query.filter(DocRecord.debtor_name.like(f'%{debtor_name}%'))
        
        total = query.count()
        items = query.order_by(DocRecord.created_at.desc()) \
            .offset((page - 1) * per_page).limit(per_page).all()
        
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

@bp.route('/record/<int:record_id>', methods=['GET'])
@token_required
def get_record(record_id):
    try:
        record = db_session.query(DocRecord).filter(DocRecord.id == record_id).first()
        if not record:
            return {'code': 404, 'message': '记录不存在'}
        return {'code': 0, 'data': record.to_dict()}
    except Exception as e:
        return {'code': 400, 'message': str(e)}

@bp.route('/generate', methods=['POST'])
@token_required
def generate_document():
    try:
        data = request.get_json()
        user_id = g.current_user_id
        template_id = data.get('templateId')
        case_id = data.get('caseId')
        variables = data.get('variables', {})
        
        template = db_session.query(DocTemplate).filter(DocTemplate.id == template_id).first()
        if not template:
            return {'code': 404, 'message': '模板不存在'}
        
        case_info = {}
        if case_id:
            case = db_session.query(CasePool).filter(CasePool.id == case_id).first()
            if case:
                case_info = {
                    'caseNo': case.case_no,
                    'debtorName': case.debtor_name,
                    'debtorPhone': case.debtor_phone,
                    'debtAmount': float(case.debt_amount) if case.debt_amount else 0,
                    'debtPrincipal': float(case.debt_principal) if case.debt_principal else 0,
                    'debtInterest': float(case.debt_interest) if case.debt_interest else 0,
                    'overdueDays': case.overdue_days
                }
        
        content = template.template_content or ''
        all_vars = {**case_info, **variables}
        
        for key, value in all_vars.items():
            pattern = r'\{\{\s*' + key + r'\s*\}\}'
            content = re.sub(pattern, str(value) if value else '', content)
        
        doc_no = f'DOC{datetime.now().strftime("%Y%m%d%H%M%S")}'
        
        record = DocRecord(
            doc_no=doc_no,
            template_id=template_id,
            template_name=template.template_name,
            template_type=template.template_type,
            case_id=case_id,
            case_no=case_info.get('caseNo', ''),
            debtor_name=case_info.get('debtorName', ''),
            doc_name=f'{template.template_name}-{case_info.get("debtorName", "")}',
            doc_content=content,
            variables_data=all_vars,
            created_by=user_id,
            created_by_name=g.current_user_name if hasattr(g, 'current_user_name') else ''
        )
        
        db_session.add(record)
        db_session.commit()
        
        return {
            'code': 0,
            'data': {
                'recordId': record.id,
                'docNo': doc_no,
                'content': content
            },
            'message': '生成成功'
        }
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/preview/<int:record_id>', methods=['GET'])
@token_required
def preview_document(record_id):
    try:
        record = db_session.query(DocRecord).filter(DocRecord.id == record_id).first()
        if not record:
            return {'code': 404, 'message': '记录不存在'}
        
        return {
            'code': 0,
            'data': {
                'content': record.doc_content,
                'docName': record.doc_name
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}

@bp.route('/record/<int:record_id>', methods=['DELETE'])
@token_required
def delete_record(record_id):
    try:
        record = db_session.query(DocRecord).filter(DocRecord.id == record_id).first()
        if not record:
            return {'code': 404, 'message': '记录不存在'}
        
        db_session.delete(record)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
