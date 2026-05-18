from flask import Blueprint, request, g
from app import db_session
from app.models.case import Project, ImportTemplate, ProjectTemplate, ProjectMember
from app.models.system import SysUser, SysPost, SysRole, SysUserRole
from app.utils.auth import token_required, paginate_query
from app.utils.snowflake import generate_distributed_id
from app.services.auth_service import AuthService
from datetime import datetime
from sqlalchemy import text

bp = Blueprint('project', __name__)

@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(Project).filter(Project.del_flag == 0)
        
        is_super = AuthService.is_super_admin(g.current_user_id)
        
        if not is_super:
            query = query.filter(Project.manager_id == g.current_user_id)
        
        project_name = request.args.get('projectName')
        if project_name:
            query = query.filter(Project.project_name.like(f'%{project_name}%'))
        
        manager_id = request.args.get('managerId')
        if manager_id:
            query = query.filter(Project.manager_id == int(manager_id))
        
        project_status = request.args.get('projectStatus')
        if project_status is not None and project_status != '':
            query = query.filter(Project.project_status == int(project_status))
        
        query = query.order_by(Project.created_at.desc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<project_id>', methods=['GET'])
@token_required
def get_detail(project_id):
    try:
        project_id_int = int(project_id)
        project = db_session.query(Project).filter(Project.id == project_id_int).first()
        
        if not project or project.del_flag == 1:
            return {'code': 404, 'message': '项目不存在'}
        
        data = project.to_dict()
        
        templates = db_session.query(ImportTemplate).filter(
            ImportTemplate.project_id == project_id_int,
            ImportTemplate.del_flag == 0
        ).all()
        data['templates'] = [t.to_dict() for t in templates]
        
        return {'code': 0, 'data': data}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/create', methods=['POST'])
@token_required
def create():
    try:
        is_super = AuthService.is_super_admin(g.current_user_id)
        if not is_super:
            return {'code': 403, 'message': '只有超级管理员可以创建项目'}
        
        data = request.get_json()
        
        manager_id = data.get('managerId')
        manager_name = ''
        if manager_id:
            user = db_session.query(SysUser).get(manager_id)
            if user:
                manager_name = user.real_name
        
        project_code = data.get('projectCode')
        if not project_code:
            count = db_session.query(Project).count()
            project_code = f"PRJ{datetime.now().strftime('%Y%m%d')}{str(count + 1).zfill(4)}"
        
        project = Project(
            id=generate_distributed_id(),
            project_name=data.get('projectName'),
            project_code=project_code,
            manager_id=manager_id,
            manager_name=manager_name,
            member_ids=data.get('memberIds', []),
            project_type=data.get('projectType', ''),
            project_status=data.get('projectStatus', 1),
            start_date=datetime.strptime(data.get('startDate'), '%Y-%m-%d').date() if data.get('startDate') else None,
            end_date=datetime.strptime(data.get('endDate'), '%Y-%m-%d').date() if data.get('endDate') else None,
            field_template=data.get('fieldTemplate', []),
            remark=data.get('remark', ''),
            created_by=g.current_user_id
        )
        
        db_session.add(project)
        db_session.flush()
        
        template_id = data.get('templateId')
        if template_id:
            template = db_session.query(ImportTemplate).get(template_id)
            if template:
                project_template = ProjectTemplate(
                    project_id=project.id,
                    template_id=template_id,
                    is_default=1,
                    created_by=g.current_user_id
                )
                db_session.add(project_template)
        
        if data.get('createTemplate'):
            template_data = data.get('templateData', {})
            new_template = ImportTemplate(
                template_name=template_data.get('templateName', f'{project.project_name}导入模板'),
                template_code=f"TPL{datetime.now().strftime('%Y%m%d')}{str(project.id).zfill(4)}",
                project_id=project.id,
                field_mapping=template_data.get('fieldMapping', {}),
                required_fields=template_data.get('requiredFields', []),
                is_global=template_data.get('isGlobal', 0),
                created_by=g.current_user_id
            )
            db_session.add(new_template)
            db_session.flush()
            
            pt = ProjectTemplate(
                project_id=project.id,
                template_id=new_template.id,
                is_default=1,
                created_by=g.current_user_id
            )
            db_session.add(pt)
        
        member_ids = data.get('memberIds', [])
        if member_ids:
            for user_id in member_ids:
                user = db_session.query(SysUser).get(user_id)
                if user:
                    member = ProjectMember(
                        project_id=project.id,
                        user_id=user_id,
                        user_name=user.real_name,
                        role_code='member',
                        join_date=datetime.now().date()
                    )
                    db_session.add(member)
        
        if manager_id and manager_id not in member_ids:
            manager_user = db_session.query(SysUser).get(manager_id)
            if manager_user:
                manager_member = ProjectMember(
                    project_id=project.id,
                    user_id=manager_id,
                    user_name=manager_user.real_name,
                    role_code='manager',
                    join_date=datetime.now().date()
                )
                db_session.add(manager_member)
        
        no_rule_id = data.get('noRuleId')
        if no_rule_id:
            db_session.execute(
                text("INSERT INTO project_no_rule (project_id, rule_id, is_default, created_at) VALUES (:project_id, :rule_id, 1, NOW())"),
                {'project_id': project.id, 'rule_id': no_rule_id}
            )
        
        db_session.commit()
        
        result = project.to_dict()
        result['templateId'] = template_id
        
        return {'code': 0, 'message': '创建成功', 'data': result}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/update/<project_id>', methods=['PUT'])
@token_required
def update(project_id):
    try:
        project_id_int = int(project_id)
        project = db_session.query(Project).filter(Project.id == project_id_int).first()
        
        if not project or project.del_flag == 1:
            return {'code': 404, 'message': '项目不存在'}
        
        data = request.get_json()
        
        if data.get('projectName'):
            project.project_name = data.get('projectName')
        if data.get('projectCode') is not None:
            project.project_code = data.get('projectCode')
        if data.get('managerId') is not None:
            manager_id_val = data.get('managerId')
            project.manager_id = int(manager_id_val) if manager_id_val else None
            if manager_id_val:
                user = db_session.query(SysUser).filter(SysUser.id == int(manager_id_val)).first()
                project.manager_name = user.real_name if user else ''
            else:
                project.manager_name = ''
        if data.get('memberIds') is not None:
            project.member_ids = data.get('memberIds')
        if data.get('projectType') is not None:
            project.project_type = data.get('projectType')
        if data.get('projectStatus') is not None:
            project.project_status = data.get('projectStatus')
        if data.get('startDate'):
            project.start_date = datetime.strptime(data.get('startDate'), '%Y-%m-%d').date()
        if data.get('endDate'):
            project.end_date = datetime.strptime(data.get('endDate'), '%Y-%m-%d').date()
        if data.get('remark') is not None:
            project.remark = data.get('remark')
        if data.get('fieldTemplate') is not None:
            project.field_template = data.get('fieldTemplate')
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/delete/<project_id>', methods=['DELETE'])
@token_required
def delete(project_id):
    try:
        project_id_int = int(project_id)
        project = db_session.query(Project).filter(Project.id == project_id_int).first()
        
        if not project:
            return {'code': 404, 'message': f'项目不存在 (ID: {project_id})'}
        
        project.del_flag = 1
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/all', methods=['GET'])
@token_required
def get_all():
    try:
        projects = db_session.query(Project).filter(
            Project.del_flag == 0
        ).order_by(Project.created_at.desc()).all()
        
        return {'code': 0, 'data': [{'id': p.id, 'projectName': p.project_name, 'projectCode': p.project_code, 'projectStatus': p.project_status} for p in projects]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/managers', methods=['GET'])
@token_required
def get_managers():
    try:
        users = db_session.query(SysUser).filter(
            SysUser.status == 1,
            SysUser.del_flag == 0,
            SysUser.user_type != 2
        ).all()
        
        return {'code': 0, 'data': [{'id': u.id, 'realName': u.real_name} for u in users]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/members', methods=['GET'])
@token_required
def get_members():
    try:
        users = db_session.query(SysUser).filter(
            SysUser.status == 1,
            SysUser.del_flag == 0,
            SysUser.user_type != 2
        ).all()
        
        return {'code': 0, 'data': [{'id': u.id, 'realName': u.real_name} for u in users]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<project_id>/fields', methods=['GET'])
@token_required
def get_project_fields(project_id):
    try:
        project_id_int = int(project_id)
        project = db_session.query(Project).filter(Project.id == project_id_int).first()
        
        if not project or project.del_flag == 1:
            return {'code': 404, 'message': '项目不存在'}
        
        return {'code': 0, 'data': project.field_template or []}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<project_id>/templates', methods=['GET'])
@token_required
def get_templates(project_id):
    try:
        project_id_int = int(project_id)
        templates = db_session.query(ImportTemplate).filter(
            ImportTemplate.del_flag == 0,
            (ImportTemplate.project_id == project_id_int) | (ImportTemplate.project_id == None)
        ).all()
        
        return {'code': 0, 'data': [t.to_dict() for t in templates]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<project_id>/templates', methods=['POST'])
@token_required
def create_template(project_id):
    try:
        project_id_int = int(project_id)
        data = request.get_json()
        
        template = ImportTemplate(
            template_name=data.get('templateName'),
            template_code=data.get('templateCode', ''),
            project_id=project_id_int,
            field_mapping=data.get('fieldMapping', {}),
            required_fields=data.get('requiredFields', []),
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


@bp.route('/templates/<int:template_id>', methods=['PUT'])
@token_required
def update_template(template_id):
    try:
        template = db_session.query(ImportTemplate).get(template_id)
        
        if not template or template.del_flag == 1:
            return {'code': 404, 'message': '模板不存在'}
        
        data = request.get_json()
        
        if data.get('templateName'):
            template.template_name = data.get('templateName')
        if data.get('templateCode') is not None:
            template.template_code = data.get('templateCode')
        if data.get('fieldMapping') is not None:
            template.field_mapping = data.get('fieldMapping')
        if data.get('requiredFields') is not None:
            template.required_fields = data.get('requiredFields')
        if data.get('headerRow') is not None:
            template.header_row = data.get('headerRow')
        if data.get('dataStartRow') is not None:
            template.data_start_row = data.get('dataStartRow')
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/templates/<int:template_id>', methods=['DELETE'])
@token_required
def delete_template(template_id):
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


@bp.route('/<project_id>/commission', methods=['PUT'])
@token_required
def update_commission(project_id):
    """更新项目提成设置"""
    try:
        project_id_int = int(project_id)
        data = request.get_json()
        
        project = db_session.query(Project).filter(Project.id == project_id_int).first()
        if not project or project.del_flag == 1:
            return {'code': 404, 'message': '项目不存在'}
        
        from decimal import Decimal
        project.commission_rate = Decimal(str(data.get('commissionRate', 0)))
        project.lawsuit_commission_reduce = Decimal(str(data.get('lawsuitCommissionReduce', 0)))
        project.commission_rules = data.get('commissionRules', [])
        project.interest_commission_enabled = data.get('interestCommissionEnabled', 0)
        project.interest_commission_rate = Decimal(str(data.get('interestCommissionRate', 0)))
        
        db_session.commit()
        
        return {'code': 0, 'message': '提成设置更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
