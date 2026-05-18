from flask import Blueprint, request, g
from app import db_session
from app.models.system import SysDictType, SysDictData
from app.utils.auth import token_required, paginate_query

bp = Blueprint('dict', __name__)

@bp.route('/type/list', methods=['GET'])
@token_required
def get_type_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(SysDictType)
        
        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(
                (SysDictType.dict_name.like(f'%{keyword}%')) |
                (SysDictType.dict_type.like(f'%{keyword}%'))
            )
        
        status = request.args.get('status')
        if status is not None:
            query = query.filter(SysDictType.status == int(status))
        
        query = query.order_by(SysDictType.id.desc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/type/<int:type_id>', methods=['GET'])
@token_required
def get_type_detail(type_id):
    try:
        dict_type = db_session.query(SysDictType).get(type_id)
        
        if not dict_type:
            return {'code': 404, 'message': '字典类型不存在'}
        
        return {'code': 0, 'data': dict_type.to_dict()}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/type/create', methods=['POST'])
@token_required
def create_type():
    try:
        data = request.get_json()
        
        existing = db_session.query(SysDictType).filter(
            SysDictType.dict_type == data.get('dictType')
        ).first()
        if existing:
            return {'code': 400, 'message': '字典类型已存在'}
        
        dict_type = SysDictType(
            dict_name=data.get('dictName'),
            dict_type=data.get('dictType'),
            status=data.get('status', 1),
            remark=data.get('remark', ''),
            created_by=g.current_user_id
        )
        
        db_session.add(dict_type)
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功', 'data': dict_type.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/type/update/<int:type_id>', methods=['PUT'])
@token_required
def update_type(type_id):
    try:
        dict_type = db_session.query(SysDictType).get(type_id)
        
        if not dict_type:
            return {'code': 404, 'message': '字典类型不存在'}
        
        data = request.get_json()
        
        if data.get('dictName'):
            dict_type.dict_name = data.get('dictName')
        if data.get('status') is not None:
            dict_type.status = data.get('status')
        if data.get('remark') is not None:
            dict_type.remark = data.get('remark')
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/type/delete/<int:type_id>', methods=['DELETE'])
@token_required
def delete_type(type_id):
    try:
        dict_type = db_session.query(SysDictType).get(type_id)
        
        if not dict_type:
            return {'code': 404, 'message': '字典类型不存在'}
        
        db_session.query(SysDictData).filter(SysDictData.dict_type == dict_type.dict_type).delete()
        
        db_session.delete(dict_type)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/data/list', methods=['GET'])
@token_required
def get_data_list():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        query = db_session.query(SysDictData)
        
        dict_type = request.args.get('dictType')
        if dict_type:
            query = query.filter(SysDictData.dict_type == dict_type)
        
        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(
                (SysDictData.dict_label.like(f'%{keyword}%')) |
                (SysDictData.dict_value.like(f'%{keyword}%'))
            )
        
        status = request.args.get('status')
        if status is not None:
            query = query.filter(SysDictData.status == int(status))
        
        query = query.order_by(SysDictData.dict_sort.asc(), SysDictData.id.asc())
        
        result = paginate_query(query, page, per_page)
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/data/<int:data_id>', methods=['GET'])
@token_required
def get_data_detail(data_id):
    try:
        dict_data = db_session.query(SysDictData).get(data_id)
        
        if not dict_data:
            return {'code': 404, 'message': '字典数据不存在'}
        
        return {'code': 0, 'data': dict_data.to_dict()}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/data/create', methods=['POST'])
@token_required
def create_data():
    try:
        data = request.get_json()
        
        dict_data = SysDictData(
            dict_type=data.get('dictType'),
            dict_label=data.get('dictLabel'),
            dict_value=data.get('dictValue'),
            dict_sort=data.get('dictSort', 0),
            css_class=data.get('cssClass', ''),
            list_class=data.get('listClass', ''),
            is_default=data.get('isDefault', 0),
            status=data.get('status', 1),
            remark=data.get('remark', ''),
            created_by=g.current_user_id
        )
        
        db_session.add(dict_data)
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功', 'data': dict_data.to_dict()}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/data/update/<int:data_id>', methods=['PUT'])
@token_required
def update_data(data_id):
    try:
        dict_data = db_session.query(SysDictData).get(data_id)
        
        if not dict_data:
            return {'code': 404, 'message': '字典数据不存在'}
        
        data = request.get_json()
        
        if data.get('dictLabel'):
            dict_data.dict_label = data.get('dictLabel')
        if data.get('dictValue'):
            dict_data.dict_value = data.get('dictValue')
        if data.get('dictSort') is not None:
            dict_data.dict_sort = data.get('dictSort')
        if data.get('cssClass') is not None:
            dict_data.css_class = data.get('cssClass')
        if data.get('listClass') is not None:
            dict_data.list_class = data.get('listClass')
        if data.get('isDefault') is not None:
            dict_data.is_default = data.get('isDefault')
        if data.get('status') is not None:
            dict_data.status = data.get('status')
        if data.get('remark') is not None:
            dict_data.remark = data.get('remark')
        
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/data/delete/<int:data_id>', methods=['DELETE'])
@token_required
def delete_data(data_id):
    try:
        dict_data = db_session.query(SysDictData).get(data_id)
        
        if not dict_data:
            return {'code': 404, 'message': '字典数据不存在'}
        
        db_session.delete(dict_data)
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/data/by-type/<dict_type>', methods=['GET'])
def get_data_by_type(dict_type):
    try:
        items = db_session.query(SysDictData).filter(
            SysDictData.dict_type == dict_type,
            SysDictData.status == 1
        ).order_by(SysDictData.dict_sort.asc()).all()
        
        return {'code': 0, 'data': [item.to_dict() for item in items]}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/data/all', methods=['GET'])
def get_all_dict():
    try:
        types = db_session.query(SysDictType).filter(SysDictType.status == 1).all()
        
        result = {}
        for t in types:
            items = db_session.query(SysDictData).filter(
                SysDictData.dict_type == t.dict_type,
                SysDictData.status == 1
            ).order_by(SysDictData.dict_sort.asc()).all()
            
            result[t.dict_type] = [item.to_dict() for item in items]
        
        return {'code': 0, 'data': result}
    except Exception as e:
        return {'code': 400, 'message': str(e)}
