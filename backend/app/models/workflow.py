from app import Base
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, SmallInteger, Integer, DateTime, Date, JSON, Text, Numeric


class TodoItem(Base):
    __tablename__ = 'todo_item'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    todo_type = Column(String(50), nullable=False)
    todo_title = Column(String(200), nullable=False)
    todo_content = Column(Text)
    
    related_id = Column(BigInteger)
    related_type = Column(String(50))
    related_no = Column(String(50))
    customer_ids = Column(JSON)
    
    priority = Column(SmallInteger, default=1)
    status = Column(SmallInteger, default=0)
    
    plan_time = Column(DateTime)
    finish_time = Column(DateTime)
    remind_time = Column(DateTime)
    
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'todoType': self.todo_type,
            'todoTitle': self.todo_title,
            'todoContent': self.todo_content,
            'relatedId': self.related_id,
            'relatedType': self.related_type,
            'relatedNo': self.related_no,
            'customerIds': self.customer_ids or [],
            'priority': self.priority,
            'status': self.status,
            'planTime': self.plan_time.isoformat() if self.plan_time else None,
            'finishTime': self.finish_time.isoformat() if self.finish_time else None,
            'remindTime': self.remind_time.isoformat() if self.remind_time else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class WorkOrder(Base):
    __tablename__ = 'work_order'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_no = Column(String(50), nullable=False, unique=True)
    order_type = Column(String(50), nullable=False)
    order_title = Column(String(200), nullable=False)
    order_content = Column(Text)
    
    case_id = Column(BigInteger)
    case_no = Column(String(50))
    customer_ids = Column(JSON)
    project_id = Column(BigInteger)
    
    applicant_id = Column(BigInteger, nullable=False)
    applicant_name = Column(String(50))
    dept_id = Column(BigInteger)
    dept_name = Column(String(100))
    
    approver_id = Column(BigInteger)
    approver_name = Column(String(50))
    approve_time = Column(DateTime)
    approve_remark = Column(String(500))
    
    handler_id = Column(BigInteger)
    handler_name = Column(String(50))
    
    priority = Column(SmallInteger, default=1)
    status = Column(SmallInteger, default=0)
    
    attachments = Column(JSON)
    
    apply_time = Column(DateTime, default=datetime.now)
    assign_time = Column(DateTime)
    finish_time = Column(DateTime)
    
    result = Column(Text)
    remark = Column(String(500))
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'orderNo': self.order_no,
            'orderType': self.order_type,
            'orderTitle': self.order_title,
            'orderContent': self.order_content,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'customerIds': self.customer_ids or [],
            'projectId': self.project_id,
            'applicantId': self.applicant_id,
            'applicantName': self.applicant_name,
            'deptId': self.dept_id,
            'deptName': self.dept_name,
            'approverId': self.approver_id,
            'approverName': self.approver_name,
            'approveTime': self.approve_time.isoformat() if self.approve_time else None,
            'approveRemark': self.approve_remark,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'priority': self.priority,
            'status': self.status,
            'attachments': self.attachments,
            'applyTime': self.apply_time.isoformat() if self.apply_time else None,
            'assignTime': self.assign_time.isoformat() if self.assign_time else None,
            'finishTime': self.finish_time.isoformat() if self.finish_time else None,
            'result': self.result,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class WorkOrderFlow(Base):
    __tablename__ = 'work_order_flow'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_id = Column(BigInteger, nullable=False)
    
    node_name = Column(String(100), nullable=False)
    node_type = Column(SmallInteger, default=1)
    
    handler_id = Column(BigInteger)
    handler_name = Column(String(50))
    handle_status = Column(SmallInteger, default=0)
    handle_time = Column(DateTime)
    handle_remark = Column(String(500))
    
    sort = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'orderId': self.order_id,
            'nodeName': self.node_name,
            'nodeType': self.node_type,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'handleStatus': self.handle_status,
            'handleTime': self.handle_time.isoformat() if self.handle_time else None,
            'handleRemark': self.handle_remark,
            'sort': self.sort,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class Notification(Base):
    __tablename__ = 'notification'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    
    notify_type = Column(String(50), nullable=False)
    notify_title = Column(String(200), nullable=False)
    notify_content = Column(Text)
    
    related_id = Column(BigInteger)
    related_type = Column(String(50))
    
    is_read = Column(SmallInteger, default=0)
    read_time = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'notifyType': self.notify_type,
            'notifyTitle': self.notify_title,
            'notifyContent': self.notify_content,
            'relatedId': self.related_id,
            'relatedType': self.related_type,
            'isRead': self.is_read,
            'readTime': self.read_time.isoformat() if self.read_time else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
