import requests
import json
import logging
from datetime import datetime
from app import db_session, redis_client
from app.models.operation_log import Notification

logger = logging.getLogger(__name__)


class MessageService:
    
    def __init__(self):
        self.wx_appid = ''
        self.wx_secret = ''
        self.sms_api_key = ''
        self.sms_api_url = ''
    
    def send_notification(self, receiver_id, title, content, notification_type='system', 
                         priority=0, sender_id=None, sender_name='', extra_data=None):
        try:
            notification = Notification(
                title=title,
                content=content,
                notification_type=notification_type,
                priority=priority,
                sender_id=sender_id,
                sender_name=sender_name,
                receiver_id=receiver_id,
                extra_data=extra_data
            )
            
            db_session.add(notification)
            db_session.commit()
            
            self._push_to_redis(receiver_id, {
                'id': notification.id,
                'title': title,
                'content': content,
                'type': notification_type,
                'time': datetime.now().isoformat()
            })
            
            return notification.id
        except Exception as e:
            db_session.rollback()
            logger.error(f'发送站内通知失败: {e}')
            return None
    
    def send_batch_notification(self, receiver_ids, title, content, notification_type='system',
                               priority=0, sender_id=None, sender_name='', extra_data=None):
        try:
            notifications = []
            for receiver_id in receiver_ids:
                notification = Notification(
                    title=title,
                    content=content,
                    notification_type=notification_type,
                    priority=priority,
                    sender_id=sender_id,
                    sender_name=sender_name,
                    receiver_id=receiver_id,
                    extra_data=extra_data
                )
                notifications.append(notification)
            
            db_session.add_all(notifications)
            db_session.commit()
            
            for notification in notifications:
                self._push_to_redis(notification.receiver_id, {
                    'id': notification.id,
                    'title': title,
                    'content': content,
                    'type': notification_type,
                    'time': datetime.now().isoformat()
                })
            
            return len(notifications)
        except Exception as e:
            db_session.rollback()
            logger.error(f'批量发送站内通知失败: {e}')
            return 0
    
    def send_wx_template_message(self, openid, template_id, data, url=''):
        try:
            if not self.wx_appid or not self.wx_secret:
                logger.warning('微信配置缺失')
                return False
            
            access_token = self._get_wx_access_token()
            if not access_token:
                return False
            
            payload = {
                'touser': openid,
                'template_id': template_id,
                'url': url,
                'data': data
            }
            
            response = requests.post(
                f'https://api.weixin.qq.com/cgi-bin/message/template/send?access_token={access_token}',
                json=payload,
                timeout=10
            )
            
            result = response.json()
            if result.get('errcode') == 0:
                return True
            else:
                logger.error(f'发送微信模板消息失败: {result.get("errmsg")}')
                return False
        except Exception as e:
            logger.error(f'发送微信模板消息异常: {e}')
            return False
    
    def send_mini_subscribe_message(self, openid, template_id, page, data):
        try:
            if not self.wx_appid or not self.wx_secret:
                print('微信配置缺失')
                return False
            
            access_token = self._get_mini_access_token()
            if not access_token:
                return False
            
            payload = {
                'touser': openid,
                'template_id': template_id,
                'page': page,
                'data': data
            }
            
            response = requests.post(
                f'https://api.weixin.qq.com/cgi-bin/message/subscribe/send?access_token={access_token}',
                json=payload,
                timeout=10
            )
            
            result = response.json()
            if result.get('errcode') == 0:
                return True
            else:
                logger.error(f'发送小程序订阅消息失败: {result.get("errmsg")}')
                return False
        except Exception as e:
            logger.error(f'发送小程序订阅消息异常: {e}')
            return False
    
    def send_sms(self, phone, template_code, params):
        try:
            if not self.sms_api_key:
                logger.warning('短信配置缺失')
                return False
            
            payload = {
                'phone': phone,
                'template_code': template_code,
                'params': params
            }
            
            headers = {
                'Authorization': f'Bearer {self.sms_api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                self.sms_api_url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            result = response.json()
            if result.get('code') == 0:
                return True
            else:
                logger.error(f'发送短信失败: {result.get("message")}')
                return False
        except Exception as e:
            logger.error(f'发送短信异常: {e}')
            return False
    
    def _push_to_redis(self, user_id, message):
        if redis_client:
            try:
                channel = f'notification:{user_id}'
                redis_client.publish(channel, json.dumps(message, ensure_ascii=False))
            except Exception as e:
                logger.error(f'Redis推送失败: {e}')
    
    def _get_wx_access_token(self):
        if redis_client:
            try:
                token = redis_client.get('wx_access_token')
                if token:
                    return token
            except:
                pass
        
        try:
            response = requests.get(
                f'https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.wx_appid}&secret={self.wx_secret}',
                timeout=10
            )
            
            result = response.json()
            access_token = result.get('access_token')
            expires_in = result.get('expires_in', 7200)
            
            if access_token and redis_client:
                redis_client.setex('wx_access_token', expires_in - 300, access_token)
            
            return access_token
        except Exception as e:
            logger.error(f'获取微信access_token失败: {e}')
            return None
    
    def _get_mini_access_token(self):
        if redis_client:
            try:
                token = redis_client.get('mini_access_token')
                if token:
                    return token
            except:
                pass
        
        try:
            response = requests.get(
                f'https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.wx_appid}&secret={self.wx_secret}',
                timeout=10
            )
            
            result = response.json()
            access_token = result.get('access_token')
            expires_in = result.get('expires_in', 7200)
            
            if access_token and redis_client:
                redis_client.setex('mini_access_token', expires_in - 300, access_token)
            
            return access_token
        except Exception as e:
            logger.error(f'获取小程序access_token失败: {e}')
            return None


message_service = MessageService()


def notify_case_assigned(case_id, case_no, handler_id, handler_name, assigner_name):
    title = '案件分配通知'
    content = f'您已被分配新案件：{case_no}，请及时处理。'
    
    return message_service.send_notification(
        receiver_id=handler_id,
        title=title,
        content=content,
        notification_type='case',
        priority=1,
        sender_name=assigner_name,
        extra_data={'caseId': case_id, 'caseNo': case_no}
    )


def notify_follow_remind(case_id, case_no, handler_id, follow_time):
    title = '跟进提醒'
    content = f'案件{case_no}计划于{follow_time}跟进，请及时处理。'
    
    return message_service.send_notification(
        receiver_id=handler_id,
        title=title,
        content=content,
        notification_type='remind',
        priority=2,
        extra_data={'caseId': case_id, 'caseNo': case_no, 'followTime': follow_time}
    )


def notify_repayment_success(case_id, case_no, amount, handler_id):
    title = '回款通知'
    content = f'案件{case_no}已回款{amount}元，请确认。'
    
    return message_service.send_notification(
        receiver_id=handler_id,
        title=title,
        content=content,
        notification_type='payment',
        priority=1,
        extra_data={'caseId': case_id, 'caseNo': case_no, 'amount': amount}
    )


def notify_visit_task(task_id, task_no, handler_id, plan_date):
    title = '外访任务通知'
    content = f'您有新的外访任务：{task_no}，计划日期：{plan_date}。'
    
    return message_service.send_notification(
        receiver_id=handler_id,
        title=title,
        content=content,
        notification_type='visit',
        priority=1,
        extra_data={'taskId': task_id, 'taskNo': task_no, 'planDate': plan_date}
    )


def notify_system_announcement(title, content, receiver_ids):
    return message_service.send_batch_notification(
        receiver_ids=receiver_ids,
        title=title,
        content=content,
        notification_type='announcement',
        priority=3
    )
