from app import Base
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, JSON


class OperationLog(Base):
    __tablename__ = 'sys_operation_log'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(100), default='')
    business_type = Column(Integer, default=0)
    method = Column(String(100), default='')
    request_method = Column(String(10), default='')
    operator_id = Column(BigInteger)
    operator_name = Column(String(50), default='')
    dept_name = Column(String(100), default='')
    oper_url = Column(String(255), default='')
    oper_ip = Column(String(128), default='')
    oper_location = Column(String(255), default='')
    oper_param = Column(Text)
    json_result = Column(Text)
    status = Column(Integer, default=0)
    error_msg = Column(Text)
    oper_time = Column(DateTime, default=datetime.now)
    cost_time = Column(Integer, default=0)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'businessType': self.business_type,
            'method': self.method,
            'requestMethod': self.request_method,
            'operatorId': self.operator_id,
            'operatorName': self.operator_name,
            'deptName': self.dept_name,
            'operUrl': self.oper_url,
            'operIp': self.oper_ip,
            'operLocation': self.oper_location,
            'operParam': self.oper_param,
            'jsonResult': self.json_result,
            'status': self.status,
            'errorMsg': self.error_msg,
            'operTime': self.oper_time.isoformat() if self.oper_time else None,
            'costTime': self.cost_time
        }


class Notification(Base):
    __tablename__ = 'sys_notification'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    content = Column(Text)
    notification_type = Column(String(50), default='system')
    priority = Column(Integer, default=0)
    sender_id = Column(BigInteger)
    sender_name = Column(String(50), default='')
    receiver_id = Column(BigInteger)
    receiver_name = Column(String(50), default='')
    is_read = Column(Integer, default=0)
    read_time = Column(DateTime)
    extra_data = Column(JSON)
    status = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'notificationType': self.notification_type,
            'priority': self.priority,
            'senderId': self.sender_id,
            'senderName': self.sender_name,
            'receiverId': self.receiver_id,
            'receiverName': self.receiver_name,
            'isRead': self.is_read,
            'readTime': self.read_time.isoformat() if self.read_time else None,
            'extraData': self.extra_data,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
