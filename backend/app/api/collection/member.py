from flask import Blueprint, request, g
from app import db_session
from app.models.case import ProjectMember, Project
from app.models.system import SysUser
from app.utils.auth import token_required, paginate_query
from datetime import datetime

bp = Blueprint('member', __name__)

DEFAULT_PERMISSIONS = {
    'manager': {
        'case_view': True,
        'case_edit': True,
        'case_delete': True,
        'case_assign': True,
        'import_case': True,
        'export_case': True,
        'repayment_manage': True,
        'member_manage': True,
        'template_edit': True
    },
    'member': {
        'case_view': True,
        'case_edit': True,
        'case_delete': False,
        'case_assign': True,
        'import_case': True,
        'export_case': True,
        'repayment_manage': True,
        'member_manage': False,
        'template_edit': False
    },
    'viewer': {
        'case_view': True,
        'case_edit': False,
        'case_delete': False,
        'case_assign': False,
        'import_case': False,
        'export_case': True,
        'repayment_manage': False,
        'member_manage': False,
        'template_edit': False
    }
}

@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    try:
        project_id = request.args.get('projectId')
        if not project_id:
            return {'code': 400, 'message': '请选择项目'}
        
        members = db_session.query(ProjectMember).filter(
            ProjectMember.project_id == int(project_id),
            ProjectMember.status == 1
        ).order_by(ProjectMember.role_code).all()
        
        list_data = []
        for m in members:
            item = m.to_dict()
            user = db_session.query(SysUser).get(m.user_id)
            if user:
                item['realName'] = user.real_name
                item['phone'] = user.phone
                item['email'] = user.email
                item['deptName'] = user.dept_name
            list_data.append(item)
        
        return {'code': 0, 'data': list_data}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:member_id>', methods=['GET'])
@token_required
def get_detail(member_id):
    try:
        member = db_session.query(ProjectMember).get(member_id)
        
        if not member or member.status == 0:
            return {'code': 404, 'message': '成员不存在'}
        
        data = member.to_dict()
        
        user = db_session.query(SysUser).get(member.user_id)
        if user:
            data['realName'] = user.real_name
            data['phone'] = user.phone
            data['email'] = user.email
        
        return {'code': 0, 'data': data}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/add', methods=['POST'])
@token_required
def add_member():
    try:
        data = request.get_json()
        
        project_id = data.get('projectId')
        user_id = data.get('userId')
        role_code = data.get('roleCode', 'member')
        
        if not project_id or not user_id:
            return {'code': 400, 'message': '项目和用户不能为空'}
        
        project = db_session.query(Project).get(project_id)
        if not project:
            return {'code': 400, 'message': '项目不存在'}
        
        user = db_session.query(SysUser).get(user_id)
        if not user:
            return {'code': 400, 'message': '用户不存在'}
        
        existing = db_session.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id
        ).first()
        
        if existing:
            if existing.status == 1:
                return {'code': 400, 'message': '该用户已在项目中'}
            existing.status = 1
            existing.role_code = role_code
            existing.permissions = data.get('permissions') or DEFAULT_PERMISSIONS.get(role_code, {})
            db_session.commit()
            return {'code': 0, 'message': '添加成功', 'data': existing.to_dict()}
        
        permissions = data.get('permissions') or DEFAULT_PERMISSIONS.get(role_code, {})
        
        member = ProjectMember(
            project_id=project_id,
            user_id=user_id,
            user_name=user.real_name,
            role_code=role_code,
            permissions=permissions,
            join_date=datetime.now().date(),
            status=1
        )
        
        db_session.add(member)
        
        member_ids = project.member_ids or []
        if user_id not in member_ids:
            member_ids.append(user_id)
            project.member_ids = member_ids
        
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': member.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-add', methods=['POST'])
@token_required
def batch_add():
    try:
        data = request.get_json()
        
        project_id = data.get('projectId')
        user_ids = data.get('userIds', [])
        role_code = data.get('roleCode', 'member')
        
        if not project_id or not user_ids:
            return {'code': 400, 'message': '项目和用户不能为空'}
        
        project = db_session.query(Project).get(project_id)
        if not project:
            return {'code': 400, 'message': '项目不存在'}
        
        added_count = 0
        member_ids = project.member_ids or []
        
        for user_id in user_ids:
            user = db_session.query(SysUser).get(user_id)
            if not user:
                continue
            
            existing = db_session.query(ProjectMember).filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id
            ).first()
            
            if existing:
                if existing.status == 0:
                    existing.status = 1
                    existing.role_code = role_code
                    existing.permissions = DEFAULT_PERMISSIONS.get(role_code, {})
                    added_count += 1
                continue
            
            member = ProjectMember(
                project_id=project_id,
                user_id=user_id,
                user_name=user.real_name,
                role_code=role_code,
                permissions=DEFAULT_PERMISSIONS.get(role_code, {}),
                join_date=datetime.now().date()
            )
            
            db_session.add(member)
            
            if user_id not in member_ids:
                member_ids.append(user_id)
            
            added_count += 1
        
        project.member_ids = member_ids
        db_session.commit()
        
        return {'code': 0, 'message': f'成功添加{added_count}个成员'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/update/<int:member_id>', methods=['PUT'])
@token_required
def update_member(member_id):
    try:
        member = db_session.query(ProjectMember).get(member_id)
        
        if not member or member.status == 0:
            return {'code': 404, 'message': '成员不存在'}
        
        data = request.get_json()
        
        role_code = data.get('roleCode')
        if role_code:
            member.role_code = role_code
            if not data.get('permissions'):
                member.permissions = DEFAULT_PERMISSIONS.get(role_code, {})
        
        if data.get('permissions'):
            member.permissions = data.get('permissions')
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功', 'data': member.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/remove/<int:member_id>', methods=['DELETE'])
@token_required
def remove_member(member_id):
    try:
        member = db_session.query(ProjectMember).get(member_id)
        
        if not member or member.status == 0:
            return {'code': 404, 'message': '成员不存在'}
        
        project = db_session.query(Project).get(member.project_id)
        if project:
            member_ids = project.member_ids or []
            if member.user_id in member_ids:
                member_ids.remove(member.user_id)
                project.member_ids = member_ids
        
        member.status = 0
        db_session.commit()
        
        return {'code': 0, 'message': '移除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/check-permission', methods=['POST'])
@token_required
def check_permission():
    try:
        data = request.get_json()
        
        project_id = data.get('projectId')
        permission_key = data.get('permission')
        
        if not project_id or not permission_key:
            return {'code': 400, 'message': '参数不完整'}
        
        if g.current_user_id is None:
            return {'code': 0, 'data': {'hasPermission': False}}
        
        project = db_session.query(Project).get(project_id)
        if project and project.manager_id == g.current_user_id:
            return {'code': 0, 'data': {'hasPermission': True}}
        
        member = db_session.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == g.current_user_id,
            ProjectMember.status == 1
        ).first()
        
        if not member:
            return {'code': 0, 'data': {'hasPermission': False}}
        
        permissions = member.permissions or {}
        has_permission = permissions.get(permission_key, False)
        
        return {'code': 0, 'data': {'hasPermission': has_permission}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/my-projects', methods=['GET'])
@token_required
def get_my_projects():
    try:
        if g.current_user_id is None:
            return {'code': 0, 'data': []}
        
        managed_projects = db_session.query(Project).filter(
            Project.manager_id == g.current_user_id,
            Project.del_flag == 0
        ).all()
        
        member_records = db_session.query(ProjectMember).filter(
            ProjectMember.user_id == g.current_user_id,
            ProjectMember.status == 1
        ).all()
        
        project_ids = set([p.id for p in managed_projects])
        for m in member_records:
            project_ids.add(m.project_id)
        
        projects = db_session.query(Project).filter(
            Project.id.in_(project_ids),
            Project.del_flag == 0
        ).all() if project_ids else []
        
        list_data = []
        for p in projects:
            item = p.to_dict()
            member = db_session.query(ProjectMember).filter(
                ProjectMember.project_id == p.id,
                ProjectMember.user_id == g.current_user_id
            ).first()
            
            if p.manager_id == g.current_user_id:
                item['myRole'] = 'manager'
            elif member:
                item['myRole'] = member.role_code
            else:
                item['myRole'] = None
            
            list_data.append(item)
        
        return {'code': 0, 'data': list_data}
    except Exception as e:
        return {'code': 400, 'message': str(e)}
