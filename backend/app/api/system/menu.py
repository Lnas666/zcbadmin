from flask import Blueprint, request, g
from app import db_session
from app.models.system import SysMenu
from app.utils.auth import token_required, permission_required

bp = Blueprint('menu', __name__)


@bp.route('/tree', methods=['GET'])
@token_required
def get_tree():
    try:
        menus = db_session.query(SysMenu).filter(
            SysMenu.status == 1
        ).order_by(SysMenu.sort).all()
        
        tree = build_menu_tree(menus, 0)
        
        return {'code': 0, 'data': tree}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    try:
        menus = db_session.query(SysMenu).order_by(SysMenu.sort).all()
        
        return {'code': 0, 'data': [m.to_dict() for m in menus]}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:menu_id>', methods=['GET'])
@token_required
def get_detail(menu_id):
    try:
        menu = db_session.query(SysMenu).get(menu_id)
        
        if not menu:
            return {'code': 404, 'message': '菜单不存在'}
        
        return {'code': 0, 'data': menu.to_dict()}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
@permission_required('menu:add')
def create():
    try:
        data = request.get_json()
        
        if not data.get('menu_name'):
            return {'code': 400, 'message': '菜单名称不能为空'}
        
        if data.get('menu_type') is None:
            return {'code': 400, 'message': '菜单类型不能为空'}
        
        menu = SysMenu(
            parent_id=data.get('parent_id', 0),
            menu_name=data['menu_name'],
            menu_code=data.get('menu_code', ''),
            menu_type=data['menu_type'],
            path=data.get('path', ''),
            component=data.get('component', ''),
            redirect=data.get('redirect', ''),
            permission=data.get('permission', ''),
            icon=data.get('icon', ''),
            sort=data.get('sort', 0),
            visible=data.get('visible', 1),
            status=data.get('status', 1),
            is_frame=data.get('is_frame', 0),
            is_cache=data.get('is_cache', 0),
            remark=data.get('remark', '')
        )
        
        db_session.add(menu)
        db_session.commit()
        
        return {'code': 0, 'message': '新增成功', 'data': {'id': menu.id}}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:menu_id>', methods=['PUT'])
@token_required
@permission_required('menu:edit')
def update(menu_id):
    try:
        menu = db_session.query(SysMenu).get(menu_id)
        
        if not menu:
            return {'code': 404, 'message': '菜单不存在'}
        
        data = request.get_json()
        
        if data.get('menu_name'):
            menu.menu_name = data['menu_name']
        
        if 'menu_code' in data:
            menu.menu_code = data['menu_code']
        
        if 'path' in data:
            menu.path = data['path']
        
        if 'component' in data:
            menu.component = data['component']
        
        if 'permission' in data:
            menu.permission = data['permission']
        
        if 'icon' in data:
            menu.icon = data['icon']
        
        if 'sort' in data:
            menu.sort = data['sort']
        
        if 'visible' in data:
            menu.visible = data['visible']
        
        if 'status' in data:
            menu.status = data['status']
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:menu_id>', methods=['DELETE'])
@token_required
@permission_required('menu:delete')
def delete(menu_id):
    try:
        menu = db_session.query(SysMenu).get(menu_id)
        
        if not menu:
            return {'code': 404, 'message': '菜单不存在'}
        
        children = db_session.query(SysMenu).filter(
            SysMenu.parent_id == menu_id
        ).count()
        
        if children > 0:
            return {'code': 400, 'message': '存在子菜单，不能删除'}
        
        from app.models.system import SysRoleMenu
        db_session.query(SysRoleMenu).filter(SysRoleMenu.menu_id == menu_id).delete()
        
        db_session.delete(menu)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


def build_menu_tree(menus, parent_id):
    tree = []
    for menu in menus:
        if menu.parent_id == parent_id:
            node = menu.to_dict()
            node['children'] = build_menu_tree(menus, menu.id)
            tree.append(node)
    return sorted(tree, key=lambda x: x.get('sort', 0))
