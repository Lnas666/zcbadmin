import bcrypt
import jwt
import re
import uuid
from datetime import datetime, timedelta
from functools import wraps
from flask import request, g, current_app
from app.utils.logger import log_error, log_debug


def hash_password(password):
    """加密密码"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password, hashed_password):
    """验证密码"""
    try:
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception as e:
        log_error(f"密码验证失败: {e}", module='auth')
        return False


def generate_token(user_id, token_type='access'):
    """生成Token"""
    if token_type == 'access':
        expire = datetime.utcnow() + current_app.config['JWT_ACCESS_TOKEN_EXPIRES']
    elif token_type == 'refresh':
        expire = datetime.utcnow() + current_app.config['JWT_REFRESH_TOKEN_EXPIRES']
    else:
        expire = datetime.utcnow() + timedelta(minutes=30)
    
    payload = {
        'user_id': user_id,
        'type': token_type,
        'exp': expire,
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')


def decode_token(token):
    """解码Token"""
    try:
        payload = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def check_password_strength(password):
    """检查密码强度"""
    strength = 0
    
    if len(password) >= 8:
        strength += 1
    if len(password) >= 12:
        strength += 1
    if re.search(r'[A-Z]', password):
        strength += 1
    if re.search(r'[a-z]', password):
        strength += 1
    if re.search(r'\d', password):
        strength += 1
    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        strength += 1
    
    if strength <= 2:
        return 1
    elif strength <= 4:
        return 2
    else:
        return 3


def generate_uuid():
    """生成UUID"""
    return str(uuid.uuid4())


def generate_case_no(project_code, sequence):
    """生成案件编号"""
    date_str = datetime.now().strftime('%Y%m%d')
    return f"{project_code}{date_str}{str(sequence).zfill(6)}"


def generate_payment_no(sequence):
    """生成回款编号"""
    date_str = datetime.now().strftime('%Y%m%d%H%M%S')
    return f"PAY{date_str}{str(sequence).zfill(4)}"


def token_required(f):
    """Token认证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return {'code': 401, 'message': '未登录或登录已过期'}, 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        payload = decode_token(token)
        
        if not payload:
            return {'code': 401, 'message': 'Token无效或已过期'}, 401
        
        if payload.get('type') != 'access':
            return {'code': 401, 'message': 'Token类型错误'}, 401
        
        g.current_user_id = payload.get('user_id')
        g.token = token
        
        try:
            from app import db_session
            from app.models.system import SysUser
            user = db_session.query(SysUser).get(g.current_user_id)
            if user:
                g.current_user_name = user.real_name or user.user_name
            else:
                g.current_user_name = ''
        except Exception as e:
            log_error(f"获取用户信息失败: {e}", module='auth')
            g.current_user_name = ''
        
        return f(*args, **kwargs)
    
    return decorated


def permission_required(permission_code):
    """权限检查装饰器"""
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated(*args, **kwargs):
            from app.services.auth_service import AuthService
            
            user_id = g.current_user_id
            log_debug(f"permission_required: user_id={user_id}, permission_code={permission_code}", module='auth')
            
            is_super = AuthService.is_super_admin(user_id)
            log_debug(f"is_super_admin result: {is_super}", module='auth')
            
            if is_super:
                return f(*args, **kwargs)
            
            has_perm = AuthService.check_permission(user_id, permission_code)
            log_debug(f"check_permission result: {has_perm}", module='auth')
            
            if not has_perm:
                return {'code': 403, 'message': '无权限访问'}, 403
            
            return f(*args, **kwargs)
        
        return decorated
    
    return decorator


def paginate_query(query, page=1, per_page=20):
    """分页查询"""
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    total_pages = (total + per_page - 1) // per_page
    
    return {
        'items': [item.to_dict() for item in items],
        'total': total,
        'page': page,
        'perPage': per_page,
        'totalPages': total_pages
    }
