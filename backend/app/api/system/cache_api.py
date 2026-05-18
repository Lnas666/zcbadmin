from flask import Blueprint, request, g
from app.utils.auth import token_required
from app.utils.cache import CacheService, CaseCache, UserCache, StatisticsCache, DictCache

bp = Blueprint('cache', __name__, url_prefix='/api/cache')


@bp.route('/status', methods=['GET'])
@token_required
def get_cache_status():
    try:
        from app import redis_client
        
        if not redis_client:
            return {
                'code': 0,
                'message': 'success',
                'data': {
                    'enabled': False,
                    'message': 'Redis未配置'
                }
            }
        
        info = redis_client.info()
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'enabled': True,
                'connected_clients': info.get('connected_clients', 0),
                'used_memory_human': info.get('used_memory_human', '0B'),
                'total_keys': redis_client.dbsize(),
                'uptime_in_seconds': info.get('uptime_in_seconds', 0)
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/keys', methods=['GET'])
@token_required
def get_cache_keys():
    try:
        pattern = request.args.get('pattern', '*')
        
        from app import redis_client
        if not redis_client:
            return {'code': 0, 'message': 'success', 'data': []}
        
        keys = redis_client.keys(pattern)
        
        result = []
        for key in keys[:100]:
            ttl = redis_client.ttl(key)
            key_type = redis_client.type(key)
            result.append({
                'key': key,
                'type': key_type,
                'ttl': ttl
            })
        
        return {
            'code': 0,
            'message': 'success',
            'data': result
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/get/<path:key>', methods=['GET'])
@token_required
def get_cache_value(key):
    try:
        value = CacheService.get(key)
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'key': key,
                'value': value
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/delete/<path:key>', methods=['DELETE'])
@token_required
def delete_cache_key(key):
    try:
        success = CacheService.delete(key)
        
        if success:
            return {'code': 0, 'message': '删除成功'}
        else:
            return {'code': 404, 'message': '缓存不存在或Redis未配置'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/delete-pattern', methods=['DELETE'])
@token_required
def delete_cache_pattern():
    try:
        data = request.get_json()
        pattern = data.get('pattern', '*')
        
        count = CacheService.delete_pattern(pattern)
        
        return {
            'code': 0,
            'message': f'成功删除{count}个缓存'
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/clear/case', methods=['DELETE'])
@token_required
def clear_case_cache():
    try:
        CaseCache.clear_all_cache()
        return {'code': 0, 'message': '案件缓存已清空'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/clear/user/<int:user_id>', methods=['DELETE'])
@token_required
def clear_user_cache(user_id):
    try:
        UserCache.clear_user_cache(user_id)
        return {'code': 0, 'message': '用户缓存已清空'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/clear/dashboard', methods=['DELETE'])
@token_required
def clear_dashboard_cache():
    try:
        StatisticsCache.clear_dashboard_cache()
        return {'code': 0, 'message': '仪表盘缓存已清空'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/clear/dict', methods=['DELETE'])
@token_required
def clear_dict_cache():
    try:
        dict_type = request.args.get('type', None)
        DictCache.clear_dict_cache(dict_type)
        return {'code': 0, 'message': '字典缓存已清空'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/clear/all', methods=['DELETE'])
@token_required
def clear_all_cache():
    try:
        from app import redis_client
        if redis_client:
            redis_client.flushdb()
            return {'code': 0, 'message': '所有缓存已清空'}
        else:
            return {'code': 0, 'message': 'Redis未配置，无需清空'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}
