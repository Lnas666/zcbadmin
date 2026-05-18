from app import Base
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, SmallInteger, Integer, DateTime, Date, JSON, Numeric


class SysDept(Base):
    __tablename__ = 'sys_dept'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    parent_id = Column(BigInteger, default=0)
    ancestors = Column(String(500), default='')
    dept_name = Column(String(50), nullable=False)
    dept_code = Column(String(50), default='')
    dept_path = Column(String(500), default='')
    level = Column(Integer, default=1)
    sort = Column(Integer, default=0)
    leader_id = Column(BigInteger)
    leader_name = Column(String(50), default='')
    phone = Column(String(20), default='')
    email = Column(String(100), default='')
    status = Column(SmallInteger, default=1)
    del_flag = Column(SmallInteger, default=0)
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'parentId': self.parent_id,
            'ancestors': self.ancestors,
            'deptName': self.dept_name,
            'deptCode': self.dept_code,
            'deptPath': self.dept_path,
            'level': self.level,
            'sort': self.sort,
            'leaderId': self.leader_id,
            'leaderName': self.leader_name,
            'phone': self.phone,
            'email': self.email,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class SysPost(Base):
    __tablename__ = 'sys_post'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    post_code = Column(String(50), nullable=False, unique=True)
    post_name = Column(String(100), nullable=False)
    post_category = Column(String(50), default='')
    dept_id = Column(BigInteger)
    post_level = Column(Integer, default=1)
    sort = Column(Integer, default=0)
    status = Column(SmallInteger, default=1)
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'postCode': self.post_code,
            'postName': self.post_name,
            'postCategory': self.post_category,
            'deptId': self.dept_id,
            'postLevel': self.post_level,
            'sort': self.sort,
            'status': self.status,
            'remark': self.remark
        }


class SysUser(Base):
    __tablename__ = 'sys_user'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_name = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    real_name = Column(String(50), nullable=False)
    user_code = Column(String(50), unique=True)
    
    gender = Column(SmallInteger, default=0)
    avatar = Column(String(255), default='')
    id_card = Column(String(20), default='')
    birthday = Column(Date)
    nation = Column(String(20), default='')
    native_place = Column(String(100), default='')
    political_status = Column(String(20), default='')
    education = Column(String(20), default='')
    degree = Column(String(20), default='')
    major = Column(String(50), default='')
    school = Column(String(100), default='')
    
    phone = Column(String(20), default='')
    email = Column(String(100), default='')
    wechat = Column(String(50), default='')
    qq = Column(String(20), default='')
    address = Column(String(500), default='')
    emergency_contact = Column(String(50), default='')
    emergency_phone = Column(String(20), default='')
    
    dept_id = Column(BigInteger)
    dept_name = Column(String(100), default='')
    post_id = Column(BigInteger)
    post_name = Column(String(100), default='')
    post_ids = Column(JSON)
    
    province = Column(String(50), default='')
    city = Column(String(50), default='')
    district = Column(String(50), default='')
    
    entry_date = Column(Date)
    regular_date = Column(Date)
    work_years = Column(Integer, default=0)
    work_status = Column(SmallInteger, default=2)
    
    bank_name = Column(String(100), default='')
    bank_account = Column(String(50), default='')
    social_security_no = Column(String(50), default='')
    housing_fund_no = Column(String(50), default='')
    base_salary = Column(Numeric(15, 2), default=0)
    
    user_type = Column(SmallInteger, default=1)
    status = Column(SmallInteger, default=1)
    del_flag = Column(SmallInteger, default=0)
    
    login_type = Column(SmallInteger, default=1)
    wx_openid = Column(String(100), default='')
    wx_unionid = Column(String(100), default='')
    mini_openid = Column(String(100), default='')
    
    salt = Column(String(50), default='')
    password_strength = Column(SmallInteger, default=1)
    pwd_error_count = Column(Integer, default=0)
    pwd_lock_time = Column(DateTime)
    pwd_expire_time = Column(DateTime)
    pwd_update_date = Column(Date)
    need_change_pwd = Column(SmallInteger, default=1)
    remember_token = Column(String(255), default='')
    
    login_ip = Column(String(50), default='')
    login_date = Column(DateTime)
    remark = Column(String(500), default='')
    
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self, include_sensitive=False):
        result = {
            'id': self.id,
            'userName': self.user_name,
            'realName': self.real_name,
            'userCode': self.user_code,
            'gender': self.gender,
            'avatar': self.avatar,
            'phone': self.phone,
            'email': self.email,
            'deptId': self.dept_id,
            'deptName': self.dept_name,
            'postId': self.post_id,
            'postName': self.post_name,
            'province': self.province,
            'city': self.city,
            'district': self.district,
            'entryDate': self.entry_date.isoformat() if self.entry_date else None,
            'workStatus': self.work_status,
            'status': self.status,
            'userType': self.user_type,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_sensitive:
            result.update({
                'idCard': self.id_card,
                'birthday': self.birthday.isoformat() if self.birthday else None,
                'education': self.education,
                'address': self.address,
                'emergencyContact': self.emergency_contact,
                'emergencyPhone': self.emergency_phone,
                'bankName': self.bank_name,
                'bankAccount': self.bank_account
            })
        
        return result


class SysRole(Base):
    __tablename__ = 'sys_role'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    role_name = Column(String(50), nullable=False)
    role_code = Column(String(50), nullable=True)
    dept_id = Column(BigInteger, nullable=True)
    role_type = Column(SmallInteger, default=1)
    data_scope = Column(SmallInteger, default=1)
    custom_dept_ids = Column(JSON)
    status = Column(SmallInteger, default=1)
    del_flag = Column(SmallInteger, default=0)
    remark = Column(String(500), default='')
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'roleName': self.role_name,
            'roleCode': self.role_code,
            'deptId': self.dept_id,
            'roleType': self.role_type,
            'dataScope': self.data_scope,
            'customDeptIds': self.custom_dept_ids,
            'status': self.status,
            'remark': self.remark,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }


class SysMenu(Base):
    __tablename__ = 'sys_menu'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    parent_id = Column(BigInteger, default=0)
    menu_name = Column(String(50), nullable=False)
    menu_code = Column(String(50), default='')
    menu_type = Column(SmallInteger, nullable=False)
    
    path = Column(String(255), default='')
    component = Column(String(255), default='')
    redirect = Column(String(255), default='')
    permission = Column(String(100), default='')
    
    icon = Column(String(100), default='')
    sort = Column(Integer, default=0)
    visible = Column(SmallInteger, default=1)
    status = Column(SmallInteger, default=1)
    
    is_frame = Column(SmallInteger, default=0)
    is_cache = Column(SmallInteger, default=0)
    
    menu_path = Column(String(500), default='')
    remark = Column(String(500), default='')
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'parentId': self.parent_id,
            'menuName': self.menu_name,
            'menuCode': self.menu_code,
            'menuType': self.menu_type,
            'path': self.path,
            'component': self.component,
            'redirect': self.redirect,
            'permission': self.permission,
            'icon': self.icon,
            'sort': self.sort,
            'visible': self.visible,
            'status': self.status,
            'isFrame': self.is_frame,
            'isCache': self.is_cache
        }


class SysUserRole(Base):
    __tablename__ = 'sys_user_role'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    role_id = Column(BigInteger, nullable=False)
    created_at = Column(DateTime, default=datetime.now)


class SysRoleMenu(Base):
    __tablename__ = 'sys_role_menu'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    role_id = Column(BigInteger, nullable=False)
    menu_id = Column(BigInteger, nullable=False)
    created_at = Column(DateTime, default=datetime.now)


class SysLoginLog(Base):
    __tablename__ = 'sys_login_log'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger)
    user_name = Column(String(50), default='')
    real_name = Column(String(50), default='')
    
    login_type = Column(SmallInteger, default=1)
    login_ip = Column(String(50), default='')
    login_location = Column(String(200), default='')
    login_device = Column(String(200), default='')
    login_browser = Column(String(100), default='')
    login_os = Column(String(100), default='')
    
    login_status = Column(SmallInteger, default=1)
    login_msg = Column(String(500), default='')
    login_time = Column(DateTime, default=datetime.now)
    
    token = Column(String(500), default='')
    token_expire_time = Column(DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'userName': self.user_name,
            'realName': self.real_name,
            'loginType': self.login_type,
            'loginIp': self.login_ip,
            'loginLocation': self.login_location,
            'loginDevice': self.login_device,
            'loginBrowser': self.login_browser,
            'loginOs': self.login_os,
            'loginStatus': self.login_status,
            'loginMsg': self.login_msg,
            'loginTime': self.login_time.isoformat() if self.login_time else None
        }


class SysUserOnline(Base):
    __tablename__ = 'sys_user_online'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(String(100), nullable=False, unique=True)
    user_id = Column(BigInteger, nullable=False)
    user_name = Column(String(50), default='')
    real_name = Column(String(50), default='')
    
    login_ip = Column(String(50), default='')
    login_location = Column(String(200), default='')
    login_device = Column(String(200), default='')
    login_browser = Column(String(100), default='')
    login_os = Column(String(100), default='')
    login_time = Column(DateTime)
    
    token = Column(String(500), default='')
    expire_time = Column(DateTime)
    
    status = Column(SmallInteger, default=1)
    last_access_time = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class SysDictType(Base):
    __tablename__ = 'sys_dict_type'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dict_name = Column(String(100), nullable=False)
    dict_type = Column(String(100), nullable=False, unique=True)
    status = Column(SmallInteger, default=1)
    remark = Column(String(500), default='')
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'dictName': self.dict_name,
            'dictType': self.dict_type,
            'status': self.status,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class SysDictData(Base):
    __tablename__ = 'sys_dict_data'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dict_type = Column(String(100), nullable=False)
    dict_label = Column(String(100), nullable=False)
    dict_value = Column(String(100), nullable=False)
    dict_sort = Column(Integer, default=0)
    css_class = Column(String(100), default='')
    list_class = Column(String(100), default='')
    is_default = Column(SmallInteger, default=0)
    status = Column(SmallInteger, default=1)
    remark = Column(String(500), default='')
    created_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'dictType': self.dict_type,
            'dictLabel': self.dict_label,
            'dictValue': self.dict_value,
            'dictSort': self.dict_sort,
            'cssClass': self.css_class,
            'listClass': self.list_class,
            'isDefault': self.is_default,
            'status': self.status,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class SysUserHistory(Base):
    __tablename__ = 'sys_user_history'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    field_name = Column(String(50), nullable=False)
    old_value = Column(String(500), default='')
    new_value = Column(String(500), default='')
    operator_id = Column(BigInteger)
    operator_name = Column(String(50), default='')
    remark = Column(String(500), default='')
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'fieldName': self.field_name,
            'oldValue': self.old_value,
            'newValue': self.new_value,
            'operatorId': self.operator_id,
            'operatorName': self.operator_name,
            'remark': self.remark,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
