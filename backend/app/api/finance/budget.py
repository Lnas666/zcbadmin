from flask import Blueprint, request, g
from app import db_session
from app.models.case import CommissionRecord
from app.models.system import SysUser, SysDept
from app.utils.auth import token_required
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date
from decimal import Decimal
import uuid

bp = Blueprint('budget', __name__)


class BudgetRecord:
    pass


@bp.route('/list', methods=['GET'])
@token_required
def get_budget_list():
    """获取收支列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('perPage', 20))
        
        project_id = request.args.get('projectId', '')
        budget_type = request.args.get('budgetType', '')
        direction = request.args.get('direction', '')
        start_date = request.args.get('startDate', '')
        end_date = request.args.get('endDate', '')
        
        query = db_session.execute(
            "SELECT * FROM finance_budget WHERE 1=1"
        )
        
        total = 0
        list_data = []
        
        total_income = 0
        total_expense = 0
        month_income = 0
        
        try:
            result = db_session.execute("SELECT COALESCE(SUM(amount), 0) as total FROM finance_budget WHERE direction = 'income'")
            row = result.fetchone()
            total_income = float(row[0]) if row else 0
            
            result = db_session.execute("SELECT COALESCE(SUM(amount), 0) as total FROM finance_budget WHERE direction = 'expense'")
            row = result.fetchone()
            total_expense = float(row[0]) if row else 0
            
            month_start = date.today().replace(day=1)
            result = db_session.execute(
                "SELECT COALESCE(SUM(amount), 0) as total FROM finance_budget WHERE direction = 'income' AND budget_date >= :start",
                {'start': month_start}
            )
            row = result.fetchone()
            month_income = float(row[0]) if row else 0
        except:
            pass
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': list_data,
                'total': total,
                'stats': {
                    'totalIncome': total_income,
                    'totalExpense': total_expense,
                    'netProfit': total_income - total_expense,
                    'monthIncome': month_income
                }
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('', methods=['POST'])
@token_required
def add_budget():
    """新增收支记录"""
    try:
        data = request.get_json()
        
        user = db_session.query(SysUser).get(g.current_user_id)
        
        budget_no = f"BGT{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
        
        try:
            db_session.execute(
                """INSERT INTO finance_budget 
                (id, budget_no, project_id, project_name, budget_type, direction, amount, 
                 budget_date, category, operator_id, operator_name, remark, created_at)
                VALUES (:id, :no, :pid, :pname, :type, :dir, :amount, :bdate, :cat, :oid, :oname, :remark, :ctime)""",
                {
                    'id': generate_distributed_id(),
                    'no': budget_no,
                    'pid': data.get('projectId'),
                    'pname': data.get('projectName', ''),
                    'type': data.get('budgetType'),
                    'dir': data.get('direction'),
                    'amount': Decimal(str(data.get('amount', 0))),
                    'bdate': datetime.strptime(data.get('budgetDate'), '%Y-%m-%d').date() if data.get('budgetDate') else date.today(),
                    'cat': data.get('category', ''),
                    'oid': g.current_user_id,
                    'oname': user.real_name if user else '',
                    'remark': data.get('remark', ''),
                    'ctime': datetime.now()
                }
            )
            db_session.commit()
        except Exception as e:
            db_session.rollback()
            return {'code': 400, 'message': f'数据库操作失败: {str(e)}'}
        
        return {'code': 0, 'message': '新增成功'}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:budget_id>', methods=['PUT'])
@token_required
def update_budget(budget_id):
    """更新收支记录"""
    try:
        data = request.get_json()
        
        db_session.execute(
            """UPDATE finance_budget SET 
               project_id = :pid, budget_type = :type, direction = :dir, 
               amount = :amount, budget_date = :bdate, category = :cat, 
               remark = :remark, updated_at = :utime
               WHERE id = :id""",
            {
                'id': budget_id,
                'pid': data.get('projectId'),
                'type': data.get('budgetType'),
                'dir': data.get('direction'),
                'amount': Decimal(str(data.get('amount', 0))),
                'bdate': datetime.strptime(data.get('budgetDate'), '%Y-%m-%d').date() if data.get('budgetDate') else date.today(),
                'cat': data.get('category', ''),
                'remark': data.get('remark', ''),
                'utime': datetime.now()
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/<int:budget_id>', methods=['DELETE'])
@token_required
def delete_budget(budget_id):
    """删除收支记录"""
    try:
        db_session.execute("DELETE FROM finance_budget WHERE id = :id", {'id': budget_id})
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
