from app import Base, db_session
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, SmallInteger, Integer, DateTime, Date, Text, JSON


class HrEmployee(Base):
    __tablename__ = 'hr_employee'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger)
    employee_no = Column(String(50), nullable=False)
    real_name = Column(String(50), nullable=False)
    gender = Column(SmallInteger, default=1)
    birth_date = Column(Date)
    id_card = Column(String(18))
    phone = Column(String(20))
    email = Column(String(100))
    dept_id = Column(BigInteger)
    dept_name = Column(String(100))
    position = Column(String(50))
    role_id = Column(BigInteger)
    role_name = Column(String(50))
    entry_date = Column(Date)
    probation_end_date = Column(Date)
    contract_start_date = Column(Date)
    contract_end_date = Column(Date)
    contract_type = Column(SmallInteger, default=1)
    contract_count = Column(Integer, default=1)
    status = Column(SmallInteger, default=1)
    leave_date = Column(Date)
    leave_reason = Column(String(500))
    education = Column(String(20))
    school = Column(String(100))
    major = Column(String(50))
    address = Column(String(200))
    emergency_contact = Column(String(50))
    emergency_phone = Column(String(20))
    bank_name = Column(String(50))
    bank_account = Column(String(30))
    photo = Column(String(200))
    remark = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'employeeNo': self.employee_no,
            'realName': self.real_name,
            'gender': self.gender,
            'birthDate': str(self.birth_date) if self.birth_date else None,
            'idCard': self.id_card,
            'phone': self.phone,
            'email': self.email,
            'deptId': self.dept_id,
            'deptName': self.dept_name,
            'position': self.position,
            'roleId': self.role_id,
            'roleName': self.role_name,
            'entryDate': str(self.entry_date) if self.entry_date else None,
            'probationEndDate': str(self.probation_end_date) if self.probation_end_date else None,
            'contractStartDate': str(self.contract_start_date) if self.contract_start_date else None,
            'contractEndDate': str(self.contract_end_date) if self.contract_end_date else None,
            'contractType': self.contract_type,
            'contractCount': self.contract_count,
            'status': self.status,
            'leaveDate': str(self.leave_date) if self.leave_date else None,
            'leaveReason': self.leave_reason,
            'education': self.education,
            'school': self.school,
            'major': self.major,
            'address': self.address,
            'emergencyContact': self.emergency_contact,
            'emergencyPhone': self.emergency_phone,
            'bankName': self.bank_name,
            'bankAccount': self.bank_account,
            'photo': self.photo,
            'remark': self.remark,
            'createdAt': str(self.created_at) if self.created_at else None
        }


class HrContractRemind(Base):
    __tablename__ = 'hr_contract_remind'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    employee_id = Column(BigInteger, nullable=False)
    contract_end_date = Column(Date, nullable=False)
    remind_days = Column(Integer, default=30)
    remind_date = Column(Date)
    is_reminded = Column(SmallInteger, default=0)
    status = Column(SmallInteger, default=1)
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'employeeId': self.employee_id,
            'contractEndDate': str(self.contract_end_date) if self.contract_end_date else None,
            'remindDays': self.remind_days,
            'remindDate': str(self.remind_date) if self.remind_date else None,
            'isReminded': self.is_reminded,
            'status': self.status
        }


class SysMessage(Base):
    __tablename__ = 'sys_message'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    content = Column(Text)
    message_type = Column(String(20), default='system')
    priority = Column(SmallInteger, default=1)
    sender_id = Column(BigInteger)
    sender_name = Column(String(50))
    receiver_id = Column(BigInteger)
    is_all = Column(SmallInteger, default=0)
    extra_data = Column(JSON)
    is_push = Column(SmallInteger, default=1)
    push_time = Column(DateTime)
    expire_time = Column(DateTime)
    status = Column(SmallInteger, default=1)
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'messageType': self.message_type,
            'priority': self.priority,
            'senderId': self.sender_id,
            'senderName': self.sender_name,
            'receiverId': self.receiver_id,
            'isAll': self.is_all,
            'extraData': self.extra_data,
            'isPush': self.is_push,
            'pushTime': str(self.push_time) if self.push_time else None,
            'expireTime': str(self.expire_time) if self.expire_time else None,
            'status': self.status,
            'createdAt': str(self.created_at) if self.created_at else None
        }


class SysMessageRead(Base):
    __tablename__ = 'sys_message_read'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    message_id = Column(BigInteger, nullable=False)
    user_id = Column(BigInteger, nullable=False)
    is_read = Column(SmallInteger, default=0)
    read_time = Column(DateTime)
    is_deleted = Column(SmallInteger, default=0)
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'messageId': self.message_id,
            'userId': self.user_id,
            'isRead': self.is_read,
            'readTime': str(self.read_time) if self.read_time else None,
            'isDeleted': self.is_deleted
        }
