from sqlalchemy import Column, BigInteger, String, Integer, DECIMAL, Text, DateTime, Date, Time
from sqlalchemy.sql import func
from app import Base

class VisitTask(Base):
    __tablename__ = 'visit_task'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_no = Column(String(50), unique=True, nullable=False)
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50))
    debtor_name = Column(String(50))
    debtor_phone = Column(String(20))
    province = Column(String(50))
    city = Column(String(50))
    district = Column(String(50))
    address = Column(String(500))
    full_address = Column(String(500))
    latitude = Column(DECIMAL(10, 7))
    longitude = Column(DECIMAL(10, 7))
    task_type = Column(String(20), default='normal')
    priority = Column(Integer, default=1)
    plan_date = Column(Date)
    plan_time = Column(Time)
    task_content = Column(Text)
    remark = Column(Text)
    assign_user_id = Column(BigInteger)
    assign_user_name = Column(String(50))
    assign_time = Column(DateTime)
    handler_id = Column(BigInteger)
    handler_name = Column(String(50))
    accept_time = Column(DateTime)
    start_time = Column(DateTime)
    finish_time = Column(DateTime)
    status = Column(Integer, default=0)
    cancel_reason = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskNo': self.task_no,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'debtorName': self.debtor_name,
            'debtorPhone': self.debtor_phone,
            'province': self.province,
            'city': self.city,
            'district': self.district,
            'address': self.address,
            'fullAddress': self.full_address,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'taskType': self.task_type,
            'priority': self.priority,
            'planDate': str(self.plan_date) if self.plan_date else None,
            'planTime': str(self.plan_time) if self.plan_time else None,
            'taskContent': self.task_content,
            'remark': self.remark,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'acceptTime': str(self.accept_time) if self.accept_time else None,
            'startTime': str(self.start_time) if self.start_time else None,
            'finishTime': str(self.finish_time) if self.finish_time else None,
            'status': self.status,
            'cancelReason': self.cancel_reason,
            'createdAt': str(self.created_at) if self.created_at else None
        }

class VisitTrack(Base):
    __tablename__ = 'visit_track'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_id = Column(BigInteger, nullable=False)
    handler_id = Column(BigInteger, nullable=False)
    handler_name = Column(String(50))
    latitude = Column(DECIMAL(10, 7), nullable=False)
    longitude = Column(DECIMAL(10, 7), nullable=False)
    address = Column(String(500))
    track_type = Column(String(20), default='location')
    speed = Column(DECIMAL(10, 2))
    direction = Column(DECIMAL(10, 2))
    altitude = Column(DECIMAL(10, 2))
    accuracy = Column(DECIMAL(10, 2))
    remark = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'address': self.address,
            'trackType': self.track_type,
            'speed': float(self.speed) if self.speed else None,
            'direction': float(self.direction) if self.direction else None,
            'altitude': float(self.altitude) if self.altitude else None,
            'accuracy': float(self.accuracy) if self.accuracy else None,
            'remark': self.remark,
            'createdAt': str(self.created_at) if self.created_at else None
        }

class VisitEvidence(Base):
    __tablename__ = 'visit_evidence'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_id = Column(BigInteger, nullable=False)
    case_id = Column(BigInteger)
    handler_id = Column(BigInteger, nullable=False)
    handler_name = Column(String(50))
    evidence_type = Column(String(20), nullable=False)
    evidence_name = Column(String(200))
    file_path = Column(String(500), nullable=False)
    file_size = Column(BigInteger)
    file_ext = Column(String(20))
    shoot_time = Column(DateTime)
    latitude = Column(DECIMAL(10, 7))
    longitude = Column(DECIMAL(10, 7))
    address = Column(String(500))
    watermark = Column(Text)
    description = Column(String(500))
    status = Column(Integer, default=1)
    upload_time = Column(DateTime)
    is_synced = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'caseId': self.case_id,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'evidenceType': self.evidence_type,
            'evidenceName': self.evidence_name,
            'filePath': self.file_path,
            'fileSize': self.file_size,
            'fileExt': self.file_ext,
            'shootTime': str(self.shoot_time) if self.shoot_time else None,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'address': self.address,
            'watermark': self.watermark,
            'description': self.description,
            'status': self.status,
            'uploadTime': str(self.upload_time) if self.upload_time else None,
            'isSynced': self.is_synced,
            'createdAt': str(self.created_at) if self.created_at else None
        }

class VisitCollectionRecord(Base):
    __tablename__ = 'visit_collection_record'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_id = Column(BigInteger, nullable=False)
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50))
    debtor_name = Column(String(50))
    handler_id = Column(BigInteger, nullable=False)
    handler_name = Column(String(50))
    contact_name = Column(String(50))
    contact_relation = Column(String(50))
    contact_phone = Column(String(20))
    visit_result = Column(String(50))
    result_detail = Column(Text)
    promise_amount = Column(DECIMAL(15, 2), default=0)
    promise_date = Column(Date)
    repay_ability = Column(String(50))
    follow_type = Column(String(50))
    follow_content = Column(Text)
    next_follow_time = Column(DateTime)
    latitude = Column(DECIMAL(10, 7))
    longitude = Column(DECIMAL(10, 7))
    address = Column(String(500))
    evidence_ids = Column(String(500))
    is_offline = Column(Integer, default=0)
    sync_time = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'debtorName': self.debtor_name,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'contactName': self.contact_name,
            'contactRelation': self.contact_relation,
            'contactPhone': self.contact_phone,
            'visitResult': self.visit_result,
            'resultDetail': self.result_detail,
            'promiseAmount': float(self.promise_amount) if self.promise_amount else 0,
            'promiseDate': str(self.promise_date) if self.promise_date else None,
            'repayAbility': self.repay_ability,
            'followType': self.follow_type,
            'followContent': self.follow_content,
            'nextFollowTime': str(self.next_follow_time) if self.next_follow_time else None,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'address': self.address,
            'evidenceIds': self.evidence_ids,
            'isOffline': self.is_offline,
            'syncTime': str(self.sync_time) if self.sync_time else None,
            'createdAt': str(self.created_at) if self.created_at else None
        }

class EmergencyHelp(Base):
    __tablename__ = 'emergency_help'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    user_name = Column(String(50))
    user_phone = Column(String(20))
    latitude = Column(DECIMAL(10, 7))
    longitude = Column(DECIMAL(10, 7))
    address = Column(String(500))
    help_type = Column(String(50), default='emergency')
    description = Column(Text)
    task_id = Column(BigInteger)
    case_id = Column(BigInteger)
    status = Column(Integer, default=0)
    handler_id = Column(BigInteger)
    handler_name = Column(String(50))
    handle_time = Column(DateTime)
    handle_result = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'userName': self.user_name,
            'userPhone': self.user_phone,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'address': self.address,
            'helpType': self.help_type,
            'description': self.description,
            'taskId': self.task_id,
            'caseId': self.case_id,
            'status': self.status,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'handleTime': str(self.handle_time) if self.handle_time else None,
            'handleResult': self.handle_result,
            'createdAt': str(self.created_at) if self.created_at else None
        }

class LocationReport(Base):
    __tablename__ = 'location_report'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    user_name = Column(String(50))
    latitude = Column(DECIMAL(10, 7), nullable=False)
    longitude = Column(DECIMAL(10, 7), nullable=False)
    address = Column(String(500))
    speed = Column(DECIMAL(10, 2))
    direction = Column(DECIMAL(10, 2))
    altitude = Column(DECIMAL(10, 2))
    accuracy = Column(DECIMAL(10, 2))
    battery_level = Column(Integer)
    network_type = Column(String(20))
    is_charging = Column(Integer, default=0)
    report_type = Column(String(20), default='auto')
    created_at = Column(DateTime, server_default=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'userName': self.user_name,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'address': self.address,
            'speed': float(self.speed) if self.speed else None,
            'direction': float(self.direction) if self.direction else None,
            'altitude': float(self.altitude) if self.altitude else None,
            'accuracy': float(self.accuracy) if self.accuracy else None,
            'batteryLevel': self.battery_level,
            'networkType': self.network_type,
            'isCharging': self.is_charging,
            'reportType': self.report_type,
            'createdAt': str(self.created_at) if self.created_at else None
        }

class OfflineSync(Base):
    __tablename__ = 'offline_sync'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    data_type = Column(String(50), nullable=False)
    data_id = Column(BigInteger, nullable=False)
    action = Column(String(20), nullable=False)
    data_content = Column(Text, nullable=False)
    sync_status = Column(Integer, default=0)
    sync_time = Column(DateTime)
    sync_error = Column(Text)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'dataType': self.data_type,
            'dataId': self.data_id,
            'action': self.action,
            'dataContent': self.data_content,
            'syncStatus': self.sync_status,
            'syncTime': str(self.sync_time) if self.sync_time else None,
            'syncError': self.sync_error,
            'retryCount': self.retry_count,
            'createdAt': str(self.created_at) if self.created_at else None
        }

class AppConfig(Base):
    __tablename__ = 'app_config'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    config_key = Column(String(100), unique=True, nullable=False)
    config_value = Column(Text)
    config_type = Column(String(20), default='string')
    description = Column(String(500))
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self):
        return {
            'id': self.id,
            'configKey': self.config_key,
            'configValue': self.config_value,
            'configType': self.config_type,
            'description': self.description,
            'status': self.status,
            'createdAt': str(self.created_at) if self.created_at else None
        }
