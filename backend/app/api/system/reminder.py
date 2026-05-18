from flask import Blueprint, request, jsonify, g
from app import db_session
from app.utils.auth import token_required
from app.utils.logger import log_error
from datetime import datetime, timedelta
import json

bp = Blueprint('reminder', __name__, url_prefix='/reminder')

@bp.route('/list', methods=['GET'])
@token_required
def get_reminder_list():
    """获取提醒列表"""
    try:
        user_id = request.args.get('userId') or g.user_id
        reminder_type = request.args.get('type', '')
        is_read = request.args.get('isRead', '')
        
        where_clause = "WHERE user_id = :uid"
        params = {'uid': user_id}
        
        if reminder_type:
            where_clause += " AND reminder_type = :rtype"
            params['rtype'] = reminder_type
        
        if is_read != '':
            where_clause += " AND is_read = :is_read"
            params['is_read'] = int(is_read)
        
        result = db_session.execute(
            f"""SELECT * FROM reminder 
                {where_clause}
                ORDER BY created_at DESC
                LIMIT 100""",
            params
        )
        
        reminder_list = []
        for row in result:
            reminder_list.append({
                'id': row.id,
                'reminderType': row.reminder_type,
                'title': row.title,
                'content': row.content,
                'caseId': row.case_id,
                'caseNo': row.case_no,
                'isRead': bool(row.is_read),
                'createdAt': row.created_at.strftime('%Y-%m-%d %H:%M:%S') if row.created_at else None
            })
        
        return {'code': 0, 'data': reminder_list}
    except Exception as e:
        return {'code': 400, 'message': str(e)}

@bp.route('/unread-count', methods=['GET'])
@token_required
def get_unread_count():
    """获取未读提醒数量"""
    try:
        user_id = request.args.get('userId') or g.user_id
        
        result = db_session.execute(
            """SELECT reminder_type, COUNT(*) as count 
               FROM reminder 
               WHERE user_id = :uid AND is_read = 0 
               GROUP BY reminder_type""",
            {'uid': user_id}
        )
        
        count_map = {}
        total = 0
        for row in result:
            count_map[row.reminder_type] = row.count
            total += row.count
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'follow': count_map.get('follow', 0),
                'payment': count_map.get('payment', 0),
                'assign': count_map.get('assign', 0),
                'lawsuit': count_map.get('lawsuit', 0)
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}

@bp.route('/read/<int:reminder_id>', methods=['PUT'])
@token_required
def mark_as_read(reminder_id):
    """标记提醒为已读"""
    try:
        db_session.execute(
            "UPDATE reminder SET is_read = 1, read_at = :rtime WHERE id = :id",
            {'id': reminder_id, 'rtime': datetime.now()}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '标记成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/read-all', methods=['PUT'])
@token_required
def mark_all_as_read():
    """标记所有提醒为已读"""
    try:
        user_id = request.args.get('userId') or g.user_id
        reminder_type = request.args.get('type', '')
        
        where_clause = "WHERE user_id = :uid"
        params = {'uid': user_id, 'rtime': datetime.now()}
        
        if reminder_type:
            where_clause += " AND reminder_type = :rtype"
            params['rtype'] = reminder_type
        
        db_session.execute(
            f"UPDATE reminder SET is_read = 1, read_at = :rtime {where_clause}",
            params
        )
        db_session.commit()
        
        return {'code': 0, 'message': '标记成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/config', methods=['GET'])
@token_required
def get_reminder_config():
    """获取提醒配置"""
    try:
        user_id = request.args.get('userId') or g.user_id
        
        result = db_session.execute(
            "SELECT * FROM reminder_config WHERE user_id = :uid",
            {'uid': user_id}
        )
        
        row = result.fetchone()
        if row:
            return {
                'code': 0,
                'data': {
                    'followDays': row.follow_days,
                    'paymentDays': row.payment_days,
                    'enableSms': bool(row.enable_sms),
                    'enableEmail': bool(row.enable_email),
                    'enablePush': bool(row.enable_push)
                }
            }
        else:
            return {
                'code': 0,
                'data': {
                    'followDays': 3,
                    'paymentDays': 1,
                    'enableSms': False,
                    'enableEmail': False,
                    'enablePush': True
                }
            }
    except Exception as e:
        return {'code': 400, 'message': str(e)}

@bp.route('/config', methods=['PUT'])
@token_required
def update_reminder_config():
    """更新提醒配置"""
    try:
        user_id = request.json.get('userId') or g.user_id
        data = request.get_json()
        
        result = db_session.execute(
            "SELECT id FROM reminder_config WHERE user_id = :uid",
            {'uid': user_id}
        )
        
        if result.fetchone():
            db_session.execute(
                """UPDATE reminder_config 
                   SET follow_days = :follow_days, 
                       payment_days = :payment_days,
                       enable_sms = :enable_sms,
                       enable_email = :enable_email,
                       enable_push = :enable_push,
                       updated_at = :utime
                   WHERE user_id = :uid""",
                {
                    'uid': user_id,
                    'follow_days': data.get('followDays', 3),
                    'payment_days': data.get('paymentDays', 1),
                    'enable_sms': 1 if data.get('enableSms', False) else 0,
                    'enable_email': 1 if data.get('enableEmail', False) else 0,
                    'enable_push': 1 if data.get('enablePush', True) else 0,
                    'utime': datetime.now()
                }
            )
        else:
            db_session.execute(
                """INSERT INTO reminder_config 
                   (user_id, follow_days, payment_days, enable_sms, enable_email, enable_push, created_at)
                   VALUES 
                   (:uid, :follow_days, :payment_days, :enable_sms, :enable_email, :enable_push, :ctime)""",
                {
                    'uid': user_id,
                    'follow_days': data.get('followDays', 3),
                    'payment_days': data.get('paymentDays', 1),
                    'enable_sms': 1 if data.get('enableSms', False) else 0,
                    'enable_email': 1 if data.get('enableEmail', False) else 0,
                    'enable_push': 1 if data.get('enablePush', True) else 0,
                    'ctime': datetime.now()
                }
            )
        
        db_session.commit()
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

def create_reminder(user_id, reminder_type, title, content, case_id=None, case_no=None):
    """创建提醒"""
    try:
        db_session.execute(
            """INSERT INTO reminder 
               (user_id, reminder_type, title, content, case_id, case_no, created_at)
               VALUES 
               (:uid, :rtype, :title, :content, :case_id, :case_no, :ctime)""",
            {
                'uid': user_id,
                'rtype': reminder_type,
                'title': title,
                'content': content,
                'case_id': case_id,
                'case_no': case_no,
                'ctime': datetime.now()
            }
        )
        db_session.commit()
        return True
    except Exception as e:
        log_error(f"创建提醒失败: {e}", module='reminder')
        db_session.rollback()
        return False

def check_follow_reminder():
    """检查跟进提醒"""
    try:
        config_result = db_session.execute(
            "SELECT user_id, follow_days FROM reminder_config WHERE enable_push = 1"
        )
        
        for config in config_result:
            user_id = config.user_id
            follow_days = config.follow_days or 3
            
            deadline = datetime.now() - timedelta(days=follow_days)
            
            case_result = db_session.execute(
                """SELECT cp.id, cp.case_no, cp.debtor_name, cp.last_follow_time
                   FROM case_pool cp
                   WHERE cp.collector_id = :uid 
                     AND cp.status = 1 
                     AND (cp.last_follow_time IS NULL OR cp.last_follow_time < :deadline)""",
                {'uid': user_id, 'deadline': deadline}
            )
            
            for case in case_result:
                days = (datetime.now() - (case.last_follow_time or datetime.now())).days
                
                if case.last_follow_time:
                    title = f"案件跟进提醒"
                    content = f"案件 {case.case_no} ({case.debtor_name}) 已 {days} 天未跟进，请及时处理"
                else:
                    title = f"新案件提醒"
                    content = f"案件 {case.case_no} ({case.debtor_name}) 尚未跟进，请及时处理"
                
                create_reminder(
                    user_id=user_id,
                    reminder_type='follow',
                    title=title,
                    content=content,
                    case_id=case.id,
                    case_no=case.case_no
                )
        
        return True
    except Exception as e:
        log_error(f"检查跟进提醒失败: {e}", module='reminder')
        return False

def check_payment_reminder():
    """检查还款提醒"""
    try:
        today = datetime.now().date()
        
        result = db_session.execute(
            """SELECT cp.id, cp.case_no, cp.debtor_name, cp.expected_payment_date, 
                      cp.expected_payment_amount, cp.collector_id
               FROM case_pool cp
               WHERE cp.expected_payment_date IS NOT NULL 
                 AND cp.expected_payment_date <= :today
                 AND cp.status = 1""",
            {'today': today}
        )
        
        for case in result:
            title = "预计还款提醒"
            content = f"案件 {case.case_no} ({case.debtor_name}) 预计今日还款 {case.expected_payment_amount} 元，请确认"
            
            create_reminder(
                user_id=case.collector_id,
                reminder_type='payment',
                title=title,
                content=content,
                case_id=case.id,
                case_no=case.case_no
            )
        
        return True
    except Exception as e:
        log_error(f"检查还款提醒失败: {e}", module='reminder')
        return False
