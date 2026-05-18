from flask import Blueprint, request, g
from app import db_session
from app.models.system import SysDept
from app.utils.auth import token_required, permission_required

bp = Blueprint('dept', __name__)


def generate_dept_code(parent_id=0):
    if parent_id:
        parent = db_session.query(SysDept).get(parent_id)
        if parent:
            children = db_session.query(SysDept).filter(
                SysDept.parent_id == parent_id,
                SysDept.del_flag == 0
            ).count()
            return f"{parent.dept_code}{str(children + 1).zfill(3)}"
    else:
        count = db_session.query(SysDept).filter(
            SysDept.parent_id == 0,
            SysDept.del_flag == 0
        ).count()
        return f"D{str(count + 1).zfill(3)}"
    return "D001"


@bp.route('/tree', methods=['GET'])
@token_required
def get_tree():
    try:
        depts = db_session.query(SysDept).filter(
            SysDept.del_flag == 0,
            SysDept.status == 1
        ).order_by(SysDept.sort).all()
        
        tree = build_dept_tree(depts, 0)
        
        return {'code': 0, 'data': tree}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    try:
        depts = db_session.query(SysDept).filter(
            SysDept.del_flag == 0
        ).order_by(SysDept.sort).all()
        
        return {'code': 0, 'data': [d.to_dict() for d in depts]}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:dept_id>', methods=['GET'])
@token_required
def get_detail(dept_id):
    try:
        dept = db_session.query(SysDept).get(dept_id)
        
        if not dept or dept.del_flag == 1:
            return {'code': 404, 'message': '部门不存在'}
        
        return {'code': 0, 'data': dept.to_dict()}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
def create():
    try:
        data = request.get_json()
        
        if not data.get('dept_name'):
            return {'code': 400, 'message': '部门名称不能为空'}
        
        parent_id = data.get('parent_id', 0)
        
        ancestors = '0'
        level = 1
        dept_path = data.get('dept_name')
        
        if parent_id:
            parent = db_session.query(SysDept).get(parent_id)
            if parent:
                ancestors = f"{parent.ancestors},{parent_id}"
                level = parent.level + 1
                dept_path = f"{parent.dept_path}/{data.get('dept_name')}"
        
        leader_id = data.get('leader_id')
        leader_name = ''
        if leader_id:
            from app.models.system import SysUser
            user = db_session.query(SysUser).get(leader_id)
            if user:
                leader_name = user.real_name
        
        dept_code = data.get('dept_code')
        if not dept_code:
            dept_code = generate_dept_code(parent_id)
        
        dept = SysDept(
            parent_id=parent_id,
            ancestors=ancestors,
            dept_name=data.get('dept_name'),
            dept_code=dept_code,
            dept_path=dept_path,
            level=level,
            sort=data.get('sort', 0),
            leader_id=leader_id,
            leader_name=leader_name,
            phone=data.get('phone', ''),
            email=data.get('email', ''),
            status=data.get('status', 1)
        )
        
        db_session.add(dept)
        db_session.commit()
        
        return {'code': 0, 'message': '新增成功', 'data': {'id': dept.id, 'deptCode': dept.dept_code}}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:dept_id>', methods=['PUT'])
@token_required
def update(dept_id):
    """编辑部门"""
    try:
        dept = db_session.query(SysDept).get(dept_id)
        
        if not dept or dept.del_flag == 1:
            return {'code': 404, 'message': '部门不存在'}
        
        data = request.get_json()
        
        if data.get('dept_name'):
            dept.dept_name = data['dept_name']
        
        if 'dept_code' in data:
            dept.dept_code = data['dept_code']
        
        if 'sort' in data:
            dept.sort = data['sort']
        
        if 'leader_id' in data:
            dept.leader_id = data['leader_id']
            if data['leader_id']:
                from app.models.system import SysUser
                user = db_session.query(SysUser).get(data['leader_id'])
                dept.leader_name = user.real_name if user else ''
            else:
                dept.leader_name = ''
        
        if 'phone' in data:
            dept.phone = data['phone']
        
        if 'email' in data:
            dept.email = data['email']
        
        if 'status' in data:
            dept.status = data['status']
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:dept_id>', methods=['DELETE'])
@token_required
def delete(dept_id):
    """删除部门"""
    try:
        dept = db_session.query(SysDept).get(dept_id)
        
        if not dept:
            return {'code': 404, 'message': '部门不存在'}
        
        children = db_session.query(SysDept).filter(
            SysDept.parent_id == dept_id,
            SysDept.del_flag == 0
        ).count()
        
        if children > 0:
            return {'code': 400, 'message': '存在子部门，不能删除'}
        
        from app.models.system import SysUser
        users = db_session.query(SysUser).filter(
            SysUser.dept_id == dept_id,
            SysUser.del_flag == 0
        ).count()
        
        if users > 0:
            return {'code': 400, 'message': '部门下存在员工，不能删除'}
        
        dept.del_flag = 1
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


def build_dept_tree(depts, parent_id):
    """构建部门树"""
    tree = []
    for dept in depts:
        if dept.parent_id == parent_id:
            node = dept.to_dict()
            node['children'] = build_dept_tree(depts, dept.id)
            tree.append(node)
    return sorted(tree, key=lambda x: x.get('sort', 0))


@bp.route('/<int:dept_id>/move', methods=['POST'])
@token_required
def move_dept(dept_id):
    """移动部门"""
    try:
        dept = db_session.query(SysDept).get(dept_id)
        
        if not dept or dept.del_flag == 1:
            return {'code': 404, 'message': '部门不存在'}
        
        data = request.get_json()
        new_parent_id = data.get('parent_id', 0)
        
        if new_parent_id == dept_id:
            return {'code': 400, 'message': '不能移动到自己下面'}
        
        if new_parent_id:
            new_parent = db_session.query(SysDept).get(new_parent_id)
            if not new_parent or new_parent.del_flag == 1:
                return {'code': 404, 'message': '目标部门不存在'}
            
            child_ids = get_all_child_ids(dept_id)
            if new_parent_id in child_ids:
                return {'code': 400, 'message': '不能移动到子部门下面'}
        
        old_parent_id = dept.parent_id
        dept.parent_id = new_parent_id
        
        if new_parent_id:
            new_parent = db_session.query(SysDept).get(new_parent_id)
            dept.ancestors = f"{new_parent.ancestors},{new_parent_id}"
            dept.level = new_parent.level + 1
            dept.dept_path = f"{new_parent.dept_path}/{dept.dept_name}"
        else:
            dept.ancestors = '0'
            dept.level = 1
            dept.dept_path = dept.dept_name
        
        update_children_info(dept_id, dept.ancestors, dept.level, dept.dept_path)
        
        db_session.commit()
        
        return {'code': 0, 'message': '部门移动成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


def get_all_child_ids(dept_id):
    """获取所有子部门ID"""
    child_ids = []
    children = db_session.query(SysDept).filter(
        SysDept.parent_id == dept_id,
        SysDept.del_flag == 0
    ).all()
    
    for child in children:
        child_ids.append(child.id)
        child_ids.extend(get_all_child_ids(child.id))
    
    return child_ids


def update_children_info(dept_id, ancestors, level, dept_path):
    """更新子部门信息"""
    children = db_session.query(SysDept).filter(
        SysDept.parent_id == dept_id,
        SysDept.del_flag == 0
    ).all()
    
    for child in children:
        child.ancestors = f"{ancestors},{dept_id}"
        child.level = level + 1
        child.dept_path = f"{dept_path}/{child.dept_name}"
        update_children_info(child.id, child.ancestors, child.level, child.dept_path)
