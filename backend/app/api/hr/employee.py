from flask import Blueprint, request, jsonify, g
from app import db_session
from app.models.system import SysDept, SysRole, SysUser
from app.models.hr import HrEmployee, HrContractRemind
from app.utils.auth import token_required
from app.utils.validators import validate_phone, validate_email, validate_id_card
from app.utils.logger import log_error
from datetime import datetime, timedelta
from sqlalchemy import or_, and_
import json

bp = Blueprint('hr', __name__, url_prefix='/hr')

@bp.route('/employee/list', methods=['GET'])
@token_required
def get_employee_list():
    try:
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 20))
        realName = request.args.get('realName', '')
        employeeNo = request.args.get('employeeNo', '')
        deptId = request.args.get('deptId')
        status = request.args.get('status')
        
        query = db_session.query(HrEmployee)
        
        if realName:
            query = query.filter(HrEmployee.real_name.like(f'%{realName}%'))
        if employeeNo:
            query = query.filter(HrEmployee.employee_no.like(f'%{employeeNo}%'))
        if deptId:
            query = query.filter(HrEmployee.dept_id == int(deptId))
        if status:
            query = query.filter(HrEmployee.status == int(status))
        
        total = query.count()
        list_data = query.order_by(HrEmployee.created_at.desc()).offset((page - 1) * pageSize).limit(pageSize).all()
        
        remind_count = db_session.query(HrEmployee).filter(
            HrEmployee.status == 1,
            HrEmployee.contract_end_date != None,
            HrEmployee.contract_end_date <= datetime.now().date() + timedelta(days=30),
            HrEmployee.contract_end_date >= datetime.now().date()
        ).count()
        
        return jsonify({
            'code': 0,
            'data': {
                'list': [e.to_dict() for e in list_data],
                'total': total,
                'remindCount': remind_count
            }
        })
    except Exception as e:
        return jsonify({'code': 1, 'message': str(e)})

@bp.route('/employee/add', methods=['POST'])
@token_required
def add_employee():
    try:
        data = request.get_json()
        current_user = g.user
        
        if not data.get('realName'):
            return jsonify({'code': 1, 'message': '姓名不能为空'})
        if not data.get('employeeNo'):
            return jsonify({'code': 1, 'message': '工号不能为空'})
        
        phone = data.get('phone')
        if phone and not validate_phone(phone):
            return jsonify({'code': 1, 'message': '手机号格式不正确'})
        
        email = data.get('email')
        if email and not validate_email(email):
            return jsonify({'code': 1, 'message': '邮箱格式不正确'})
        
        id_card = data.get('idCard')
        if id_card and not validate_id_card(id_card):
            return jsonify({'code': 1, 'message': '身份证号格式不正确'})
        
        employee = HrEmployee(
            employee_no=data.get('employeeNo'),
            real_name=data.get('realName'),
            gender=data.get('gender', 1),
            birth_date=data.get('birthDate'),
            id_card=data.get('idCard'),
            phone=data.get('phone'),
            email=data.get('email'),
            dept_id=data.get('deptId'),
            dept_name=data.get('deptName'),
            position=data.get('position'),
            role_id=data.get('roleId'),
            role_name=data.get('roleName'),
            entry_date=data.get('entryDate'),
            probation_end_date=data.get('probationEndDate'),
            contract_type=data.get('contractType', 1),
            contract_count=data.get('contractCount', 1),
            contract_start_date=data.get('contractStartDate'),
            contract_end_date=data.get('contractEndDate'),
            status=data.get('status', 1),
            education=data.get('education'),
            school=data.get('school'),
            major=data.get('major'),
            address=data.get('address'),
            emergency_contact=data.get('emergencyContact'),
            emergency_phone=data.get('emergencyPhone'),
            bank_name=data.get('bankName'),
            bank_account=data.get('bankAccount'),
            remark=data.get('remark'),
            created_by=current_user.get('id')
        )
        
        db_session.add(employee)
        db_session.commit()
        
        return jsonify({'code': 0, 'message': '新增成功', 'data': {'id': employee.id}})
    except Exception as e:
        log_error(f"新增员工失败: {e}", module='employee')
        db_session.rollback()
        return jsonify({'code': 1, 'message': str(e)})

@bp.route('/employee/update', methods=['POST'])
@token_required
def update_employee():
    try:
        data = request.get_json()
        current_user = g.user
        
        if not data.get('id'):
            return jsonify({'code': 1, 'message': '员工ID不能为空'})
        if not data.get('realName'):
            return jsonify({'code': 1, 'message': '姓名不能为空'})
        
        phone = data.get('phone')
        if phone and not validate_phone(phone):
            return jsonify({'code': 1, 'message': '手机号格式不正确'})
        
        email = data.get('email')
        if email and not validate_email(email):
            return jsonify({'code': 1, 'message': '邮箱格式不正确'})
        
        id_card = data.get('idCard')
        if id_card and not validate_id_card(id_card):
            return jsonify({'code': 1, 'message': '身份证号格式不正确'})
        
        employee = db_session.query(HrEmployee).filter(HrEmployee.id == data.get('id')).first()
        if not employee:
            return jsonify({'code': 1, 'message': '员工不存在'})
        
        employee.employee_no = data.get('employeeNo')
        employee.real_name = data.get('realName')
        employee.gender = data.get('gender', 1)
        employee.birth_date = data.get('birthDate')
        employee.id_card = data.get('idCard')
        employee.phone = data.get('phone')
        employee.email = data.get('email')
        employee.dept_id = data.get('deptId')
        employee.dept_name = data.get('deptName')
        employee.position = data.get('position')
        employee.role_id = data.get('roleId')
        employee.role_name = data.get('roleName')
        employee.entry_date = data.get('entryDate')
        employee.probation_end_date = data.get('probationEndDate')
        employee.contract_type = data.get('contractType', 1)
        employee.contract_count = data.get('contractCount', 1)
        employee.contract_start_date = data.get('contractStartDate')
        employee.contract_end_date = data.get('contractEndDate')
        employee.status = data.get('status', 1)
        employee.education = data.get('education')
        employee.school = data.get('school')
        employee.major = data.get('major')
        employee.address = data.get('address')
        employee.emergency_contact = data.get('emergencyContact')
        employee.emergency_phone = data.get('emergencyPhone')
        employee.bank_name = data.get('bankName')
        employee.bank_account = data.get('bankAccount')
        employee.remark = data.get('remark')
        employee.updated_by = current_user.get('id')
        
        db_session.commit()
        
        return jsonify({'code': 0, 'message': '修改成功'})
    except Exception as e:
        log_error(f"更新员工失败: {e}", module='employee')
        db_session.rollback()
        return jsonify({'code': 1, 'message': str(e)})

@bp.route('/employee/renew', methods=['POST'])
@token_required
def renew_contract():
    try:
        data = request.get_json()
        current_user = g.user
        
        employee = db_session.query(HrEmployee).filter(HrEmployee.id == data.get('employeeId')).first()
        if not employee:
            return jsonify({'code': 1, 'message': '员工不存在'})
        
        employee.contract_end_date = data.get('newEndDate')
        employee.contract_count = (employee.contract_count or 1) + 1
        employee.updated_by = current_user.get('id')
        
        db_session.commit()
        
        return jsonify({'code': 0, 'message': '续签成功'})
    except Exception as e:
        log_error(f"续签合同失败: {e}", module='employee')
        db_session.rollback()
        return jsonify({'code': 1, 'message': str(e)})

@bp.route('/employee/leave', methods=['POST'])
@token_required
def handle_leave():
    try:
        data = request.get_json()
        current_user = g.user
        
        employee = db_session.query(HrEmployee).filter(HrEmployee.id == data.get('employeeId')).first()
        if not employee:
            return jsonify({'code': 1, 'message': '员工不存在'})
        
        employee.status = 2
        employee.leave_date = data.get('leaveDate')
        employee.leave_reason = data.get('leaveReason')
        employee.updated_by = current_user.get('id')
        
        db_session.commit()
        
        return jsonify({'code': 0, 'message': '离职办理成功'})
    except Exception as e:
        log_error(f"离职办理失败: {e}", module='employee')
        db_session.rollback()
        return jsonify({'code': 1, 'message': str(e)})

@bp.route('/employee/contract-remind', methods=['GET'])
@token_required
def get_contract_remind():
    try:
        employees = db_session.query(HrEmployee).filter(
            HrEmployee.status == 1,
            HrEmployee.contract_end_date != None,
            HrEmployee.contract_end_date <= datetime.now().date() + timedelta(days=30),
            HrEmployee.contract_end_date >= datetime.now().date()
        ).order_by(HrEmployee.contract_end_date).all()
        
        return jsonify({
            'code': 0,
            'data': [e.to_dict() for e in employees]
        })
    except Exception as e:
        log_error(f"获取合同提醒失败: {e}", module='employee')
        return jsonify({'code': 1, 'message': str(e)})

@bp.route('/employee/ignore-remind', methods=['POST'])
@token_required
def ignore_remind():
    try:
        data = request.get_json()
        remind = HrContractRemind(
            employee_id=data.get('employeeId'),
            status=3
        )
        db_session.add(remind)
        db_session.commit()
        
        return jsonify({'code': 0, 'message': '已忽略'})
    except Exception as e:
        log_error(f"忽略提醒失败: {e}", module='employee')
        db_session.rollback()
        return jsonify({'code': 1, 'message': str(e)})
