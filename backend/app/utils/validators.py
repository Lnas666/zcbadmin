import re
from datetime import datetime


def validate_phone(phone):
    """验证手机号"""
    if not phone:
        return False
    return bool(re.match(r'^1[3-9]\d{9}$', phone))


def validate_email(email):
    """验证邮箱"""
    if not email:
        return True
    return bool(re.match(r'^[\w-]+(\.[\w-]+)*@[\w-]+(\.[\w-]+)+$', email))


def validate_id_card(id_card):
    """验证身份证号"""
    if not id_card:
        return True
    
    if len(id_card) not in [15, 18]:
        return False
    
    pattern = r'^[1-9]\d{5}(19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
    return bool(re.match(pattern, id_card))


def validate_username(username):
    """验证用户名"""
    if not username:
        return False
    if len(username) < 4 or len(username) > 20:
        return False
    return bool(re.match(r'^[a-zA-Z][a-zA-Z0-9_]+$', username))


def format_datetime(dt):
    """格式化日期时间"""
    if not dt:
        return None
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def format_date(dt):
    """格式化日期"""
    if not dt:
        return None
    return dt.strftime('%Y-%m-%d')


def parse_date(date_str):
    """解析日期字符串"""
    if not date_str:
        return None
    
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date()
    except:
        return None


def parse_datetime(datetime_str):
    """解析日期时间字符串"""
    if not datetime_str:
        return None
    
    try:
        return datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
    except:
        try:
            return datetime.strptime(datetime_str, '%Y-%m-%dT%H:%M:%S')
        except:
            return None


def mask_phone(phone):
    """手机号脱敏"""
    if not phone or len(phone) != 11:
        return phone
    return phone[:3] + '****' + phone[7:]


def mask_id_card(id_card):
    """身份证号脱敏"""
    if not id_card or len(id_card) not in [15, 18]:
        return id_card
    return id_card[:6] + '********' + id_card[-4:]


def calculate_age(birthday):
    """计算年龄"""
    if not birthday:
        return None
    
    today = datetime.now().date()
    age = today.year - birthday.year
    
    if (today.month, today.day) < (birthday.month, birthday.day):
        age -= 1
    
    return age


def get_work_status_text(status):
    """获取在职状态文本"""
    status_map = {
        1: '在职',
        2: '试用期',
        3: '实习',
        4: '离职'
    }
    return status_map.get(status, '未知')


def get_case_status_text(status):
    """获取案件状态文本"""
    status_map = {
        0: '待分配',
        1: '催收中',
        2: '已回款',
        3: '诉讼中',
        4: '已结案',
        5: '坏账'
    }
    return status_map.get(status, '未知')
