import functools
import time
import json
from datetime import datetime
from flask import request, g
from app import db_session
from app.models.operation_log import OperationLog


BUSINESS_TYPE = {
    'OTHER': 0,
    'INSERT': 1,
    'UPDATE': 2,
    'DELETE': 3,
    'GRANT': 4,
    'EXPORT': 5,
    'IMPORT': 6,
    'FORCE': 7,
    'CLEAN': 8,
    'LOGIN': 9,
    'LOGOUT': 10
}


def get_client_ip():
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr or '127.0.0.1'


def get_user_agent():
    user_agent = request.headers.get('User-Agent', '')
    browser = 'Unknown'
    os = 'Unknown'
    
    if 'Chrome' in user_agent:
        browser = 'Chrome'
    elif 'Firefox' in user_agent:
        browser = 'Firefox'
    elif 'Safari' in user_agent:
        browser = 'Safari'
    elif 'Edge' in user_agent:
        browser = 'Edge'
    elif 'MSIE' in user_agent or 'Trident' in user_agent:
        browser = 'IE'
    
    if 'Windows' in user_agent:
        os = 'Windows'
    elif 'Mac' in user_agent:
        os = 'MacOS'
    elif 'Linux' in user_agent:
        os = 'Linux'
    elif 'Android' in user_agent:
        os = 'Android'
    elif 'iPhone' in user_agent or 'iPad' in user_agent:
        os = 'iOS'
    
    return browser, os


def operation_log(title, business_type='OTHER'):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            oper_ip = get_client_ip()
            request_method = request.method
            oper_url = request.path
            oper_param = None
            status = 0
            error_msg = None
            json_result = None
            
            try:
                if request_method in ['POST', 'PUT', 'DELETE']:
                    try:
                        oper_param = json.dumps(request.get_json(), ensure_ascii=False)[:2000]
                    except:
                        oper_param = str(request.get_data())[:2000]
                
                result = func(*args, **kwargs)
                
                if isinstance(result, tuple):
                    response_data = result[0]
                else:
                    response_data = result
                
                if isinstance(response_data, dict):
                    json_result = json.dumps(response_data, ensure_ascii=False)[:2000]
                    if response_data.get('code', 0) != 0:
                        status = 1
                        error_msg = response_data.get('message', '操作失败')
                
                return result
                
            except Exception as e:
                status = 1
                error_msg = str(e)[:500]
                raise
                
            finally:
                try:
                    cost_time = int((time.time() - start_time) * 1000)
                    user_info = getattr(g, 'user', None)
                    
                    log = OperationLog(
                        title=title,
                        business_type=BUSINESS_TYPE.get(business_type, 0),
                        method=f'{func.__module__}.{func.__name__}',
                        request_method=request_method,
                        operator_id=user_info.get('id') if user_info else None,
                        operator_name=user_info.get('realName') if user_info else '',
                        dept_name=user_info.get('deptName') if user_info else '',
                        oper_url=oper_url,
                        oper_ip=oper_ip,
                        oper_param=oper_param,
                        json_result=json_result,
                        status=status,
                        error_msg=error_msg,
                        cost_time=cost_time
                    )
                    
                    db_session.add(log)
                    db_session.commit()
                except Exception as e:
                    print(f'记录操作日志失败: {e}')
                    db_session.rollback()
        
        return wrapper
    return decorator


def record_login_log(user_id, user_name, status, msg):
    from app.models.operation_log import LoginLog
    
    ip_address = get_client_ip()
    browser, os = get_user_agent()
    
    login_log = LoginLog(
        user_id=user_id,
        user_name=user_name,
        ip_address=ip_address,
        browser=browser,
        os=os,
        status=status,
        msg=msg
    )
    
    try:
        db_session.add(login_log)
        db_session.commit()
    except Exception as e:
        print(f'记录登录日志失败: {e}')
        db_session.rollback()
