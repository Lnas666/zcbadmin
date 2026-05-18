from app import db_session
from app.models.system import SysUser, SysRole, SysMenu, SysUserRole, SysRoleMenu, SysLoginLog, SysUserOnline
from app.utils.auth import hash_password, verify_password, generate_token, decode_token
from datetime import datetime, timedelta
import uuid
import logging
from threading import Thread

logger = logging.getLogger(__name__)


def safe_redis(func, *args, **kwargs):
    """安全执行Redis操作"""
    from app import redis_client
    if not redis_client:
        return None
    try:
        if callable(func) and len(args) == 0 and len(kwargs) == 0:
            return func()
        return func(*args, **kwargs)
    except:
        return None


def async_save_online_user(user_id, user_name, real_name, token, login_info):
    """异步保存在线用户"""
    try:
        from app import db_session
        db_session.query(SysUserOnline).filter(
            SysUserOnline.user_id == user_id,
            SysUserOnline.status == 1
        ).update({'status': 0})
        
        session_id = str(uuid.uuid4())
        online = SysUserOnline(
            session_id=session_id,
            user_id=user_id,
            user_name=user_name,
            real_name=real_name,
            login_ip=login_info.get('ip'),
            login_location=login_info.get('location'),
            login_device=login_info.get('device'),
            login_browser=login_info.get('browser'),
            login_os=login_info.get('os'),
            login_time=datetime.now(),
            token=token,
            expire_time=datetime.now() + timedelta(hours=24),
            status=1,
            last_access_time=datetime.now()
        )
        db_session.add(online)
        db_session.commit()
    except Exception as e:
        logger.error(f"Error saving online user: {e}")


def async_record_login_log(user_id, user_name, real_name, login_info, token, status, msg=''):
    """异步记录登录日志"""
    try:
        from app import db_session
        log = SysLoginLog(
            user_id=user_id,
            user_name=user_name,
            real_name=real_name,
            login_type=1,
            login_ip=login_info.get('ip'),
            login_location=login_info.get('location'),
            login_device=login_info.get('device'),
            login_browser=login_info.get('browser'),
            login_os=login_info.get('os'),
            login_time=datetime.now(),
            status=0 if status == 'success' else 1,
            msg=msg if msg else ('登录成功' if status == 'success' else '登录失败')
        )
        db_session.add(log)
        db_session.commit()
    except Exception as e:
        logger.error(f"Error recording login log: {e}")


class AuthService:
    MAX_LOGIN_FAIL_COUNT = 5
    LOCK_DURATION = 30 * 60
    
    @staticmethod
    def login(username, password, login_info):
        """登录"""
        fail_count = 0
        
        try:
            from app import redis_client
            if redis_client:
                fail_count = redis_client.get(f"login_fail:{username}")
                fail_count = int(fail_count) if fail_count else 0
                
                if fail_count >= AuthService.MAX_LOGIN_FAIL_COUNT:
                    lock_time = redis_client.get(f"login_lock:{username}")
                    if lock_time:
                        lock_dt = datetime.fromisoformat(lock_time)
                        remaining = AuthService.LOCK_DURATION - (datetime.now() - lock_dt).total_seconds()
                        if remaining > 0:
                            raise Exception(f"账号已被锁定，请{int(remaining // 60)}分钟后再试")
                    else:
                        redis_client.delete(f"login_fail:{username}")
        except Exception as e:
            if '锁定' in str(e):
                raise
        
        user = db_session.query(SysUser).filter(
            SysUser.user_name == username,
            SysUser.del_flag == 0
        ).first()
        
        if not user:
            AuthService.record_login_fail(username, login_info)
            raise Exception("用户名或密码错误")
        
        if not verify_password(password, user.password):
            AuthService.record_login_fail(username, login_info, user.id)
            remaining = AuthService.MAX_LOGIN_FAIL_COUNT - fail_count - 1
            msg = f"用户名或密码错误，剩余{remaining}次机会"
            if remaining <= 0:
                msg = "登录失败次数过多，账号已被锁定30分钟"
            raise Exception(msg)
        
        if user.status != 1:
            raise Exception("账号已被禁用，请联系管理员")
        
        if user.work_status == 4:
            raise Exception("该员工已离职，账号无法使用")
        
        if user.pwd_expire_time and user.pwd_expire_time < datetime.now():
            temp_token = generate_token(user.id, 'temp')
            return {
                'need_change_pwd': True,
                'temp_token': temp_token,
                'msg': '密码已过期，请修改密码'
            }
        
        if user.need_change_pwd == 1:
            temp_token = generate_token(user.id, 'temp')
            return {
                'need_change_pwd': True,
                'temp_token': temp_token,
                'msg': '请修改初始密码'
            }
        
        token = generate_token(user.id, 'access')
        refresh_token = generate_token(user.id, 'refresh')
        
        user.login_ip = login_info.get('ip')
        user.login_date = datetime.now()
        user.pwd_error_count = 0
        user.pwd_lock_time = None
        db_session.commit()
        
        Thread(target=async_save_online_user, args=(
            user.id, user.user_name, user.real_name, token, login_info
        )).start()
        
        Thread(target=async_record_login_log, args=(
            user.id, user.user_name, user.real_name, login_info, token, 'success'
        )).start()
        
        safe_redis(lambda: redis_client.delete(f"login_fail:{username}"))
        safe_redis(lambda: redis_client.delete(f"login_lock:{username}"))
        
        return {
            'token': token,
            'refresh_token': refresh_token,
            'expire_time': (datetime.now() + timedelta(hours=24)).isoformat(),
            'user': {
                'id': user.id,
                'username': user.user_name,
                'realName': user.real_name,
                'avatar': user.avatar,
                'deptId': user.dept_id,
                'deptName': user.dept_name,
                'postId': user.post_id,
                'postName': user.post_name,
                'phone': user.phone,
                'email': user.email
            }
        }
    
    @staticmethod
    def logout(token):
        """退出登录"""
        payload = decode_token(token)
        if not payload:
            return True
        
        user_id = payload.get('user_id')
        
        db_session.query(SysUserOnline).filter(
            SysUserOnline.user_id == user_id,
            SysUserOnline.token == token
        ).update({'status': 0})
        
        db_session.commit()
        return True
    
    @staticmethod
    def get_user_info(user_id):
        """获取用户信息"""
        user = db_session.query(SysUser).get(user_id)
        if not user:
            return None
        
        roles = db_session.query(SysRole).join(
            SysUserRole, SysRole.id == SysUserRole.role_id
        ).filter(SysUserRole.user_id == user_id).all()
        
        return {
            'user': user.to_dict(),
            'roles': [r.to_dict() for r in roles]
        }
    
    @staticmethod
    def get_user_menus(user_id):
        """获取用户菜单"""
        if AuthService.is_super_admin(user_id):
            menus = db_session.query(SysMenu).filter(
                SysMenu.status == 1,
                SysMenu.menu_type.in_([0, 1, 2])
            ).order_by(SysMenu.sort).all()
        else:
            role_ids = db_session.query(SysUserRole.role_id).filter(
                SysUserRole.user_id == user_id
            ).all()
            role_ids = [r[0] for r in role_ids]
            
            if not role_ids:
                return []
            
            menu_ids = db_session.query(SysRoleMenu.menu_id).filter(
                SysRoleMenu.role_id.in_(role_ids)
            ).distinct().all()
            menu_ids = [m[0] for m in menu_ids]
            
            menus = db_session.query(SysMenu).filter(
                SysMenu.id.in_(menu_ids),
                SysMenu.status == 1,
                SysMenu.menu_type.in_([0, 1, 2])
            ).order_by(SysMenu.sort).all()
        
        return AuthService.build_menu_tree(menus, 0)
    
    @staticmethod
    def build_menu_tree(menus, parent_id):
        """构建菜单树"""
        tree = []
        for menu in menus:
            if menu.parent_id == parent_id:
                node = menu.to_dict()
                node['children'] = AuthService.build_menu_tree(menus, menu.id)
                tree.append(node)
        return sorted(tree, key=lambda x: x.get('sort', 0))
    
    @staticmethod
    def check_permission(user_id, permission_code):
        """检查权限"""
        if AuthService.is_super_admin(user_id):
            return True
        
        role_ids = db_session.query(SysUserRole.role_id).filter(
            SysUserRole.user_id == user_id
        ).all()
        role_ids = [r[0] for r in role_ids]
        
        if not role_ids:
            return False
        
        count = db_session.query(SysRoleMenu).join(
            SysMenu, SysRoleMenu.menu_id == SysMenu.id
        ).filter(
            SysRoleMenu.role_id.in_(role_ids),
            SysMenu.permission == permission_code,
            SysMenu.menu_type == 3
        ).count()
        
        return count > 0
    
    @staticmethod
    def is_super_admin(user_id):
        """是否超级管理员"""
        user = db_session.query(SysUser).get(user_id)
        if not user:
            return False
        
        if user.post_id == 1:
            return True
        
        role = db_session.query(SysRole).join(
            SysUserRole, SysRole.id == SysUserRole.role_id
        ).filter(
            SysUserRole.user_id == user_id,
            SysRole.role_code == 'super_admin'
        ).first()
        
        return role is not None
    
    @staticmethod
    def change_password(user_id, old_password, new_password):
        """修改密码"""
        user = db_session.query(SysUser).get(user_id)
        if not user:
            raise Exception("用户不存在")
        
        if not verify_password(old_password, user.password):
            raise Exception("旧密码错误")
        
        user.password = hash_password(new_password)
        user.need_change_pwd = 0
        user.pwd_expire_time = datetime.now() + timedelta(days=90)
        db_session.commit()
        
        return True
    
    @staticmethod
    def reset_password(user_id):
        """重置密码"""
        import random
        import string
        
        user = db_session.query(SysUser).get(user_id)
        if not user:
            raise Exception("用户不存在")
        
        chars = string.ascii_letters + string.digits + '!@#$%^&*'
        new_password = ''.join(random.choice(chars) for _ in range(12))
        
        user.password = hash_password(new_password)
        user.need_change_pwd = 1
        user.pwd_error_count = 0
        user.pwd_lock_time = None
        db_session.commit()
        
        return new_password
    
    @staticmethod
    def record_login_fail(username, login_info, user_id=None):
        """记录登录失败"""
        try:
            from app import redis_client
            if redis_client:
                key = f"login_fail:{username}"
                count = redis_client.incr(key)
                redis_client.expire(key, AuthService.LOCK_DURATION)
                
                if count >= AuthService.MAX_LOGIN_FAIL_COUNT:
                    lock_key = f"login_lock:{username}"
                    redis_client.set(lock_key, datetime.now().isoformat(), ex=AuthService.LOCK_DURATION)
        except:
            pass
        
        Thread(target=async_record_login_log, args=(
            user_id, username, '', login_info, None, 'fail', '密码错误'
        )).start()
    
    @staticmethod
    def save_online_user(user, token, login_info):
        """保存在线用户"""
        db_session.query(SysUserOnline).filter(
            SysUserOnline.user_id == user.id,
            SysUserOnline.status == 1
        ).update({'status': 0})
        
        session_id = str(uuid.uuid4())
        online = SysUserOnline(
            session_id=session_id,
            user_id=user.id,
            user_name=user.user_name,
            real_name=user.real_name,
            login_ip=login_info.get('ip'),
            login_location=login_info.get('location'),
            login_device=login_info.get('device'),
            login_browser=login_info.get('browser'),
            login_os=login_info.get('os'),
            login_time=datetime.now(),
            token=token,
            expire_time=datetime.now() + timedelta(hours=24),
            status=1,
            last_access_time=datetime.now()
        )
        db_session.add(online)
        db_session.commit()
    
    @staticmethod
    def record_login_log(user, login_info, token, status, msg=''):
        """记录登录日志"""
        if hasattr(user, 'id'):
            user_id = user.id
            user_name = user.user_name
            real_name = user.real_name
        else:
            user_id = user.get('id')
            user_name = user.get('user_name')
            real_name = user.get('real_name')
        
        log = SysLoginLog(
            user_id=user_id,
            user_name=user_name,
            real_name=real_name,
            login_type=1,
            login_ip=login_info.get('ip'),
            login_location=login_info.get('location'),
            login_device=login_info.get('device'),
            login_browser=login_info.get('browser'),
            login_os=login_info.get('os'),
            login_status=1 if status == 'success' else 2,
            login_msg=msg,
            login_time=datetime.now(),
            token=token
        )
        db_session.add(log)
        db_session.commit()
