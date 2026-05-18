from functools import wraps
from flask import jsonify
import traceback
from app.utils.logger import log_error


class BusinessException(Exception):
    def __init__(self, code=500, message='业务异常', data=None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(message)


class ValidationError(Exception):
    def __init__(self, message='数据验证失败', field=None):
        self.message = message
        self.field = field
        super().__init__(message)


class AuthError(Exception):
    def __init__(self, code=401, message='认证失败'):
        self.code = code
        self.message = message
        super().__init__(message)


class NotFoundError(Exception):
    def __init__(self, message='资源不存在'):
        self.message = message
        super().__init__(message)


class PermissionError(Exception):
    def __init__(self, message='没有操作权限'):
        self.message = message
        super().__init__(message)


def handle_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            
            if isinstance(result, dict):
                if 'code' not in result:
                    result['code'] = 0
                if 'message' not in result:
                    result['message'] = 'success'
            elif result is None:
                result = {'code': 0, 'message': 'success'}
            
            return result
            
        except AuthError as e:
            return {'code': e.code, 'message': e.message}
            
        except PermissionError as e:
            return {'code': 403, 'message': e.message}
            
        except NotFoundError as e:
            return {'code': 404, 'message': e.message}
            
        except ValidationError as e:
            return {
                'code': 400,
                'message': e.message,
                'data': {'field': e.field} if e.field else None
            }
            
        except BusinessException as e:
            return {
                'code': e.code,
                'message': e.message,
                'data': e.data
            }
            
        except Exception as e:
            error_trace = traceback.format_exc()
            log_error(f'未处理的异常: {error_trace}', module='error_handler')
            
            return {
                'code': 500,
                'message': '服务器内部错误',
                'data': {
                    'error': str(e),
                    'trace': error_trace if True else None
                }
            }
    
    return wrapper


def validate_required(data, fields):
    missing = []
    for field in fields:
        if field not in data or data[field] is None or data[field] == '':
            missing.append(field)
    
    if missing:
        raise ValidationError(f'必填字段缺失: {", ".join(missing)}', missing[0])


def validate_positive(value, field_name):
    try:
        num = float(value)
        if num <= 0:
            raise ValidationError(f'{field_name}必须大于0', field_name)
        return num
    except (TypeError, ValueError):
        raise ValidationError(f'{field_name}必须是有效的数字', field_name)


def validate_length(value, field_name, min_len=None, max_len=None):
    if value is None:
        return
    
    length = len(str(value))
    
    if min_len is not None and length < min_len:
        raise ValidationError(f'{field_name}长度不能小于{min_len}', field_name)
    
    if max_len is not None and length > max_len:
        raise ValidationError(f'{field_name}长度不能超过{max_len}', field_name)


def validate_in_list(value, field_name, valid_list):
    if value not in valid_list:
        raise ValidationError(f'{field_name}的值无效', field_name)


def validate_phone(phone, field_name='手机号'):
    import re
    if phone and not re.match(r'^1[3-9]\d{9}$', str(phone)):
        raise ValidationError(f'{field_name}格式不正确', field_name)


def validate_id_card(id_card, field_name='身份证号'):
    import re
    if id_card:
        if not re.match(r'^\d{17}[\dXx]$', str(id_card)):
            raise ValidationError(f'{field_name}格式不正确', field_name)


def validate_email(email, field_name='邮箱'):
    import re
    if email:
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', str(email)):
            raise ValidationError(f'{field_name}格式不正确', field_name)


def success_response(data=None, message='操作成功'):
    response = {'code': 0, 'message': message}
    if data is not None:
        response['data'] = data
    return response


def error_response(message='操作失败', code=500, data=None):
    response = {'code': code, 'message': message}
    if data is not None:
        response['data'] = data
    return response


def page_response(list_data, total, page=1, page_size=20, message='success'):
    return {
        'code': 0,
        'message': message,
        'data': {
            'list': list_data,
            'total': total,
            'page': page,
            'pageSize': page_size
        }
    }


def mask_phone(phone):
    """手机号脱敏"""
    if not phone:
        return phone
    phone_str = str(phone)
    if len(phone_str) < 7:
        return phone_str
    return phone_str[:3] + '****' + phone_str[-4:]


def mask_id_card(id_card):
    """身份证号脱敏"""
    if not id_card:
        return id_card
    id_str = str(id_card)
    if len(id_str) < 8:
        return id_str
    return id_str[:4] + '**********' + id_str[-4:]


def mask_bank_card(card_no):
    """银行卡号脱敏"""
    if not card_no:
        return card_no
    card_str = str(card_no)
    if len(card_str) < 8:
        return card_str
    return card_str[:4] + '****' + card_str[-4:]


def mask_name(name):
    """姓名脱敏"""
    if not name:
        return name
    name_str = str(name)
    if len(name_str) == 2:
        return name_str[0] + '*'
    elif len(name_str) >= 3:
        return name_str[0] + '*' * (len(name_str) - 2) + name_str[-1]
    return name_str


def mask_address(address):
    """地址脱敏"""
    if not address:
        return address
    addr_str = str(address)
    if len(addr_str) < 10:
        return addr_str[:3] + '***'
    return addr_str[:6] + '***' + addr_str[-3:]


def mask_data(data, fields_to_mask):
    """
    批量脱敏数据
    data: 字典或字典列表
    fields_to_mask: {'field_name': 'mask_type'} 
                   mask_type: phone, id_card, bank_card, name, address
    """
    if isinstance(data, list):
        return [mask_data(item, fields_to_mask) for item in data]
    
    if not isinstance(data, dict):
        return data
    
    result = data.copy()
    for field, mask_type in fields_to_mask.items():
        if field in result and result[field]:
            if mask_type == 'phone':
                result[field] = mask_phone(result[field])
            elif mask_type == 'id_card':
                result[field] = mask_id_card(result[field])
            elif mask_type == 'bank_card':
                result[field] = mask_bank_card(result[field])
            elif mask_type == 'name':
                result[field] = mask_name(result[field])
            elif mask_type == 'address':
                result[field] = mask_address(result[field])
    
    return result
