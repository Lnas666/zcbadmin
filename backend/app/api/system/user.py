from flask import Blueprint, request, g
from app import db_session
from app.models.system import SysUser, SysUserRole
from app.utils.auth import token_required, permission_required, hash_password, paginate_query
from app.utils.validators import validate_phone, validate_email, validate_username, validate_id_card
from datetime import datetime
import re

bp = Blueprint('user', __name__)


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    """获取员工列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(SysUser).filter(
            SysUser.del_flag == 0,
            SysUser.user_type != 2
        )
        
        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(
                (SysUser.real_name.like(f'%{keyword}%')) |
                (SysUser.user_name.like(f'%{keyword}%')) |
                (SysUser.user_code.like(f'%{keyword}%'))
            )
        
        dept_id = request.args.get('deptId')
        if dept_id:
            query = query.filter(SysUser.dept_id == dept_id)
        
        work_status = request.args.get('workStatus')
        if work_status:
            ws = int(work_status)
            if ws == 1:
                query = query.filter(SysUser.work_status.in_([1, 2, 3]))
            elif ws > 0:
                query = query.filter(SysUser.work_status == ws)
        
        status = request.args.get('status')
        if status:
            query = query.filter(SysUser.status == status)
        
        role_id = request.args.get('roleId')
        role_type = request.args.get('roleType')
        
        role_type_map = {
            'phone_collector': 3,
            'visit_collector': 4,
            'collection_manager': 2,
            'lawyer': 6,
            'lawyer_manager': 5,
            'finance_manager': 8,
            'finance_staff': 9
        }
        
        if role_type and role_type in role_type_map:
            role_id = role_type_map[role_type]
        
        if role_id:
            user_ids = db_session.query(SysUserRole.user_id).filter(
                SysUserRole.role_id == role_id
            ).subquery()
            query = query.filter(SysUser.id.in_(user_ids))
        
        query = query.order_by(SysUser.created_at.desc())
        
        total = query.count()
        users = query.offset((page - 1) * per_page).limit(per_page).all()
        
        from app.models.system import SysRole
        user_ids = [u.id for u in users]
        user_roles = {}
        if user_ids:
            role_query = db_session.query(SysUserRole, SysRole).join(
                SysRole, SysUserRole.role_id == SysRole.id
            ).filter(SysUserRole.user_id.in_(user_ids))
            for ur, role in role_query:
                if ur.user_id not in user_roles:
                    user_roles[ur.user_id] = []
                user_roles[ur.user_id].append({
                    'id': role.id,
                    'roleName': role.role_name,
                    'roleCode': role.role_code
                })
        
        items = []
        for user in users:
            user_dict = user.to_dict()
            user_dict['roles'] = user_roles.get(user.id, [])
            items.append(user_dict)
        
        result = {
            'items': items,
            'total': total,
            'page': page,
            'perPage': per_page
        }
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/handlers', methods=['GET'])
@token_required
def get_handlers():
    try:
        handlers = db_session.query(SysUser).filter(
            SysUser.del_flag == 0,
            SysUser.status == 1,
            SysUser.user_type != 2
        ).order_by(SysUser.real_name).all()
        
        result = [{
            'id': h.id,
            'realName': h.real_name,
            'phone': h.phone,
            'deptId': h.dept_id
        } for h in handlers]
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:user_id>', methods=['GET'])
@token_required
def get_detail(user_id):
    """获取员工详情"""
    try:
        user = db_session.query(SysUser).get(user_id)
        
        if not user or user.del_flag == 1:
            return {'code': 404, 'message': '员工不存在'}
        
        result = user.to_dict(include_sensitive=True)
        
        roles = db_session.query(SysUserRole.role_id).filter(
            SysUserRole.user_id == user_id
        ).all()
        result['roleIds'] = [r[0] for r in roles]
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
@permission_required('user:add')
def create():
    """新增员工"""
    try:
        data = request.get_json()
        
        if not data.get('real_name'):
            return {'code': 400, 'message': '姓名不能为空'}
        
        if not data.get('phone'):
            return {'code': 400, 'message': '手机号不能为空'}
        
        if not validate_phone(data.get('phone')):
            return {'code': 400, 'message': '手机号格式错误'}
        
        if not data.get('dept_id'):
            return {'code': 400, 'message': '部门不能为空'}
        
        username = data.get('user_name') or data.get('phone')
        
        if db_session.query(SysUser).filter(SysUser.user_name == username).first():
            return {'code': 400, 'message': '用户名已存在'}
        
        if db_session.query(SysUser).filter(SysUser.phone == data.get('phone')).first():
            return {'code': 400, 'message': '手机号已被使用'}
        
        user_code = data.get('user_code')
        if user_code:
            if db_session.query(SysUser).filter(SysUser.user_code == user_code).first():
                return {'code': 400, 'message': '工号已存在'}
        else:
            user_code = generate_user_code()
        
        from app.models.system import SysDept
        
        dept = db_session.query(SysDept).get(data.get('dept_id'))
        
        password = data.get('password', '123456') or '123456'
        
        user = SysUser(
            user_name=username,
            password=hash_password(password),
            real_name=data.get('real_name'),
            user_code=user_code,
            gender=data.get('gender', 0),
            phone=data.get('phone'),
            email=data.get('email', ''),
            id_card=data.get('id_card', ''),
            dept_id=data.get('dept_id'),
            dept_name=dept.dept_name if dept else '',
            province=data.get('province', ''),
            city=data.get('city', ''),
            district=data.get('district', ''),
            entry_date=data.get('entry_date') or None,
            work_status=data.get('work_status', 2),
            status=data.get('status', 1),
            need_change_pwd=1,
            created_by=g.current_user_id
        )
        
        db_session.add(user)
        db_session.flush()
        
        if data.get('role_ids'):
            for role_id in data['role_ids']:
                user_role = SysUserRole(user_id=user.id, role_id=role_id)
                db_session.add(user_role)
        
        db_session.commit()
        
        return {'code': 0, 'message': '新增成功', 'data': {'id': user.id}}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:user_id>', methods=['PUT'])
@token_required
@permission_required('user:edit')
def update(user_id):
    """编辑员工"""
    try:
        user = db_session.query(SysUser).get(user_id)
        
        if not user or user.del_flag == 1:
            return {'code': 404, 'message': '员工不存在'}
        
        data = request.get_json()
        
        if data.get('real_name'):
            user.real_name = data['real_name']
        
        if data.get('user_code'):
            existing = db_session.query(SysUser).filter(
                SysUser.user_code == data['user_code'],
                SysUser.id != user_id
            ).first()
            if existing:
                return {'code': 400, 'message': '工号已存在'}
            user.user_code = data['user_code']
        
        if data.get('user_name'):
            existing = db_session.query(SysUser).filter(
                SysUser.user_name == data['user_name'],
                SysUser.id != user_id
            ).first()
            if existing:
                return {'code': 400, 'message': '用户名已存在'}
            user.user_name = data['user_name']
        
        if data.get('password'):
            user.password = hash_password(data['password'])
            user.need_change_pwd = 1
        
        if data.get('phone'):
            if not validate_phone(data['phone']):
                return {'code': 400, 'message': '手机号格式错误'}
            
            existing = db_session.query(SysUser).filter(
                SysUser.phone == data['phone'],
                SysUser.id != user_id
            ).first()
            if existing:
                return {'code': 400, 'message': '手机号已被使用'}
            
            user.phone = data['phone']
        
        if 'email' in data:
            user.email = data['email']
        
        if 'gender' in data:
            user.gender = data['gender']
        
        if 'id_card' in data:
            user.id_card = data['id_card']
        
        if 'dept_id' in data:
            from app.models.system import SysDept
            dept = db_session.query(SysDept).get(data['dept_id'])
            if dept:
                user.dept_id = dept.id
                user.dept_name = dept.dept_name
        
        if 'province' in data:
            user.province = data['province']
        
        if 'city' in data:
            user.city = data['city']
        
        if 'district' in data:
            user.district = data['district']
        
        if 'work_status' in data:
            user.work_status = data['work_status']
        
        if 'entry_date' in data:
            user.entry_date = data['entry_date'] or None
        
        if 'status' in data:
            user.status = data['status']
        
        if 'role_ids' in data:
            db_session.query(SysUserRole).filter(SysUserRole.user_id == user_id).delete()
            
            for role_id in data['role_ids']:
                user_role = SysUserRole(user_id=user_id, role_id=role_id)
                db_session.add(user_role)
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:user_id>', methods=['DELETE'])
@token_required
@permission_required('user:delete')
def delete(user_id):
    """删除员工"""
    try:
        user = db_session.query(SysUser).get(user_id)
        
        if not user:
            return {'code': 404, 'message': '员工不存在'}
        
        user.del_flag = 1
        user.status = 0
        
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:user_id>/reset-password', methods=['POST'])
@token_required
def reset_password(user_id):
    """重置密码"""
    try:
        user = db_session.query(SysUser).get(user_id)
        
        if not user:
            return {'code': 404, 'message': '员工不存在'}
        
        data = request.get_json() or {}
        new_password = data.get('new_password', '123456')
        
        user.password = hash_password(new_password)
        user.need_change_pwd = 1
        user.pwd_update_date = datetime.now().date()
        
        db_session.commit()
        
        return {'code': 0, 'message': '密码重置成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    """修改密码"""
    try:
        user_id = g.user_id
        user = db_session.query(SysUser).get(user_id)
        
        if not user:
            return {'code': 404, 'message': '用户不存在'}
        
        data = request.get_json()
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        
        if not old_password or not new_password:
            return {'code': 400, 'message': '旧密码和新密码不能为空'}
        
        from app.utils.auth import verify_password
        if not verify_password(old_password, user.password):
            return {'code': 400, 'message': '旧密码错误'}
        
        if len(new_password) < 6 or len(new_password) > 20:
            return {'code': 400, 'message': '密码长度需在6-20位之间'}
        
        user.password = hash_password(new_password)
        user.need_change_pwd = 0
        user.pwd_update_date = datetime.now().date()
        
        db_session.commit()
        
        return {'code': 0, 'message': '密码修改成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


def generate_user_code():
    """生成员工编号"""
    count = db_session.query(SysUser).count()
    return f"EMP{str(count + 1).zfill(6)}"


@bp.route('/<int:user_id>/projects', methods=['GET'])
@token_required
def get_user_projects(user_id):
    """获取员工负责的项目"""
    try:
        from app.models.case import Project
        from sqlalchemy import or_
        
        manager_projects = db_session.query(Project).filter(
            Project.manager_id == user_id,
            Project.del_flag == 0
        ).all()
        
        all_projects = db_session.query(Project).filter(
            Project.del_flag == 0,
            Project.member_ids.isnot(None)
        ).all()
        
        member_projects = []
        for p in all_projects:
            if p.member_ids and user_id in p.member_ids:
                member_projects.append(p)
        
        result = {
            'managerProjects': [{
                'id': p.id,
                'projectName': p.project_name,
                'projectStatus': p.project_status,
                'totalCases': p.total_cases,
                'startDate': p.start_date.isoformat() if p.start_date else None,
                'endDate': p.end_date.isoformat() if p.end_date else None
            } for p in manager_projects],
            'memberProjects': [{
                'id': p.id,
                'projectName': p.project_name,
                'projectStatus': p.project_status,
                'totalCases': p.total_cases,
                'startDate': p.start_date.isoformat() if p.start_date else None,
                'endDate': p.end_date.isoformat() if p.end_date else None
            } for p in member_projects]
        }
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/visitors', methods=['GET'])
@token_required
def get_visitors():
    """获取外访员列表"""
    try:
        from app.models.system import SysRole
        
        visitor_role = db_session.query(SysRole).filter(
            SysRole.role_code == 'visit_collector'
        ).first()
        
        if not visitor_role:
            return {'code': 0, 'data': []}
        
        user_ids = db_session.query(SysUserRole.user_id).filter(
            SysUserRole.role_id == visitor_role.id
        ).subquery()
        
        visitors = db_session.query(SysUser).filter(
            SysUser.id.in_(user_ids),
            SysUser.del_flag == 0,
            SysUser.status == 1
        ).all()
        
        result = [{
            'id': v.id,
            'realName': v.real_name,
            'phone': v.phone,
            'deptId': v.dept_id
        } for v in visitors]
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-create', methods=['POST'])
@token_required
@permission_required('user:add')
def batch_create():
    """批量创建员工"""
    try:
        data = request.get_json()
        users_data = data.get('users', [])
        
        if not users_data:
            return {'code': 400, 'message': '没有员工数据'}
        
        created_count = 0
        errors = []
        
        for idx, user_data in enumerate(users_data):
            try:
                if not user_data.get('real_name'):
                    errors.append(f"第{idx + 1}行: 姓名不能为空")
                    continue
                
                if not user_data.get('phone'):
                    errors.append(f"第{idx + 1}行: 手机号不能为空")
                    continue
                
                if not validate_phone(user_data.get('phone')):
                    errors.append(f"第{idx + 1}行: 手机号格式错误")
                    continue
                
                username = user_data.get('user_name') or user_data.get('phone')
                
                if db_session.query(SysUser).filter(SysUser.user_name == username).first():
                    errors.append(f"第{idx + 1}行: 用户名已存在")
                    continue
                
                if db_session.query(SysUser).filter(SysUser.phone == user_data.get('phone')).first():
                    errors.append(f"第{idx + 1}行: 手机号已被使用")
                    continue
                
                user_code = generate_user_code()
                
                from app.models.system import SysDept
                dept = None
                if user_data.get('dept_id'):
                    dept = db_session.query(SysDept).get(user_data['dept_id'])
                
                user = SysUser(
                    user_name=username,
                    password=hash_password('123456'),
                    real_name=user_data['real_name'],
                    user_code=user_code,
                    phone=user_data['phone'],
                    email=user_data.get('email', ''),
                    id_card=user_data.get('id_card', ''),
                    dept_id=user_data.get('dept_id'),
                    dept_name=dept.dept_name if dept else '',
                    status=user_data.get('status', 1),
                    need_change_pwd=1,
                    created_by=g.current_user_id
                )
                
                db_session.add(user)
                created_count += 1
                
            except Exception as e:
                errors.append(f"第{idx + 1}行: {str(e)}")
        
        db_session.commit()
        
        return {
            'code': 0,
            'message': f'成功创建 {created_count} 名员工',
            'data': {
                'created': created_count,
                'errors': errors
            }
        }
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-delete', methods=['POST'])
@token_required
@permission_required('user:delete')
def batch_delete():
    """批量删除员工"""
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        
        if not user_ids:
            return {'code': 400, 'message': '请选择要删除的员工'}
        
        deleted_count = 0
        for user_id in user_ids:
            user = db_session.query(SysUser).get(user_id)
            if user and user.del_flag == 0:
                user.del_flag = 1
                user.status = 0
                deleted_count += 1
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功删除 {deleted_count} 名员工'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-update-status', methods=['POST'])
@token_required
@permission_required('user:edit')
def batch_update_status():
    """批量更新员工状态"""
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        status = data.get('status')
        
        if not user_ids:
            return {'code': 400, 'message': '请选择要操作的员工'}
        
        if status is None:
            return {'code': 400, 'message': '状态不能为空'}
        
        updated_count = 0
        for user_id in user_ids:
            user = db_session.query(SysUser).get(user_id)
            if user and user.del_flag == 0:
                user.status = status
                updated_count += 1
        
        db_session.commit()
        
        action = '启用' if status == 1 else '停用'
        return {'code': 0, 'message': f'成功{action} {updated_count} 名员工'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/batch-assign-role', methods=['POST'])
@token_required
@permission_required('user:edit')
def batch_assign_role():
    """批量分配角色"""
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        role_ids = data.get('role_ids', [])
        mode = data.get('mode', 'replace')
        
        if not user_ids:
            return {'code': 400, 'message': '请选择要操作的员工'}
        
        if not role_ids:
            return {'code': 400, 'message': '请选择要分配的角色'}
        
        updated_count = 0
        
        for user_id in user_ids:
            user = db_session.query(SysUser).get(user_id)
            if not user or user.del_flag == 1:
                continue
            
            if mode == 'replace':
                db_session.query(SysUserRole).filter(
                    SysUserRole.user_id == user_id
                ).delete()
                
                for role_id in role_ids:
                    user_role = SysUserRole(user_id=user_id, role_id=role_id)
                    db_session.add(user_role)
            
            elif mode == 'append':
                existing_role_ids = [r[0] for r in db_session.query(SysUserRole.role_id).filter(
                    SysUserRole.user_id == user_id
                ).all()]
                
                for role_id in role_ids:
                    if role_id not in existing_role_ids:
                        user_role = SysUserRole(user_id=user_id, role_id=role_id)
                        db_session.add(user_role)
            
            updated_count += 1
        
        db_session.commit()
        
        return {'code': 0, 'message': f'成功为 {updated_count} 名员工分配角色'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:user_id>/history', methods=['GET'])
@token_required
def get_user_history(user_id):
    """获取员工变更历史"""
    try:
        from app.models.system import SysUserHistory
        
        history = db_session.query(SysUserHistory).filter(
            SysUserHistory.user_id == user_id
        ).order_by(SysUserHistory.created_at.desc()).limit(50).all()
        
        result = [{
            'id': h.id,
            'fieldName': h.field_name,
            'oldValue': h.old_value or '-',
            'newValue': h.new_value or '-',
            'operatorName': h.operator_name,
            'createdAt': h.created_at.strftime('%Y-%m-%d %H:%M:%S') if h.created_at else '-',
            'remark': h.remark or ''
        } for h in history]
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}
