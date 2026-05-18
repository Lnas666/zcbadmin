from flask import Blueprint, request, g
from sqlalchemy import or_, desc
from app import db_session
from app.utils.auth import token_required
from app.utils.snowflake import generate_distributed_id
from app.models.operation_log import OperationLog, Notification
from app.models.system import SysLoginLog as LoginLog
from datetime import datetime, timedelta

bp = Blueprint('log', __name__, url_prefix='/api/log')


@bp.route('/operation/list', methods=['GET'])
@token_required
def get_operation_logs():
    try:
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 20))
        title = request.args.get('title', '')
        operator_name = request.args.get('operatorName', '')
        business_type = request.args.get('businessType', '')
        status = request.args.get('status', '')
        start_time = request.args.get('startTime', '')
        end_time = request.args.get('endTime', '')
        
        query = db_session.query(OperationLog)
        
        if title:
            query = query.filter(OperationLog.title.like(f'%{title}%'))
        if operator_name:
            query = query.filter(OperationLog.operator_name.like(f'%{operator_name}%'))
        if business_type:
            query = query.filter(OperationLog.business_type == int(business_type))
        if status:
            query = query.filter(OperationLog.status == int(status))
        if start_time:
            query = query.filter(OperationLog.oper_time >= datetime.strptime(start_time, '%Y-%m-%d'))
        if end_time:
            query = query.filter(OperationLog.oper_time <= datetime.strptime(end_time, '%Y-%m-%d') + timedelta(days=1))
        
        total = query.count()
        logs = query.order_by(desc(OperationLog.oper_time)).offset((page - 1) * pageSize).limit(pageSize).all()
        
        business_type_map = {
            0: '其他', 1: '新增', 2: '修改', 3: '删除',
            4: '授权', 5: '导出', 6: '导入', 7: '强退',
            8: '清空', 9: '登录', 10: '退出'
        }
        
        list_data = []
        for log in logs:
            item = log.to_dict()
            item['businessTypeText'] = business_type_map.get(log.business_type, '其他')
            list_data.append(item)
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': list_data,
                'total': total,
                'page': page,
                'pageSize': pageSize
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/operation/<int:log_id>', methods=['GET'])
@token_required
def get_operation_log_detail(log_id):
    try:
        log = db_session.query(OperationLog).filter(OperationLog.id == log_id).first()
        if not log:
            return {'code': 404, 'message': '日志不存在'}
        
        return {
            'code': 0,
            'message': 'success',
            'data': log.to_dict()
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/operation/clean', methods=['DELETE'])
@token_required
def clean_operation_logs():
    try:
        days = int(request.args.get('days', 30))
        before_time = datetime.now() - timedelta(days=days)
        
        count = db_session.query(OperationLog).filter(OperationLog.oper_time < before_time).delete()
        db_session.commit()
        
        return {
            'code': 0,
            'message': f'成功清理{count}条日志'
        }
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/login/list', methods=['GET'])
@token_required
def get_login_logs():
    try:
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 20))
        user_name = request.args.get('userName', '')
        ip_address = request.args.get('ipAddress', '')
        status = request.args.get('status', '')
        start_time = request.args.get('startTime', '')
        end_time = request.args.get('endTime', '')
        
        query = db_session.query(LoginLog)
        
        if user_name:
            query = query.filter(LoginLog.user_name.like(f'%{user_name}%'))
        if ip_address:
            query = query.filter(LoginLog.ip_address.like(f'%{ip_address}%'))
        if status:
            query = query.filter(LoginLog.status == int(status))
        if start_time:
            query = query.filter(LoginLog.login_time >= datetime.strptime(start_time, '%Y-%m-%d'))
        if end_time:
            query = query.filter(LoginLog.login_time <= datetime.strptime(end_time, '%Y-%m-%d') + timedelta(days=1))
        
        total = query.count()
        logs = query.order_by(desc(LoginLog.login_time)).offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': [log.to_dict() for log in logs],
                'total': total,
                'page': page,
                'pageSize': pageSize
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/list', methods=['GET'])
@token_required
def get_notifications():
    try:
        user_id = g.current_user_id
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 20))
        is_read = request.args.get('isRead', '')
        notification_type = request.args.get('type', '')
        
        query = db_session.query(Notification).filter(
            Notification.receiver_id == user_id,
            Notification.status == 1
        )
        
        if is_read:
            query = query.filter(Notification.is_read == int(is_read))
        if notification_type:
            query = query.filter(Notification.notification_type == notification_type)
        
        total = query.count()
        unread_count = db_session.query(Notification).filter(
            Notification.receiver_id == user_id,
            Notification.is_read == 0,
            Notification.status == 1
        ).count()
        
        notifications = query.order_by(desc(Notification.created_at)).offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': [n.to_dict() for n in notifications],
                'total': total,
                'unreadCount': unread_count,
                'page': page,
                'pageSize': pageSize
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/unread-count', methods=['GET'])
@token_required
def get_unread_count():
    try:
        user_id = g.current_user_id
        unread_count = db_session.query(Notification).filter(
            Notification.receiver_id == user_id,
            Notification.is_read == 0,
            Notification.status == 1
        ).count()
        
        return {'code': 0, 'data': unread_count}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/<int:notification_id>/read', methods=['POST'])
@token_required
def mark_notification_read(notification_id):
    try:
        user_id = g.current_user_id
        notification = db_session.query(Notification).filter(
            Notification.id == notification_id,
            Notification.receiver_id == user_id
        ).first()
        
        if not notification:
            return {'code': 404, 'message': '通知不存在'}
        
        notification.is_read = 1
        notification.read_time = datetime.now()
        db_session.commit()
        
        return {'code': 0, 'message': '已标记为已读'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/<int:notification_id>', methods=['GET'])
@token_required
def get_notification_detail(notification_id):
    try:
        user_id = g.current_user_id
        notification = db_session.query(Notification).filter(
            Notification.id == notification_id,
            Notification.receiver_id == user_id
        ).first()
        
        if not notification:
            return {'code': 404, 'message': '通知不存在'}
        
        if notification.is_read == 0:
            notification.is_read = 1
            notification.read_time = datetime.now()
            db_session.commit()
        
        return {
            'code': 0,
            'message': 'success',
            'data': notification.to_dict()
        }
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/read-all', methods=['POST'])
@token_required
def read_all_notifications():
    try:
        user_id = g.current_user_id
        
        db_session.query(Notification).filter(
            Notification.receiver_id == user_id,
            Notification.is_read == 0
        ).update({
            'is_read': 1,
            'read_time': datetime.now()
        })
        db_session.commit()
        
        return {'code': 0, 'message': '全部已读'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/<int:notification_id>', methods=['DELETE'])
@token_required
def delete_notification(notification_id):
    try:
        user_id = g.current_user_id
        notification = db_session.query(Notification).filter(
            Notification.id == notification_id,
            Notification.receiver_id == user_id
        ).first()
        
        if not notification:
            return {'code': 404, 'message': '通知不存在'}
        
        notification.status = 0
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/send', methods=['POST'])
@token_required
def send_notification():
    try:
        data = request.get_json()
        user_id = g.current_user_id
        user_name = g.current_user_name
        
        notification = Notification(
            id=generate_distributed_id(),
            title=data.get('title'),
            content=data.get('content', ''),
            notification_type=data.get('type', 'system'),
            priority=data.get('priority', 0),
            sender_id=user_id,
            sender_name=user_name,
            receiver_id=data.get('receiverId'),
            receiver_name=data.get('receiverName', ''),
            extra_data=data.get('extraData')
        )
        
        db_session.add(notification)
        db_session.commit()
        
        return {'code': 0, 'message': '发送成功', 'data': {'id': notification.id}}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/notification/batch-send', methods=['POST'])
@token_required
def batch_send_notification():
    try:
        data = request.get_json()
        user_id = g.current_user_id
        user_name = g.current_user_name
        
        receiver_ids = data.get('receiverIds', [])
        if not receiver_ids:
            return {'code': 400, 'message': '接收人不能为空'}
        
        notifications = []
        for receiver_id in receiver_ids:
            notification = Notification(
                id=generate_distributed_id(),
                title=data.get('title'),
                content=data.get('content', ''),
                notification_type=data.get('type', 'system'),
                priority=data.get('priority', 0),
                sender_id=user_id,
                sender_name=user_name,
                receiver_id=receiver_id,
                extra_data=data.get('extraData')
            )
            notifications.append(notification)
        
        db_session.add_all(notifications)
        db_session.commit()
        
        return {'code': 0, 'message': f'成功发送{len(notifications)}条通知'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}
