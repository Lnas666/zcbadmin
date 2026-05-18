from flask import Blueprint, request, g
from app import db
from app.models.system import SysPost
from app.utils.auth import token_required, permission_required, paginate_query

bp = Blueprint('post', __name__)


@bp.route('/list', methods=['GET'])
@token_required
def get_list():
    """获取岗位列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db.session.query(SysPost)
        
        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(
                (SysPost.post_name.like(f'%{keyword}%')) |
                (SysPost.post_code.like(f'%{keyword}%'))
            )
        
        status = request.args.get('status')
        if status:
            query = query.filter(SysPost.status == status)
        
        query = query.order_by(SysPost.sort)
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:post_id>', methods=['GET'])
@token_required
def get_detail(post_id):
    """获取岗位详情"""
    try:
        post = db.session.query(SysPost).get(post_id)
        
        if not post:
            return {'code': 404, 'message': '岗位不存在'}
        
        result = post.to_dict()
        
        from app.models.system import SysPostRole
        role_ids = db.session.query(SysPostRole.role_id).filter(
            SysPostRole.post_id == post_id
        ).all()
        result['roleIds'] = [r[0] for r in role_ids]
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
@permission_required('post:add')
def create():
    """新增岗位"""
    try:
        data = request.get_json()
        
        if not data.get('post_name'):
            return {'code': 400, 'message': '岗位名称不能为空'}
        
        if not data.get('post_code'):
            return {'code': 400, 'message': '岗位编码不能为空'}
        
        if db.session.query(SysPost).filter(SysPost.post_code == data['post_code']).first():
            return {'code': 400, 'message': '岗位编码已存在'}
        
        post = SysPost(
            post_code=data['post_code'],
            post_name=data['post_name'],
            post_category=data.get('post_category', ''),
            dept_id=data.get('dept_id'),
            post_level=data.get('post_level', 1),
            sort=data.get('sort', 0),
            status=data.get('status', 1),
            remark=data.get('remark', '')
        )
        
        db.session.add(post)
        db.session.commit()
        
        return {'code': 0, 'message': '新增成功', 'data': {'id': post.id}}
    
    except Exception as e:
        db.session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:post_id>', methods=['PUT'])
@token_required
@permission_required('post:edit')
def update(post_id):
    """编辑岗位"""
    try:
        post = db.session.query(SysPost).get(post_id)
        
        if not post:
            return {'code': 404, 'message': '岗位不存在'}
        
        data = request.get_json()
        
        if data.get('post_name'):
            post.post_name = data['post_name']
        
        if 'post_category' in data:
            post.post_category = data['post_category']
        
        if 'dept_id' in data:
            post.dept_id = data['dept_id']
        
        if 'post_level' in data:
            post.post_level = data['post_level']
        
        if 'sort' in data:
            post.sort = data['sort']
        
        if 'status' in data:
            post.status = data['status']
        
        if 'remark' in data:
            post.remark = data['remark']
        
        db.session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    
    except Exception as e:
        db.session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:post_id>', methods=['DELETE'])
@token_required
@permission_required('post:delete')
def delete(post_id):
    """删除岗位"""
    try:
        post = db.session.query(SysPost).get(post_id)
        
        if not post:
            return {'code': 404, 'message': '岗位不存在'}
        
        from app.models.system import SysUser
        users = db.session.query(SysUser).filter(
            SysUser.post_id == post_id,
            SysUser.del_flag == 0
        ).count()
        
        if users > 0:
            return {'code': 400, 'message': '岗位下存在员工，不能删除'}
        
        db.session.delete(post)
        db.session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    
    except Exception as e:
        db.session.rollback()
        return {'code': 400, 'message': str(e)}
