from flask import Blueprint, request, g
from app import db_session
from app.models.system import SysRole, SysRoleMenu, SysDept
from app.utils.auth import token_required, permission_required, paginate_query
from datetime import datetime
import uuid

bp = Blueprint('role', __name__)


def generate_role_code(dept_id=None):
    prefix = 'ROLE'
    if dept_id:
        dept = db_session.query(SysDept).get(dept_id)
        if dept and dept.dept_code:
            prefix = dept.dept_code
    
    count = db_session.query(SysRole).filter(
        SysRole.role_code.like(f'{prefix}%')
    ).count()
    
    return f'{prefix}{str(count + 1).zfill(3)}'


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(SysRole).filter(SysRole.del_flag == 0)
        
        role_name = request.args.get('roleName')
        if role_name:
            query = query.filter(SysRole.role_name.like(f'%{role_name}%'))
        
        role_key = request.args.get('roleKey')
        if role_key:
            query = query.filter(SysRole.role_code.like(f'%{role_key}%'))
        
        dept_id = request.args.get('deptId')
        if dept_id:
            query = query.filter(SysRole.dept_id == int(dept_id))
        
        status = request.args.get('status')
        if status:
            query = query.filter(SysRole.status == int(status))
        
        query = query.order_by(SysRole.id)
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/group-by-dept', methods=['GET'])
@token_required
def get_group_by_dept():
    try:
        roles = db_session.query(SysRole).filter(
            SysRole.del_flag == 0
        ).order_by(SysRole.dept_id, SysRole.id).all()
        
        depts = db_session.query(SysDept).filter(
            SysDept.del_flag == 0
        ).order_by(SysDept.sort).all()
        
        dept_map = {d.id: d.dept_name for d in depts}
        
        grouped = {}
        for role in roles:
            dept_id = role.dept_id or 0
            dept_name = dept_map.get(dept_id, '未分配部门')
            
            if dept_id not in grouped:
                grouped[dept_id] = {
                    'deptId': dept_id,
                    'deptName': dept_name,
                    'roles': []
                }
            
            grouped[dept_id]['roles'].append({
                'id': role.id,
                'roleName': role.role_name,
                'roleCode': role.role_code,
                'status': role.status,
                'remark': role.remark,
                'createdAt': role.created_at.strftime('%Y-%m-%d %H:%M:%S') if role.created_at else ''
            })
        
        result = list(grouped.values())
        result.sort(key=lambda x: x['deptId'] if x['deptId'] else 999999)
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:role_id>', methods=['GET'])
@token_required
def get_detail(role_id):
    try:
        role = db_session.query(SysRole).get(role_id)
        
        if not role or role.del_flag == 1:
            return {'code': 404, 'message': '角色不存在'}
        
        return {'code': 0, 'data': role.to_dict()}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
@permission_required('role:add')
def create():
    try:
        data = request.get_json()
        
        if not data.get('role_name'):
            return {'code': 400, 'message': '角色名称不能为空'}
        
        dept_id = data.get('dept_id')
        
        role_key = data.get('role_key')
        if not role_key:
            role_key = generate_role_code(dept_id)
        
        existing = db_session.query(SysRole).filter(
            SysRole.role_code == role_key,
            SysRole.del_flag == 0
        ).first()
        if existing:
            count = db_session.query(SysRole).filter(
                SysRole.role_code.like(f'{role_key[:3]}%')
            ).count()
            role_key = f'{role_key[:3]}{str(count + 1).zfill(3)}'
        
        role = SysRole(
            role_name=data['role_name'],
            role_code=role_key,
            dept_id=dept_id,
            role_type=data.get('role_type', 1),
            data_scope=data.get('data_scope', 1),
            status=data.get('status', 1),
            remark=data.get('remark', ''),
            created_by=g.current_user_id
        )
        
        db_session.add(role)
        db_session.commit()
        
        return {'code': 0, 'message': '新增成功', 'data': {'id': role.id}}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:role_id>', methods=['PUT'])
@token_required
@permission_required('role:edit')
def update(role_id):
    try:
        role = db_session.query(SysRole).get(role_id)
        
        if not role or role.del_flag == 1:
            return {'code': 404, 'message': '角色不存在'}
        
        data = request.get_json()
        
        if data.get('role_name'):
            role.role_name = data['role_name']
        
        if 'dept_id' in data:
            role.dept_id = data['dept_id']
        
        if data.get('role_key'):
            existing = db_session.query(SysRole).filter(
                SysRole.role_code == data['role_key'],
                SysRole.id != role_id,
                SysRole.del_flag == 0
            ).first()
            if existing:
                return {'code': 400, 'message': '权限字符已存在'}
            role.role_code = data['role_key']
        
        if 'status' in data:
            role.status = data['status']
        
        if 'remark' in data:
            role.remark = data['remark']
        
        if 'data_scope' in data:
            role.data_scope = data['data_scope']
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:role_id>', methods=['DELETE'])
@token_required
@permission_required('role:delete')
def delete(role_id):
    try:
        role = db_session.query(SysRole).get(role_id)
        
        if not role:
            return {'code': 404, 'message': '角色不存在'}
        
        if role.role_code == 'admin':
            return {'code': 400, 'message': '管理员角色不能删除'}
        
        from app.models.system import SysUserRole
        user_count = db_session.query(SysUserRole).filter(
            SysUserRole.role_id == role_id
        ).count()
        
        if user_count > 0:
            return {'code': 400, 'message': '该角色已分配给用户，不能删除'}
        
        role.del_flag = 1
        db_session.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id).delete()
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:role_id>/menus', methods=['GET'])
@token_required
def get_role_menus(role_id):
    try:
        menu_ids = db_session.query(SysRoleMenu.menu_id).filter(
            SysRoleMenu.role_id == role_id
        ).all()
        
        return {'code': 0, 'data': [m[0] for m in menu_ids]}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:role_id>/menus', methods=['POST'])
@token_required
@permission_required('role:edit')
def assign_menus(role_id):
    try:
        role = db_session.query(SysRole).get(role_id)
        
        if not role or role.del_flag == 1:
            return {'code': 404, 'message': '角色不存在'}
        
        data = request.get_json()
        menu_ids = data.get('menuIds', [])
        
        db_session.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id).delete()
        
        for menu_id in menu_ids:
            role_menu = SysRoleMenu(role_id=role_id, menu_id=menu_id)
            db_session.add(role_menu)
        
        db_session.commit()
        
        return {'code': 0, 'message': '分配成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:role_id>/users', methods=['GET'])
@token_required
def get_role_users(role_id):
    try:
        from app.models.system import SysUserRole, SysUser
        
        user_roles = db_session.query(SysUserRole, SysUser).join(
            SysUser, SysUserRole.user_id == SysUser.id
        ).filter(
            SysUserRole.role_id == role_id,
            SysUser.del_flag == 0
        ).all()
        
        users = []
        for ur, u in user_roles:
            users.append({
                'id': u.id,
                'userCode': u.user_code,
                'realName': u.real_name,
                'deptName': u.dept_name,
                'phone': u.phone,
                'status': u.status
            })
        
        return {'code': 0, 'data': users}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}
