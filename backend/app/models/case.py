from app import Base
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, SmallInteger, Integer, DateTime, Date, JSON, Text, Numeric


class Project(Base):
    __tablename__ = 'project'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_name = Column(String(100), nullable=False)
    project_code = Column(String(50), default='')
    
    manager_id = Column(BigInteger)
    manager_name = Column(String(50), default='')
    member_ids = Column(JSON)
    
    project_type = Column(String(50), default='')
    project_status = Column(SmallInteger, default=1)
    
    start_date = Column(Date)
    end_date = Column(Date)
    
    ext_fields = Column(JSON)
    field_template = Column(JSON)
    
    total_cases = Column(Integer, default=0)
    total_amount = Column(Numeric(18, 2), default=0)
    collected_amount = Column(Numeric(18, 2), default=0)
    
    commission_rate = Column(Numeric(5, 2), default=0)
    lawsuit_commission_reduce = Column(Numeric(5, 2), default=0)
    commission_rules = Column(JSON)
    interest_commission_enabled = Column(SmallInteger, default=0)
    interest_commission_rate = Column(Numeric(5, 2), default=0)
    
    remark = Column(String(500), default='')
    status = Column(SmallInteger, default=1)
    del_flag = Column(SmallInteger, default=0)
    
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'projectName': self.project_name,
            'projectCode': self.project_code,
            'managerId': str(self.manager_id) if self.manager_id else None,
            'managerName': self.manager_name,
            'memberIds': self.member_ids or [],
            'projectType': self.project_type,
            'projectStatus': self.project_status,
            'startDate': self.start_date.isoformat() if self.start_date else None,
            'endDate': self.end_date.isoformat() if self.end_date else None,
            'extFields': self.ext_fields,
            'fieldTemplate': self.field_template,
            'totalCases': self.total_cases,
            'totalAmount': float(self.total_amount) if self.total_amount else 0,
            'collectedAmount': float(self.collected_amount) if self.collected_amount else 0,
            'commissionRate': float(self.commission_rate) if self.commission_rate else 0,
            'lawsuitCommissionReduce': float(self.lawsuit_commission_reduce) if self.lawsuit_commission_reduce else 0,
            'commissionRules': self.commission_rules or [],
            'interestCommissionEnabled': self.interest_commission_enabled or 0,
            'interestCommissionRate': float(self.interest_commission_rate) if self.interest_commission_rate else 0,
            'status': self.status,
            'remark': self.remark
        }


class CasePool(Base):
    __tablename__ = 'case_pool'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_no = Column(String(50), nullable=False, unique=True)
    project_id = Column(BigInteger, nullable=False)
    project_name = Column(String(100), default='')
    
    debtor_name = Column(String(100), nullable=False)
    debtor_id_card = Column(String(20), default='')
    debtor_phone = Column(String(500), default='')
    debtor_address = Column(String(500), default='')
    
    debt_amount = Column(Numeric(15, 2), nullable=False)
    debt_principal = Column(Numeric(15, 2), default=0)
    debt_interest = Column(Numeric(15, 2), default=0)
    debt_penalty = Column(Numeric(15, 2), default=0)
    debt_other = Column(Numeric(15, 2), default=0)
    
    overdue_days = Column(Integer, default=0)
    overdue_start_date = Column(Date)
    debt_start_date = Column(Date)
    debt_end_date = Column(Date)
    
    annual_rate = Column(Numeric(10, 4), default=0)
    overdue_rate = Column(Numeric(10, 4), default=0)
    loan_date = Column(Date)
    due_date = Column(Date)
    
    case_status = Column(SmallInteger, default=0)
    case_stage = Column(String(50), default='')
    
    current_handler_id = Column(BigInteger)
    current_handler_name = Column(String(50), default='')
    visit_handler_id = Column(BigInteger)
    visit_handler_name = Column(String(50), default='')
    assign_time = Column(DateTime)
    finish_time = Column(DateTime)
    
    total_visit = Column(Integer, default=0)
    total_call = Column(Integer, default=0)
    last_follow_time = Column(DateTime)
    
    ext_fields = Column(JSON)
    debtor_id = Column(BigInteger)
    
    lawsuit_id = Column(BigInteger)
    lawsuit_status = Column(SmallInteger, default=0)
    
    case_category = Column(String(50), default='')
    case_area = Column(String(100), default='')
    
    remark = Column(Text)
    batch_no = Column(String(50), default='')
    status = Column(SmallInteger, default=1)
    del_flag = Column(SmallInteger, default=0)
    
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        debt_amount = float(self.debt_amount) if self.debt_amount else 0
        
        if debt_amount == 0 and self.ext_fields:
            for key in ['案件金额', '欠款金额', '贷款金额', '本金']:
                if key in self.ext_fields:
                    try:
                        debt_amount = float(self.ext_fields[key])
                        break
                    except:
                        pass
        
        return {
            'id': self.id,
            'caseNo': self.case_no,
            'projectId': self.project_id,
            'projectName': self.project_name,
            'debtorName': self.debtor_name,
            'debtorIdCard': self.debtor_id_card,
            'debtorPhone': self.debtor_phone,
            'debtorAddress': self.debtor_address,
            'debtAmount': debt_amount,
            'debtPrincipal': float(self.debt_principal) if self.debt_principal else 0,
            'debtInterest': float(self.debt_interest) if self.debt_interest else 0,
            'debtPenalty': float(self.debt_penalty) if self.debt_penalty else 0,
            'debtOther': float(self.debt_other) if self.debt_other else 0,
            'overdueDays': self.overdue_days,
            'overdueStartDate': self.overdue_start_date.isoformat() if self.overdue_start_date else None,
            'annualRate': float(self.annual_rate) if self.annual_rate else 0,
            'overdueRate': float(self.overdue_rate) if self.overdue_rate else 0,
            'loanDate': self.loan_date.isoformat() if self.loan_date else None,
            'dueDate': self.due_date.isoformat() if self.due_date else None,
            'caseStatus': self.case_status,
            'caseStage': self.case_stage,
            'currentHandlerId': self.current_handler_id,
            'currentHandlerName': self.current_handler_name,
            'visitHandlerId': self.visit_handler_id,
            'visitHandlerName': self.visit_handler_name,
            'assignTime': self.assign_time.isoformat() if self.assign_time else None,
            'extFields': self.ext_fields,
            'debtorId': self.debtor_id,
            'lawsuitId': self.lawsuit_id,
            'lawsuitStatus': self.lawsuit_status,
            'caseCategory': self.case_category,
            'caseArea': self.case_area,
            'batchNo': self.batch_no,
            'lastFollowTime': self.last_follow_time.isoformat() if self.last_follow_time else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class DocTemplate(Base):
    __tablename__ = 'doc_template'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    template_name = Column(String(100), nullable=False)
    template_code = Column(String(50), default='')
    template_type = Column(String(50), nullable=False)
    template_content = Column(Text)
    variables = Column(JSON)
    description = Column(String(500), default='')
    status = Column(SmallInteger, default=1)
    sort = Column(Integer, default=0)
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'templateName': self.template_name,
            'templateCode': self.template_code,
            'templateType': self.template_type,
            'templateContent': self.template_content,
            'variables': self.variables or [],
            'description': self.description,
            'status': self.status,
            'sort': self.sort,
            'createdBy': self.created_by,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'updatedAt': self.updated_at.isoformat() if self.updated_at else None
        }


class DocRecord(Base):
    __tablename__ = 'doc_record'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    doc_no = Column(String(50), default='')
    template_id = Column(BigInteger, nullable=False)
    template_name = Column(String(100), default='')
    template_type = Column(String(50), default='')
    case_id = Column(BigInteger)
    case_no = Column(String(50), default='')
    debtor_name = Column(String(100), default='')
    doc_name = Column(String(200), default='')
    doc_content = Column(Text)
    doc_url = Column(String(500), default='')
    doc_format = Column(String(20), default='docx')
    variables_data = Column(JSON)
    created_by = Column(BigInteger)
    created_by_name = Column(String(50), default='')
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'docNo': self.doc_no,
            'templateId': self.template_id,
            'templateName': self.template_name,
            'templateType': self.template_type,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'debtorName': self.debtor_name,
            'docName': self.doc_name,
            'docContent': self.doc_content,
            'docUrl': self.doc_url,
            'docFormat': self.doc_format,
            'variablesData': self.variables_data,
            'createdBy': self.created_by,
            'createdByName': self.created_by_name,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class CallRecord(Base):
    __tablename__ = 'call_record'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    call_no = Column(String(50), default='')
    case_id = Column(BigInteger)
    case_no = Column(String(50), default='')
    user_id = Column(BigInteger)
    user_name = Column(String(50), default='')
    phone = Column(String(20), default='')
    phone_owner = Column(String(50), default='')
    call_type = Column(SmallInteger, default=1)
    call_status = Column(SmallInteger, default=0)
    duration = Column(Integer, default=0)
    recording_url = Column(String(500), default='')
    call_result = Column(String(500), default='')
    next_action = Column(String(200), default='')
    called_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'callNo': self.call_no,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'userId': self.user_id,
            'userName': self.user_name,
            'phone': self.phone,
            'phoneOwner': self.phone_owner,
            'callType': self.call_type,
            'callStatus': self.call_status,
            'duration': self.duration,
            'recordingUrl': self.recording_url,
            'callResult': self.call_result,
            'nextAction': self.next_action,
            'calledAt': self.called_at.isoformat() if self.called_at else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class DebtorMaster(Base):
    __tablename__ = 'debtor_master'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    debtor_no = Column(String(50), nullable=False, unique=True)
    debtor_name = Column(String(100), nullable=False)
    debtor_id_card = Column(String(20), default='')
    
    gender = Column(SmallInteger, default=0)
    birthday = Column(Date)
    
    phones = Column(JSON)
    addresses = Column(JSON)
    
    total_cases = Column(Integer, default=0)
    total_debt = Column(Numeric(18, 2), default=0)
    
    risk_level = Column(SmallInteger, default=0)
    
    remark = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'debtorNo': self.debtor_no,
            'debtorName': self.debtor_name,
            'debtorIdCard': self.debtor_id_card,
            'gender': self.gender,
            'birthday': self.birthday.isoformat() if self.birthday else None,
            'phones': self.phones,
            'addresses': self.addresses,
            'totalCases': self.total_cases,
            'totalDebt': float(self.total_debt) if self.total_debt else 0,
            'riskLevel': self.risk_level
        }


class CollectionRecord(Base):
    __tablename__ = 'collection_record'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50), default='')
    debtor_name = Column(String(50), default='')
    debtor_phone = Column(String(20), default='')
    
    follow_type = Column(String(50), default='')
    follow_result = Column(String(50), default='')
    follow_category = Column(String(50), default='')
    
    contact_name = Column(String(50), default='')
    contact_relation = Column(String(50), default='')
    contact_phone = Column(String(20), default='')
    
    call_duration = Column(Integer, default=0)
    call_status = Column(SmallInteger, default=0)
    
    promise_amount = Column(Numeric(15, 2), default=0)
    promise_date = Column(Date)
    
    follow_content = Column(Text)
    next_follow_time = Column(DateTime)
    
    location = Column(String(200), default='')
    visit_photos = Column(JSON)
    
    handler_id = Column(BigInteger, nullable=False)
    handler_name = Column(String(50), default='')
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'debtorName': self.debtor_name,
            'debtorPhone': self.debtor_phone,
            'followType': self.follow_type,
            'followResult': self.follow_result,
            'followCategory': self.follow_category,
            'contactName': self.contact_name,
            'contactRelation': self.contact_relation,
            'contactPhone': self.contact_phone,
            'callDuration': self.call_duration,
            'callStatus': self.call_status,
            'promiseAmount': float(self.promise_amount) if self.promise_amount else 0,
            'promiseDate': self.promise_date.isoformat() if self.promise_date else None,
            'followContent': self.follow_content,
            'nextFollowTime': self.next_follow_time.isoformat() if self.next_follow_time else None,
            'location': self.location,
            'visitPhotos': self.visit_photos,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class PaymentRecord(Base):
    __tablename__ = 'payment_record'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    payment_no = Column(String(50), nullable=False, unique=True)
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50), default='')
    
    payment_amount = Column(Numeric(15, 2), nullable=False)
    principal_amount = Column(Numeric(15, 2), default=0)
    interest_amount = Column(Numeric(15, 2), default=0)
    penalty_amount = Column(Numeric(15, 2), default=0)
    lawsuit_fee = Column(Numeric(15, 2), default=0)
    payment_type = Column(String(50), default='')
    payment_method = Column(String(50), default='')
    
    payment_date = Column(Date, nullable=False)
    payment_account = Column(String(100), default='')
    payment_voucher = Column(String(500), default='')
    
    verify_status = Column(SmallInteger, default=0)
    verify_time = Column(DateTime)
    verify_user_id = Column(BigInteger)
    verify_user_name = Column(String(50), default='')
    verify_remark = Column(String(500), default='')
    
    collector_id = Column(BigInteger, nullable=False)
    collector_name = Column(String(50), default='')
    
    is_settled = Column(SmallInteger, default=0)
    commission_user_id = Column(BigInteger)
    commission_user_name = Column(String(50), default='')
    
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'paymentNo': self.payment_no,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'paymentAmount': float(self.payment_amount) if self.payment_amount else 0,
            'principalAmount': float(self.principal_amount) if self.principal_amount else 0,
            'interestAmount': float(self.interest_amount) if self.interest_amount else 0,
            'penaltyAmount': float(self.penalty_amount) if self.penalty_amount else 0,
            'lawsuitFee': float(self.lawsuit_fee) if self.lawsuit_fee else 0,
            'paymentType': self.payment_type,
            'paymentMethod': self.payment_method,
            'paymentDate': self.payment_date.isoformat() if self.payment_date else None,
            'paymentAccount': self.payment_account,
            'paymentVoucher': self.payment_voucher,
            'verifyStatus': self.verify_status,
            'verifyTime': self.verify_time.isoformat() if self.verify_time else None,
            'verifyUserId': self.verify_user_id,
            'verifyUserName': self.verify_user_name,
            'verifyRemark': self.verify_remark,
            'collectorId': self.collector_id,
            'collectorName': self.collector_name,
            'operatorName': self.collector_name,
            'isSettled': self.is_settled,
            'commissionUserId': self.commission_user_id,
            'commissionUserName': self.commission_user_name,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class CommissionRecord(Base):
    __tablename__ = 'commission_record'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    commission_no = Column(String(50), nullable=False, unique=True)
    
    user_id = Column(BigInteger, nullable=False)
    user_name = Column(String(50), default='')
    
    payment_id = Column(BigInteger, nullable=False)
    payment_no = Column(String(50), default='')
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50), default='')
    
    payment_amount = Column(Numeric(15, 2), nullable=False)
    commission_rate = Column(Numeric(5, 4), default=0)
    commission_amount = Column(Numeric(15, 2), nullable=False)
    
    commission_type = Column(String(50), default='')
    
    confirm_status = Column(SmallInteger, default=0)
    confirm_time = Column(DateTime)
    confirm_user_id = Column(BigInteger)
    
    salary_month = Column(String(20), default='')
    salary_id = Column(BigInteger)
    
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'commissionNo': self.commission_no,
            'userId': self.user_id,
            'userName': self.user_name,
            'paymentId': self.payment_id,
            'paymentNo': self.payment_no,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'paymentAmount': float(self.payment_amount) if self.payment_amount else 0,
            'commissionRate': float(self.commission_rate) if self.commission_rate else 0,
            'commissionAmount': float(self.commission_amount) if self.commission_amount else 0,
            'commissionType': self.commission_type,
            'confirmStatus': self.confirm_status,
            'confirmTime': self.confirm_time.isoformat() if self.confirm_time else None,
            'salaryMonth': self.salary_month,
            'remark': self.remark
        }


class CaseAssignHistory(Base):
    __tablename__ = 'case_assign_history'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50), default='')
    
    old_handler_id = Column(BigInteger)
    old_handler_name = Column(String(50), default='')
    new_handler_id = Column(BigInteger, nullable=False)
    new_handler_name = Column(String(50), default='')
    
    assign_type = Column(String(20), default='manual')
    assign_reason = Column(String(500), default='')
    
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'oldHandlerId': self.old_handler_id,
            'oldHandlerName': self.old_handler_name,
            'newHandlerId': self.new_handler_id,
            'newHandlerName': self.new_handler_name,
            'assignType': self.assign_type,
            'assignReason': self.assign_reason,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class ImportTemplate(Base):
    __tablename__ = 'import_template'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    template_name = Column(String(100), nullable=False)
    template_code = Column(String(50), default='')
    project_id = Column(BigInteger)
    
    field_mapping = Column(JSON)
    required_fields = Column(JSON)
    
    header_row = Column(Integer, default=1)
    data_start_row = Column(Integer, default=2)
    
    remark = Column(String(500), default='')
    status = Column(SmallInteger, default=1)
    del_flag = Column(SmallInteger, default=0)
    
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'templateName': self.template_name,
            'templateCode': self.template_code,
            'projectId': self.project_id,
            'fieldMapping': self.field_mapping,
            'requiredFields': self.required_fields,
            'headerRow': self.header_row,
            'dataStartRow': self.data_start_row,
            'remark': self.remark,
            'status': self.status,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class ImportLog(Base):
    __tablename__ = 'import_log'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    batch_no = Column(String(50), nullable=False)
    template_id = Column(BigInteger)
    project_id = Column(BigInteger)
    
    file_name = Column(String(200), default='')
    file_path = Column(String(500), default='')
    
    total_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    fail_count = Column(Integer, default=0)
    duplicate_count = Column(Integer, default=0)
    
    error_file = Column(String(500), default='')
    error_data = Column(JSON, default=None)
    status = Column(SmallInteger, default=0)
    
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'batchNo': self.batch_no,
            'templateId': self.template_id,
            'projectId': self.project_id,
            'fileName': self.file_name,
            'totalCount': self.total_count,
            'successCount': self.success_count,
            'failCount': self.fail_count,
            'duplicateCount': self.duplicate_count,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class CaseContact(Base):
    __tablename__ = 'case_contact'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_id = Column(BigInteger, nullable=False)
    contact_name = Column(String(50), default='')
    contact_relation = Column(String(50), default='')
    contact_phone = Column(String(100), default='')
    contact_address = Column(String(500), default='')
    is_primary = Column(SmallInteger, default=0)
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'contactName': self.contact_name,
            'contactRelation': self.contact_relation,
            'contactPhone': self.contact_phone,
            'contactAddress': self.contact_address,
            'isPrimary': self.is_primary,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class CaseAddress(Base):
    __tablename__ = 'case_address'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_id = Column(BigInteger, nullable=False)
    address_type = Column(String(50), default='')
    address = Column(String(500), default='')
    province = Column(String(50), default='')
    city = Column(String(50), default='')
    district = Column(String(50), default='')
    is_valid = Column(SmallInteger, default=1)
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'addressType': self.address_type,
            'address': self.address,
            'province': self.province,
            'city': self.city,
            'district': self.district,
            'isValid': self.is_valid,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class CaseLog(Base):
    __tablename__ = 'case_log'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_id = Column(BigInteger, nullable=False)
    log_type = Column(String(50), default='')
    log_content = Column(Text)
    operator_id = Column(BigInteger)
    operator_name = Column(String(50), default='')
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'logType': self.log_type,
            'logContent': self.log_content,
            'operatorId': self.operator_id,
            'operatorName': self.operator_name,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class CaseOfficialFee(Base):
    __tablename__ = 'case_official_fee'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_id = Column(BigInteger, nullable=False)
    fee_type = Column(String(50), default='')
    fee_amount = Column(Numeric(15, 2), default=0)
    apply_date = Column(Date)
    pay_date = Column(Date)
    status = Column(String(20), default='applied')
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'feeType': self.fee_type,
            'feeAmount': float(self.fee_amount) if self.fee_amount else 0,
            'applyDate': self.apply_date.isoformat() if self.apply_date else None,
            'payDate': self.pay_date.isoformat() if self.pay_date else None,
            'status': self.status,
            'remark': self.remark,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class VisitOrder(Base):
    __tablename__ = 'visit_order'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    visit_no = Column(String(50), nullable=False, unique=True)
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50), default='')
    debtor_name = Column(String(50), default='')
    
    handler_id = Column(BigInteger)
    handler_name = Column(String(50), default='')
    
    address_id = Column(BigInteger)
    address_type = Column(String(50), default='')
    province = Column(String(50), default='')
    city = Column(String(50), default='')
    district = Column(String(50), default='')
    detail_address = Column(String(500), default='')
    full_address = Column(String(500), default='')
    
    visit_purpose = Column(String(50), default='')
    remark = Column(String(500), default='')
    
    status = Column(SmallInteger, default=-1)
    
    applicant_id = Column(BigInteger, nullable=False)
    applicant_name = Column(String(50), default='')
    apply_time = Column(DateTime, default=datetime.now)
    
    approve_user_id = Column(BigInteger)
    approve_user_name = Column(String(50), default='')
    approve_time = Column(DateTime)
    approve_remark = Column(String(500), default='')
    
    work_order_id = Column(BigInteger)
    
    visit_time = Column(DateTime)
    visit_result = Column(Text)
    visit_photos = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'visitNo': self.visit_no,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'debtorName': self.debtor_name,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'addressId': self.address_id,
            'addressType': self.address_type,
            'province': self.province,
            'city': self.city,
            'district': self.district,
            'detailAddress': self.detail_address,
            'fullAddress': self.full_address,
            'visitPurpose': self.visit_purpose,
            'remark': self.remark,
            'status': self.status,
            'applicantId': self.applicant_id,
            'applicantName': self.applicant_name,
            'applyTime': self.apply_time.isoformat() if self.apply_time else None,
            'approveUserId': self.approve_user_id,
            'approveUserName': self.approve_user_name,
            'approveTime': self.approve_time.isoformat() if self.approve_time else None,
            'approveRemark': self.approve_remark,
            'workOrderId': self.work_order_id,
            'visitTime': self.visit_time.isoformat() if self.visit_time else None,
            'visitResult': self.visit_result,
            'visitPhotos': self.visit_photos,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class LawsuitCase(Base):
    __tablename__ = 'lawsuit_case'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    lawsuit_no = Column(String(50), nullable=False, unique=True)
    case_id = Column(BigInteger, nullable=False)
    case_no = Column(String(50), default='')
    court_name = Column(String(100), default='')
    case_type = Column(String(50), default='')
    lawsuit_amount = Column(Numeric(15, 2), default=0)
    lawsuit_status = Column(SmallInteger, default=0)
    lawsuit_stage = Column(String(50), default='')
    filing_date = Column(Date)
    hearing_date = Column(Date)
    judgment_date = Column(Date)
    judgment_result = Column(Text)
    execution_status = Column(SmallInteger, default=0)
    lawyer_id = Column(BigInteger)
    lawyer_name = Column(String(50), default='')
    assistant_id = Column(BigInteger)
    assistant_name = Column(String(50), default='')
    court_fee = Column(Numeric(15, 2), default=0)
    lawyer_fee = Column(Numeric(15, 2), default=0)
    other_fee = Column(Numeric(15, 2), default=0)
    remark = Column(Text)
    status = Column(SmallInteger, default=1)
    del_flag = Column(SmallInteger, default=0)
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'lawsuitNo': self.lawsuit_no,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'courtName': self.court_name,
            'caseType': self.case_type,
            'lawsuitAmount': float(self.lawsuit_amount) if self.lawsuit_amount else 0,
            'lawsuitStatus': self.lawsuit_status,
            'lawsuitStage': self.lawsuit_stage,
            'filingDate': self.filing_date.isoformat() if self.filing_date else None,
            'hearingDate': self.hearing_date.isoformat() if self.hearing_date else None,
            'judgmentDate': self.judgment_date.isoformat() if self.judgment_date else None,
            'judgmentResult': self.judgment_result,
            'executionStatus': self.execution_status,
            'lawyerId': self.lawyer_id,
            'lawyerName': self.lawyer_name,
            'assistantId': self.assistant_id,
            'assistantName': self.assistant_name,
            'courtFee': float(self.court_fee) if self.court_fee else 0,
            'lawyerFee': float(self.lawyer_fee) if self.lawyer_fee else 0,
            'otherFee': float(self.other_fee) if self.other_fee else 0,
            'remark': self.remark,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class LawsuitProgress(Base):
    __tablename__ = 'lawsuit_progress'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    lawsuit_id = Column(BigInteger, nullable=False)
    lawsuit_no = Column(String(50), default='')
    progress_type = Column(String(50), default='')
    progress_content = Column(Text)
    progress_time = Column(DateTime, default=datetime.now)
    attachments = Column(JSON)
    handler_id = Column(BigInteger)
    handler_name = Column(String(50), default='')
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'lawsuitId': self.lawsuit_id,
            'lawsuitNo': self.lawsuit_no,
            'progressType': self.progress_type,
            'progressContent': self.progress_content,
            'progressTime': self.progress_time.isoformat() if self.progress_time else None,
            'attachments': self.attachments,
            'handlerId': self.handler_id,
            'handlerName': self.handler_name,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class LawsuitFeeDetail(Base):
    __tablename__ = 'lawsuit_fee_detail'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    lawsuit_id = Column(BigInteger, nullable=False)
    lawsuit_no = Column(String(50), default='')
    fee_type = Column(String(50), nullable=False)
    fee_amount = Column(Numeric(15, 2), nullable=False)
    fee_date = Column(Date)
    pay_status = Column(SmallInteger, default=0)
    pay_time = Column(DateTime)
    sync_to_debt = Column(SmallInteger, default=0)
    sync_time = Column(DateTime)
    sync_debt_detail_id = Column(BigInteger)
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'lawsuitId': self.lawsuit_id,
            'lawsuitNo': self.lawsuit_no,
            'feeType': self.fee_type,
            'feeAmount': float(self.fee_amount) if self.fee_amount else 0,
            'feeDate': self.fee_date.isoformat() if self.fee_date else None,
            'payStatus': self.pay_status,
            'payTime': self.pay_time.isoformat() if self.pay_time else None,
            'syncToDebt': self.sync_to_debt,
            'syncTime': self.sync_time.isoformat() if self.sync_time else None,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class LawsuitPool(Base):
    __tablename__ = 'lawsuit_pool'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    pool_no = Column(String(32))
    case_id = Column(BigInteger)
    case_no = Column(String(32))
    debtor_name = Column(String(64))
    debtor_phone = Column(String(20))
    debt_amount = Column(Numeric(12, 2), default=0)
    overdue_days = Column(Integer, default=0)
    submitter_id = Column(BigInteger)
    submitter_name = Column(String(32))
    submit_reason = Column(Text)
    urgent_level = Column(String(4), default='P2')
    status = Column(SmallInteger, default=0)
    lawyer_id = Column(BigInteger)
    lawyer_name = Column(String(32))
    take_time = Column(DateTime)
    lawsuit_id = Column(BigInteger)
    del_flag = Column(SmallInteger, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'poolNo': self.pool_no,
            'caseId': self.case_id,
            'caseNo': self.case_no,
            'debtorName': self.debtor_name,
            'debtorPhone': self.debtor_phone,
            'debtAmount': float(self.debt_amount) if self.debt_amount else 0,
            'overdueDays': self.overdue_days,
            'submitterId': self.submitter_id,
            'submitterName': self.submitter_name,
            'submitReason': self.submit_reason,
            'urgentLevel': self.urgent_level,
            'status': self.status,
            'lawyerId': self.lawyer_id,
            'lawyerName': self.lawyer_name,
            'takeTime': self.take_time.isoformat() if self.take_time else None,
            'lawsuitId': self.lawsuit_id,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class ProjectTemplate(Base):
    __tablename__ = 'project_template'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, nullable=False)
    template_id = Column(BigInteger, nullable=False)
    is_default = Column(SmallInteger, default=0)
    created_at = Column(DateTime, default=datetime.now)
    created_by = Column(BigInteger)
    
    def to_dict(self):
        return {
            'id': self.id,
            'projectId': self.project_id,
            'templateId': self.template_id,
            'isDefault': self.is_default,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class RepaymentRecord(Base):
    __tablename__ = 'repayment_record'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    case_id = Column(BigInteger, nullable=False)
    project_id = Column(BigInteger, nullable=False)
    repayment_no = Column(String(50))
    amount = Column(Numeric(15, 2), nullable=False, default=0)
    principal_amount = Column(Numeric(15, 2), default=0)
    interest_amount = Column(Numeric(15, 2), default=0)
    penalty_amount = Column(Numeric(15, 2), default=0)
    repayment_date = Column(Date, nullable=False)
    repayment_type = Column(String(20))
    payer_name = Column(String(100))
    payer_account = Column(String(50))
    receipt_no = Column(String(50))
    voucher_url = Column(String(500))
    remark = Column(String(500))
    operator_id = Column(BigInteger)
    operator_name = Column(String(50))
    status = Column(SmallInteger, default=1)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'projectId': self.project_id,
            'repaymentNo': self.repayment_no,
            'amount': float(self.amount) if self.amount else 0,
            'principalAmount': float(self.principal_amount) if self.principal_amount else 0,
            'interestAmount': float(self.interest_amount) if self.interest_amount else 0,
            'penaltyAmount': float(self.penalty_amount) if self.penalty_amount else 0,
            'repaymentDate': self.repayment_date.isoformat() if self.repayment_date else None,
            'repaymentType': self.repayment_type,
            'payerName': self.payer_name,
            'payerAccount': self.payer_account,
            'receiptNo': self.receipt_no,
            'voucherUrl': self.voucher_url,
            'remark': self.remark,
            'operatorId': self.operator_id,
            'operatorName': self.operator_name,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class ProjectMember(Base):
    __tablename__ = 'project_member'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, nullable=False)
    user_id = Column(BigInteger, nullable=False)
    user_name = Column(String(50))
    role_code = Column(String(20), nullable=False, default='member')
    permissions = Column(JSON)
    join_date = Column(Date)
    status = Column(SmallInteger, default=1)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'projectId': self.project_id,
            'userId': self.user_id,
            'userName': self.user_name,
            'roleCode': self.role_code,
            'permissions': self.permissions or {},
            'joinDate': self.join_date.isoformat() if self.join_date else None,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
