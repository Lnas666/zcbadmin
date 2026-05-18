from flask import Blueprint, request, g, send_file
from app import db_session
from app.models.case import ImportTemplate, ImportLog
from app.utils.auth import token_required, paginate_query
from datetime import datetime
import json

bp = Blueprint('template', __name__)

DEFAULT_FIELD_MAPPING = {
    '债务人姓名': 'debtor_name',
    '姓名': 'debtor_name',
    '身份证号': 'debtor_id_card',
    '联系电话': 'debtor_phone',
    '手机号': 'debtor_phone',
    '地址': 'debtor_address',
    '家庭地址': 'debtor_address',
    '欠款金额': 'debt_amount',
    '金额': 'debt_amount',
    '本金': 'debt_principal',
    '利息': 'debt_interest',
    '违约金': 'debt_penalty',
    '罚息': 'debt_penalty',
    '逾期天数': 'overdue_days'
}

SAMPLE_VALUES = {
    'debtor_name': '张三',
    'debtor_id_card': '110101199001011234',
    'debtor_phone': '13800138000',
    'debtor_address': '北京市朝阳区XX路XX号',
    'debt_amount': '10000.00',
    'debt_principal': '8000.00',
    'debt_interest': '1500.00',
    'debt_penalty': '500.00',
    'overdue_days': '30',
    'case_no': 'CASE2024001',
    'remark': '备注信息'
}

FIELD_LABELS = {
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

@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(ImportTemplate).filter(ImportTemplate.del_flag == 0)
        
        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(ImportTemplate.template_name.like(f'%{keyword}%'))
        
        query = query.order_by(ImportTemplate.created_at.desc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:template_id>', methods=['GET'])
@token_required
def get_detail(template_id):
    try:
        template = db_session.query(ImportTemplate).get(template_id)
        
        if not template or template.del_flag == 1:
            return {'code': 404, 'message': '模板不存在'}
        
        return {'code': 0, 'data': template.to_dict()}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/create', methods=['POST'])
@token_required
def create():
    try:
        data = request.get_json()
        
        template_code = data.get('templateCode')
        if not template_code:
            count = db_session.query(ImportTemplate).count()
            template_code = f"TPL{datetime.now().strftime('%Y%m%d')}{str(count + 1).zfill(4)}"
        
        template = ImportTemplate(
            template_name=data.get('templateName'),
            template_code=template_code,
            project_id=data.get('projectId'),
            field_mapping=data.get('fieldMapping', DEFAULT_FIELD_MAPPING),
            required_fields=data.get('requiredFields', ['debtor_name', 'debt_amount']),
            remark=data.get('remark', ''),
            header_row=data.get('headerRow', 1),
            data_start_row=data.get('dataStartRow', 2),
            created_by=g.current_user_id
        )
        
        db_session.add(template)
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功', 'data': template.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/update/<int:template_id>', methods=['PUT'])
@token_required
def update(template_id):
    try:
        template = db_session.query(ImportTemplate).get(template_id)
        
        if not template or template.del_flag == 1:
            return {'code': 404, 'message': '模板不存在'}
        
        data = request.get_json()
        
        if data.get('templateName'):
            template.template_name = data.get('templateName')
        if data.get('fieldMapping'):
            template.field_mapping = data.get('fieldMapping')
        if data.get('requiredFields'):
            template.required_fields = data.get('requiredFields')
        if 'remark' in data:
            template.remark = data.get('remark', '')
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/delete/<int:template_id>', methods=['DELETE'])
@token_required
def delete(template_id):
    try:
        template = db_session.query(ImportTemplate).get(template_id)
        
        if not template:
            return {'code': 404, 'message': '模板不存在'}
        
        template.del_flag = 1
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


def generate_template_excel(field_mapping, required_fields=None, with_sample=True):
    import pandas as pd
    from io import BytesIO
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    
    required_fields = required_fields or []
    reverse_mapping = {v: k for k, v in field_mapping.items()}
    
    columns = list(reverse_mapping.values())
    if not columns:
        columns = ['债务人姓名', '身份证号', '联系电话', '地址', '欠款金额', '本金', '利息', '逾期天数']
    
    if with_sample:
        sample_row = []
        for col in columns:
            system_field = field_mapping.get(col, '')
            sample_row.append(SAMPLE_VALUES.get(system_field, ''))
        data = {col: [sample_row[i]] for i, col in enumerate(columns)}
    else:
        data = {col: [''] for col in columns}
    
    df = pd.DataFrame(data)
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='案件导入')
    
    output.seek(0)
    wb = load_workbook(output)
    ws = wb.active
    
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    required_fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
    required_font = Font(bold=True, color='9C0006')
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for col_idx, col_name in enumerate(columns, 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border
        
        system_field = field_mapping.get(col_name, '')
        if system_field in required_fields:
            cell.fill = required_fill
            cell.font = required_font
    
    for col_idx in range(1, len(columns) + 1):
        cell = ws.cell(row=2, column=col_idx)
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    for col_idx in range(1, len(columns) + 1):
        ws.column_dimensions[chr(64 + col_idx)].width = 18
    
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output


@bp.route('/download/<int:template_id>', methods=['GET'])
@token_required
def download(template_id):
    try:
        template = db_session.query(ImportTemplate).get(template_id)
        
        if not template or template.del_flag == 1:
            return {'code': 404, 'message': '模板不存在'}
        
        field_mapping = template.field_mapping or DEFAULT_FIELD_MAPPING
        required_fields = template.required_fields or []
        
        output = generate_template_excel(field_mapping, required_fields, with_sample=True)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'{template.template_name}.xlsx'
        )
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/download-standard', methods=['GET'])
@token_required
def download_standard():
    try:
        standard_mapping = {
            '债务人姓名': 'debtor_name',
            '身份证号': 'debtor_id_card',
            '联系电话': 'debtor_phone',
            '地址': 'debtor_address',
            '欠款金额': 'debt_amount',
            '本金': 'debt_principal',
            '利息': 'debt_interest',
            '违约金': 'debt_penalty',
            '逾期天数': 'overdue_days'
        }
        required_fields = ['debtor_name', 'debtor_phone', 'debt_amount']
        
        output = generate_template_excel(standard_mapping, required_fields, with_sample=True)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='标准导入模板.xlsx'
        )
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/download-project/<int:project_id>', methods=['GET'])
@token_required
def download_project_template(project_id):
    try:
        from app.models.case import Project
        
        project = db_session.query(Project).get(project_id)
        if not project or project.del_flag == 1:
            return {'code': 404, 'message': '项目不存在'}
        
        field_template = project.field_template or []
        
        if not field_template:
            standard_mapping = {
                '债务人姓名': 'debtor_name',
                '身份证号': 'debtor_id_card',
                '联系电话': 'debtor_phone',
                '地址': 'debtor_address',
                '欠款金额': 'debt_amount',
                '本金': 'debt_principal',
                '利息': 'debt_interest',
                '违约金': 'debt_penalty',
                '逾期天数': 'overdue_days'
            }
            required_fields = ['debtor_name', 'debtor_phone', 'debt_amount']
        else:
            standard_mapping = {}
            required_fields = []
            for field in field_template:
                field_label = field.get('fieldLabel', field.get('fieldName', ''))
                field_name = field.get('fieldName', '')
                standard_mapping[field_label] = field_name
                if field.get('required'):
                    required_fields.append(field_name)
        
        output = generate_template_excel(standard_mapping, required_fields, with_sample=True)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'{project.project_name}_导入模板.xlsx'
        )
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/download-custom', methods=['GET'])
@token_required
def download_custom():
    try:
        template_name = request.args.get('template_name', '自定义模板')
        field_mapping_str = request.args.get('field_mapping', '{}')
        required_fields_str = request.args.get('required_fields', '[]')
        
        try:
            field_mapping = json.loads(field_mapping_str)
            required_fields = json.loads(required_fields_str)
        except:
            field_mapping = {}
            required_fields = []
        
        output = generate_template_excel(field_mapping, required_fields, with_sample=True)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'{template_name}.xlsx'
        )
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/default-mapping', methods=['GET'])
@token_required
def get_default_mapping():
    return {'code': 0, 'data': DEFAULT_FIELD_MAPPING}


@bp.route('/import-logs', methods=['GET'])
@token_required
def get_import_logs():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(ImportLog).order_by(ImportLog.created_at.desc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}
