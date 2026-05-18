from flask import Blueprint, request, g
from app import db_session
from app.models.case import CommissionRecord, PaymentRecord
from app.models.system import SysUser, SysDept
from app.utils.auth import token_required
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import text
import uuid

bp = Blueprint('salary', __name__)


@bp.route('/list', methods=['GET'])
@token_required
def get_salary_list():
    """获取工资列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        salary_month = request.args.get('salaryMonth', datetime.now().strftime('%Y-%m'))
        user_id = request.args.get('userId', '')
        confirm_status = request.args.get('confirmStatus', '')
        
        query = db_session.execute(
            text("""SELECT s.*, u.real_name as user_name, d.dept_name 
               FROM salary_record s 
               LEFT JOIN sys_user u ON s.user_id = u.id 
               LEFT JOIN sys_dept d ON u.dept_id = d.id
               WHERE s.salary_month = :month"""),
            {'month': salary_month}
        )
        
        list_data = []
        for row in query:
            list_data.append({
                'id': row.id,
                'userId': row.user_id,
                'userName': row.user_name,
                'deptName': row.dept_name,
                'salaryMonth': row.salary_month,
                'baseSalary': float(row.base_salary) if row.base_salary else 0,
                'performanceSalary': float(row.performance_salary) if row.performance_salary else 0,
                'commissionAmount': float(row.commission_amount) if row.commission_amount else 0,
                'overtimePay': float(row.overtime_pay) if row.overtime_pay else 0,
                'deduction': float(row.deduction) if row.deduction else 0,
                'totalSalary': float(row.total_salary) if row.total_salary else 0,
                'confirmStatus': row.confirm_status,
                'confirmTime': row.confirm_time.strftime('%Y-%m-%d %H:%M:%S') if row.confirm_time else None,
                'remark': row.remark
            })
        
        total = len(list_data)
        
        month_total = sum(item['totalSalary'] for item in list_data)
        confirmed_amount = sum(item['totalSalary'] for item in list_data if item['confirmStatus'] == 1)
        pending_amount = sum(item['totalSalary'] for item in list_data if item['confirmStatus'] == 0)
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': list_data,
                'total': total,
                'stats': {
                    'monthTotal': month_total,
                    'confirmedAmount': confirmed_amount,
                    'pendingAmount': pending_amount,
                    'userCount': total
                }
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/calculate', methods=['POST'])
@token_required
def calculate_salary():
    """核算工资"""
    try:
        data = request.get_json()
        salary_month = data.get('salaryMonth', datetime.now().strftime('%Y-%m'))
        
        users = db_session.query(SysUser).filter(SysUser.del_flag == 0).all()
        
        for user in users:
            commissions = db_session.query(CommissionRecord).filter(
                CommissionRecord.user_id == user.id,
                CommissionRecord.salary_month == salary_month
            ).all()
            
            commission_amount = sum(float(c.commission_amount or 0) for c in commissions)
            
            base_salary = float(user.base_salary or 0)
            performance_salary = 0
            overtime_pay = 0
            deduction = 0
            total_salary = base_salary + performance_salary + commission_amount + overtime_pay - deduction
            
            existing = db_session.execute(
                text("SELECT id FROM salary_record WHERE user_id = :uid AND salary_month = :month"),
                {'uid': user.id, 'month': salary_month}
            ).fetchone()
            
            if existing:
                db_session.execute(
                    text("""UPDATE salary_record SET 
                       base_salary = :base, performance_salary = :perf, commission_amount = :comm,
                       overtime_pay = :ot, deduction = :ded, total_salary = :total, updated_at = :utime
                       WHERE id = :id"""),
                    {
                        'id': existing[0],
                        'base': base_salary,
                        'perf': performance_salary,
                        'comm': commission_amount,
                        'ot': overtime_pay,
                        'ded': deduction,
                        'total': total_salary,
                        'utime': datetime.now()
                    }
                )
            else:
                salary_no = f"SAL{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
                db_session.execute(
                    text("""INSERT INTO salary_record 
                    (id, salary_no, user_id, salary_month, base_salary, performance_salary, 
                     commission_amount, overtime_pay, deduction, total_salary, confirm_status, created_at)
                    VALUES (:id, :no, :uid, :month, :base, :perf, :comm, :ot, :ded, :total, 0, :ctime)"""),
                    {
                        'id': generate_distributed_id(),
                        'no': salary_no,
                        'uid': user.id,
                        'month': salary_month,
                        'base': base_salary,
                        'perf': performance_salary,
                        'comm': commission_amount,
                        'ot': overtime_pay,
                        'ded': deduction,
                        'total': total_salary,
                        'ctime': datetime.now()
                    }
                )
        
        db_session.commit()
        
        return {'code': 0, 'message': f'核算完成，共 {len(users)} 人'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/push', methods=['POST'])
@token_required
def push_salary():
    """推送工资确认"""
    try:
        data = request.get_json()
        ids = data.get('ids', [])
        
        if not ids:
            return {'code': 400, 'message': '请选择要推送的工资记录'}
        
        for salary_id in ids:
            db_session.execute(
                text("UPDATE salary_record SET push_status = 1, push_time = :ptime WHERE id = :id"),
                {'id': salary_id, 'ptime': datetime.now()}
            )
        
        db_session.commit()
        
        return {'code': 0, 'message': f'推送成功，共 {len(ids)} 条'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:salary_id>', methods=['GET'])
@token_required
def get_salary_detail(salary_id):
    """获取工资详情"""
    try:
        row = db_session.execute(
            text("""SELECT s.*, u.real_name as user_name, d.dept_name 
               FROM salary_record s 
               LEFT JOIN sys_user u ON s.user_id = u.id 
               LEFT JOIN sys_dept d ON u.dept_id = d.id
               WHERE s.id = :id"""),
            {'id': salary_id}
        ).fetchone()
        
        if not row:
            return {'code': 404, 'message': '工资记录不存在'}
        
        commissions = db_session.query(CommissionRecord).filter(
            CommissionRecord.user_id == row.user_id,
            CommissionRecord.salary_month == row.salary_month
        ).all()
        
        commission_list = []
        for c in commissions:
            commission_list.append({
                'paymentNo': c.payment_no,
                'caseNo': c.case_no,
                'paymentAmount': float(c.payment_amount) if c.payment_amount else 0,
                'commissionRate': float(c.commission_rate) if c.commission_rate else 0,
                'commissionAmount': float(c.commission_amount) if c.commission_amount else 0
            })
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'id': row.id,
                'userId': row.user_id,
                'userName': row.user_name,
                'deptName': row.dept_name,
                'salaryMonth': row.salary_month,
                'baseSalary': float(row.base_salary) if row.base_salary else 0,
                'performanceSalary': float(row.performance_salary) if row.performance_salary else 0,
                'commissionAmount': float(row.commission_amount) if row.commission_amount else 0,
                'overtimePay': float(row.overtime_pay) if row.overtime_pay else 0,
                'deduction': float(row.deduction) if row.deduction else 0,
                'totalSalary': float(row.total_salary) if row.total_salary else 0,
                'confirmStatus': row.confirm_status,
                'confirmTime': row.confirm_time.strftime('%Y-%m-%d %H:%M:%S') if row.confirm_time else None,
                'remark': row.remark,
                'commissionList': commission_list
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/confirm', methods=['POST'])
@token_required
def confirm_salary():
    """人员确认工资"""
    try:
        data = request.get_json()
        salary_id = data.get('salaryId')
        
        db_session.execute(
            text("""UPDATE salary_record SET confirm_status = 1, confirm_time = :ctime 
               WHERE id = :id AND user_id = :uid"""),
            {'id': salary_id, 'uid': g.current_user_id, 'ctime': datetime.now()}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '确认成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
