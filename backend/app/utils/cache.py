import json
import functools
import logging
from datetime import datetime
from app import redis_client

logger = logging.getLogger(__name__)


class CacheService:
    
    @staticmethod
    def get(key):
        if not redis_client:
            return None
        try:
            value = redis_client.get(key)
            if value:
                try:
                    return json.loads(value)
                except:
                    return value
            return None
        except Exception as e:
            logger.error(f'缓存获取失败: {e}')
            return None
    
    @staticmethod
    def set(key, value, expire=3600):
        if not redis_client:
            return False
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            redis_client.setex(key, expire, value)
            return True
        except Exception as e:
            logger.error(f'缓存设置失败: {e}')
            return False
    
    @staticmethod
    def delete(key):
        if not redis_client:
            return False
        try:
            redis_client.delete(key)
            return True
        except Exception as e:
            logger.error(f'缓存删除失败: {e}')
            return False
    
    @staticmethod
    def delete_pattern(pattern):
        if not redis_client:
            return 0
        try:
            keys = redis_client.keys(pattern)
            if keys:
                return redis_client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f'批量删除缓存失败: {e}')
            return 0
    
    @staticmethod
    def exists(key):
        if not redis_client:
            return False
        try:
            return redis_client.exists(key) > 0
        except:
            return False
    
    @staticmethod
    def incr(key, amount=1):
        if not redis_client:
            return None
        try:
            return redis_client.incrby(key, amount)
        except Exception as e:
            logger.error(f'缓存递增失败: {e}')
            return None
    
    @staticmethod
    def expire(key, seconds):
        if not redis_client:
            return False
        try:
            redis_client.expire(key, seconds)
            return True
        except:
            return False
    
    @staticmethod
    def ttl(key):
        if not redis_client:
            return -1
        try:
            return redis_client.ttl(key)
        except:
            return -1


def cache(key_template, expire=3600, key_params=None):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = key_template
            if key_params:
                params = {}
                if kwargs:
                    params.update(kwargs)
                if args and key_params:
                    for i, param in enumerate(key_params):
                        if i < len(args):
                            params[param] = args[i]
                cache_key = key_template.format(**params)
            
            cached_value = CacheService.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            result = func(*args, **kwargs)
            
            if result is not None:
                CacheService.set(cache_key, result, expire)
            
            return result
        return wrapper
    return decorator


def cache_clear(key_pattern):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            CacheService.delete_pattern(key_pattern)
            return result
        return wrapper
    return decorator


class CaseCache:
    
    CACHE_PREFIX = 'case:'
    EXPIRE_TIME = 1800
    
    @staticmethod
    def get_case(case_id):
        key = f'{CaseCache.CACHE_PREFIX}detail:{case_id}'
        return CacheService.get(key)
    
    @staticmethod
    def set_case(case_id, data):
        key = f'{CaseCache.CACHE_PREFIX}detail:{case_id}'
        CacheService.set(key, data, CaseCache.EXPIRE_TIME)
    
    @staticmethod
    def delete_case(case_id):
        key = f'{CaseCache.CACHE_PREFIX}detail:{case_id}'
        CacheService.delete(key)
    
    @staticmethod
    def get_case_list(project_id, page, status):
        key = f'{CaseCache.CACHE_PREFIX}list:{project_id}:{status}:{page}'
        return CacheService.get(key)
    
    @staticmethod
    def set_case_list(project_id, page, status, data):
        key = f'{CaseCache.CACHE_PREFIX}list:{project_id}:{status}:{page}'
        CacheService.set(key, data, 300)
    
    @staticmethod
    def clear_project_cache(project_id):
        CacheService.delete_pattern(f'{CaseCache.CACHE_PREFIX}list:{project_id}:*')
    
    @staticmethod
    def clear_all_cache():
        CacheService.delete_pattern(f'{CaseCache.CACHE_PREFIX}*')


class UserCache:
    
    CACHE_PREFIX = 'user:'
    EXPIRE_TIME = 3600
    
    @staticmethod
    def get_user(user_id):
        key = f'{UserCache.CACHE_PREFIX}info:{user_id}'
        return CacheService.get(key)
    
    @staticmethod
    def set_user(user_id, data):
        key = f'{UserCache.CACHE_PREFIX}info:{user_id}'
        CacheService.set(key, data, UserCache.EXPIRE_TIME)
    
    @staticmethod
    def delete_user(user_id):
        key = f'{UserCache.CACHE_PREFIX}info:{user_id}'
        CacheService.delete(key)
    
    @staticmethod
    def get_user_permissions(user_id):
        key = f'{UserCache.CACHE_PREFIX}permissions:{user_id}'
        return CacheService.get(key)
    
    @staticmethod
    def set_user_permissions(user_id, permissions):
        key = f'{UserCache.CACHE_PREFIX}permissions:{user_id}'
        CacheService.set(key, permissions, UserCache.EXPIRE_TIME)
    
    @staticmethod
    def clear_user_cache(user_id):
        CacheService.delete(f'{UserCache.CACHE_PREFIX}info:{user_id}')
        CacheService.delete(f'{UserCache.CACHE_PREFIX}permissions:{user_id}')


class StatisticsCache:
    
    CACHE_PREFIX = 'stats:'
    EXPIRE_TIME = 600
    
    @staticmethod
    def get_dashboard_stats(user_id):
        key = f'{StatisticsCache.CACHE_PREFIX}dashboard:{user_id}'
        return CacheService.get(key)
    
    @staticmethod
    def set_dashboard_stats(user_id, data):
        key = f'{StatisticsCache.CACHE_PREFIX}dashboard:{user_id}'
        CacheService.set(key, data, StatisticsCache.EXPIRE_TIME)
    
    @staticmethod
    def get_project_stats(project_id):
        key = f'{StatisticsCache.CACHE_PREFIX}project:{project_id}'
        return CacheService.get(key)
    
    @staticmethod
    def set_project_stats(project_id, data):
        key = f'{StatisticsCache.CACHE_PREFIX}project:{project_id}'
        CacheService.set(key, data, StatisticsCache.EXPIRE_TIME)
    
    @staticmethod
    def clear_dashboard_cache():
        CacheService.delete_pattern(f'{StatisticsCache.CACHE_PREFIX}dashboard:*')
    
    @staticmethod
    def clear_project_cache(project_id):
        CacheService.delete(f'{StatisticsCache.CACHE_PREFIX}project:{project_id}')


class DictCache:
    
    CACHE_PREFIX = 'dict:'
    EXPIRE_TIME = 7200
    
    @staticmethod
    def get_dict_data(dict_type):
        key = f'{DictCache.CACHE_PREFIX}{dict_type}'
        return CacheService.get(key)
    
    @staticmethod
    def set_dict_data(dict_type, data):
        key = f'{DictCache.CACHE_PREFIX}{dict_type}'
        CacheService.set(key, data, DictCache.EXPIRE_TIME)
    
    @staticmethod
    def clear_dict_cache(dict_type=None):
        if dict_type:
            CacheService.delete(f'{DictCache.CACHE_PREFIX}{dict_type}')
        else:
            CacheService.delete_pattern(f'{DictCache.CACHE_PREFIX}*')


cache_service = CacheService()
