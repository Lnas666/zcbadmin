from flask import Blueprint, request, g
from app import db_session
from app.models.case import CasePool, CaseLog, PaymentRecord
from app.models.system import SysUser, SysDept
from app.utils.auth import token_required
from datetime import datetime, date, timedelta
from decimal import Decimal

bp = Blueprint('management', __name__)


@bp.route('/business/stats', methods=['GET'])
@token_required
def get_business_stats():
    """获取业务统计数据"""
    try:
        project_id = request.args.get('projectId')
        
        today = date.today()
        month_start = today.replace(day=1)
        
        attendance_rate = 0
        try:
            result = db_session.execute(
                """SELECT COUNT(*) as total, 
                          SUM(CASE WHEN check_in_time IS NOT NULL THEN 1 ELSE 0 END) as attended
                   FROM attendance_record 
                   WHERE project_id = :pid AND attend_date = :today""",
                {'pid': project_id, 'today': today}
            )
            row = result.fetchone()
            if row and row[0] > 0:
                attendance_rate = round(row[1] / row[0] * 100, 1)
        except:
            pass
        
        today_follow = 0
        try:
            result = db_session.execute(
                """SELECT COUNT(*) FROM case_log 
                   WHERE project_id = :pid AND DATE(created_at) = :today AND log_type = 'follow'""",
                {'pid': project_id, 'today': today}
            )
            row = result.fetchone()
            today_follow = row[0] if row else 0
        except:
            pass
        
        today_record = 0
        try:
            result = db_session.execute(
                """SELECT COUNT(*) FROM case_log 
                   WHERE project_id = :pid AND DATE(created_at) = :today""",
                {'pid': project_id, 'today': today}
            )
            row = result.fetchone()
            today_record = row[0] if row else 0
        except:
            pass
        
        payment_amount = 0
        try:
            result = db_session.execute(
                """SELECT COALESCE(SUM(payment_amount), 0) FROM payment_record 
                   WHERE project_id = :pid AND verify_status = 1""",
                {'pid': project_id}
            )
            row = result.fetchone()
            payment_amount = float(row[0]) if row else 0
        except:
            pass
        
        expected_payment = 0
        try:
            result = db_session.execute(
                """SELECT COALESCE(SUM(expected_amount), 0) FROM expected_payment 
                   WHERE project_id = :pid AND status = 0""",
                {'pid': project_id}
            )
            row = result.fetchone()
            expected_payment = float(row[0]) if row else 0
        except:
            pass
        
        key_customer_count = 0
        try:
            result = db_session.execute(
                """SELECT COUNT(*) FROM case_pool 
                   WHERE project_id = :pid AND is_key_customer = 1""",
                {'pid': project_id}
            )
            row = result.fetchone()
            key_customer_count = row[0] if row else 0
        except:
            pass
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'attendanceRate': attendance_rate,
                'todayFollowCount': today_follow,
                'todayRecordCount': today_record,
                'paymentAmount': payment_amount,
                'expectedPayment': expected_payment,
                'keyCustomerCount': key_customer_count
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/business/stage-stats', methods=['GET'])
@token_required
def get_stage_stats():
    """获取案件阶段分布统计"""
    try:
        project_id = request.args.get('projectId')
        
        stage_list = []
        
        status_map = {
            0: ('待分配', '#909399'),
            1: ('催收中', '#e6a23c'),
            2: ('已结案', '#67c23a'),
            3: ('已暂停', '#f56c6c'),
            4: ('已停催', '#c0c4cc')
        }
        
        try:
            result = db_session.execute(
                """SELECT case_status, COUNT(*) as count
                   FROM case_pool
                   WHERE project_id = :pid AND del_flag = 0
                   GROUP BY case_status""",
                {'pid': project_id}
            )
            
            for row in result:
                status_info = status_map.get(row.case_status, ('未知', '#909399'))
                stage_list.append({
                    'value': row.count,
                    'name': status_info[0],
                    'itemStyle': {'color': status_info[1]}
                })
        except:
            pass
        
        try:
            result = db_session.execute(
                """SELECT COUNT(*) as count
                   FROM case_pool
                   WHERE project_id = :pid AND del_flag = 0 AND lawsuit_status >= 1""",
                {'pid': project_id}
            )
            row = result.fetchone()
            if row and row[0] > 0:
                stage_list.append({
                    'value': row[0],
                    'name': '已起诉',
                    'itemStyle': {'color': '#f56c6c'}
                })
        except:
            pass
        
        return {'code': 0, 'message': 'success', 'data': {'list': stage_list}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/business/efficiency', methods=['GET'])
@token_required
def get_efficiency():
    """获取催收效率分析"""
    try:
        project_id = request.args.get('projectId')
        stat_type = request.args.get('type', 'week')
        
        labels = []
        follow_counts = []
        valid_counts = []
        payment_counts = []
        
        today = date.today()
        
        if stat_type == 'week':
            for i in range(4):
                week_end = today - timedelta(weeks=i)
                week_start = week_end - timedelta(days=7)
                
                labels.insert(0, f'第{4-i}周')
                
                try:
                    result = db_session.execute(
                        """SELECT COUNT(*) FROM case_log 
                           WHERE project_id = :pid AND created_at >= :start AND created_at <= :end""",
                        {'pid': project_id, 'start': week_start, 'end': week_end}
                    )
                    follow_counts.insert(0, result.fetchone()[0] if result.fetchone() else 0)
                except:
                    follow_counts.insert(0, 0)
                
                try:
                    result = db_session.execute(
                        """SELECT COUNT(*) FROM case_log 
                           WHERE project_id = :pid AND created_at >= :start AND created_at <= :end 
                           AND log_content LIKE '%有效%'""",
                        {'pid': project_id, 'start': week_start, 'end': week_end}
                    )
                    valid_counts.insert(0, result.fetchone()[0] if result.fetchone() else 0)
                except:
                    valid_counts.insert(0, 0)
                
                try:
                    result = db_session.execute(
                        """SELECT COUNT(*) FROM payment_record 
                           WHERE project_id = :pid AND created_at >= :start AND created_at <= :end AND verify_status = 1""",
                        {'pid': project_id, 'start': week_start, 'end': week_end}
                    )
                    payment_counts.insert(0, result.fetchone()[0] if result.fetchone() else 0)
                except:
                    payment_counts.insert(0, 0)
        else:
            for i in range(6):
                month_end = today.replace(day=1) - timedelta(days=1) if i > 0 else today
                month_start = month_end.replace(day=1)
                
                labels.insert(0, month_start.strftime('%m月'))
                
                try:
                    result = db_session.execute(
                        """SELECT COUNT(*) FROM case_log 
                           WHERE project_id = :pid AND created_at >= :start AND created_at <= :end""",
                        {'pid': project_id, 'start': month_start, 'end': month_end}
                    )
                    follow_counts.insert(0, result.fetchone()[0] if result.fetchone() else 0)
                except:
                    follow_counts.insert(0, 0)
                
                try:
                    result = db_session.execute(
                        """SELECT COUNT(*) FROM case_log 
                           WHERE project_id = :pid AND created_at >= :start AND created_at <= :end 
                           AND log_content LIKE '%有效%'""",
                        {'pid': project_id, 'start': month_start, 'end': month_end}
                    )
                    valid_counts.insert(0, result.fetchone()[0] if result.fetchone() else 0)
                except:
                    valid_counts.insert(0, 0)
                
                try:
                    result = db_session.execute(
                        """SELECT COUNT(*) FROM payment_record 
                           WHERE project_id = :pid AND created_at >= :start AND created_at <= :end AND verify_status = 1""",
                        {'pid': project_id, 'start': month_start, 'end': month_end}
                    )
                    payment_counts.insert(0, result.fetchone()[0] if result.fetchone() else 0)
                except:
                    payment_counts.insert(0, 0)
                
                today = month_start - timedelta(days=1)
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'labels': labels,
                'followCounts': follow_counts,
                'validCounts': valid_counts,
                'paymentCounts': payment_counts
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/business/rank', methods=['GET'])
@token_required
def get_business_rank():
    """获取人员业绩排行"""
    try:
        project_id = request.args.get('projectId')
        rank_date = request.args.get('date', date.today().isoformat())
        
        rank_list = []
        
        try:
            result = db_session.execute(
                """SELECT u.id, u.real_name as user_name,
                          (SELECT COUNT(*) FROM case_log cf WHERE cf.user_id = u.id AND DATE(cf.created_at) = :rdate AND cf.log_type = 'follow') as follow_count,
                          (SELECT COUNT(*) FROM case_log cl WHERE cl.user_id = u.id AND DATE(cl.created_at) = :rdate) as record_count,
                          (SELECT COALESCE(SUM(pr.payment_amount), 0) FROM payment_record pr WHERE pr.collector_id = u.id AND DATE(pr.created_at) = :rdate) as payment_amount,
                          (SELECT COUNT(*) FROM attendance_record ar WHERE ar.user_id = u.id AND ar.project_id = :pid AND ar.attend_date = :rdate AND ar.check_in_time IS NOT NULL) as attended,
                          (SELECT COUNT(*) FROM attendance_record ar WHERE ar.user_id = u.id AND ar.project_id = :pid AND ar.attend_date = :rdate) as total_days
                   FROM sys_user u
                   WHERE u.id IN (SELECT user_id FROM project_member WHERE project_id = :pid)
                   ORDER BY payment_amount DESC""",
                {'pid': project_id, 'rdate': rank_date}
            )
            
            for row in result:
                attendance_rate = round(row.attended / row.total_days * 100, 1) if row.total_days > 0 else 0
                rank_list.append({
                    'userId': row.id,
                    'userName': row.user_name,
                    'followCount': row.follow_count,
                    'recordCount': row.record_count,
                    'paymentAmount': float(row.payment_amount) if row.payment_amount else 0,
                    'attendanceRate': attendance_rate
                })
        except Exception as e:
            pass
        
        return {'code': 0, 'message': 'success', 'data': rank_list}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/business/key-customers', methods=['GET'])
@token_required
def get_key_customers():
    """获取重点客户列表"""
    try:
        project_id = request.args.get('projectId')
        
        key_customers = []
        
        try:
            result = db_session.execute(
                """SELECT cp.id, cp.case_no, cp.debtor_name, cp.debt_amount, 
                          u.real_name as collector_name,
                          cp.last_follow_time
                   FROM case_pool cp
                   LEFT JOIN sys_user u ON cp.collector_id = u.id
                   WHERE cp.project_id = :pid AND cp.is_key_customer = 1
                   ORDER BY cp.debt_amount DESC
                   LIMIT 20""",
                {'pid': project_id}
            )
            
            for row in result:
                key_customers.append({
                    'caseId': row.id,
                    'caseNo': row.case_no,
                    'debtorName': row.debtor_name,
                    'debtAmount': float(row.debt_amount) if row.debt_amount else 0,
                    'collectorName': row.collector_name,
                    'lastFollowTime': row.last_follow_time.strftime('%Y-%m-%d %H:%M') if row.last_follow_time else None
                })
        except:
            pass
        
        return {'code': 0, 'message': 'success', 'data': key_customers}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/business/trend', methods=['GET'])
@token_required
def get_business_trend():
    """获取业务趋势数据"""
    try:
        project_id = request.args.get('projectId')
        
        today = date.today()
        dates = []
        follow_counts = []
        record_counts = []
        payment_counts = []
        
        for i in range(7):
            d = today - timedelta(days=6-i)
            dates.append(d.strftime('%m-%d'))
            
            try:
                result = db_session.execute(
                    "SELECT COUNT(*) FROM case_log WHERE project_id = :pid AND DATE(created_at) = :d AND log_type = 'follow'",
                    {'pid': project_id, 'd': d}
                )
                follow_counts.append(result.fetchone()[0] if result.fetchone() else 0)
            except:
                follow_counts.append(0)
            
            try:
                result = db_session.execute(
                    "SELECT COUNT(*) FROM case_log WHERE project_id = :pid AND DATE(created_at) = :d",
                    {'pid': project_id, 'd': d}
                )
                record_counts.append(result.fetchone()[0] if result.fetchone() else 0)
            except:
                record_counts.append(0)
            
            try:
                result = db_session.execute(
                    "SELECT COUNT(*) FROM payment_record WHERE project_id = :pid AND DATE(created_at) = :d",
                    {'pid': project_id, 'd': d}
                )
                payment_counts.append(result.fetchone()[0] if result.fetchone() else 0)
            except:
                payment_counts.append(0)
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'dates': dates,
                'followCounts': follow_counts,
                'recordCounts': record_counts,
                'paymentCounts': payment_counts
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/business/payment-stats', methods=['GET'])
@token_required
def get_payment_stats():
    """获取还款统计"""
    try:
        project_id = request.args.get('projectId')
        
        payment_list = []
        
        try:
            result = db_session.execute(
                """SELECT u.real_name as name, COALESCE(SUM(pr.payment_amount), 0) as value
                   FROM sys_user u
                   LEFT JOIN payment_record pr ON pr.collector_id = u.id AND pr.project_id = :pid AND pr.verify_status = 1
                   WHERE u.id IN (SELECT user_id FROM project_member WHERE project_id = :pid)
                   GROUP BY u.id, u.real_name
                   HAVING value > 0
                   ORDER BY value DESC""",
                {'pid': project_id}
            )
            
            for row in result:
                payment_list.append({
                    'name': row.name,
                    'value': float(row.value)
                })
        except:
            pass
        
        return {'code': 0, 'message': 'success', 'data': {'list': payment_list}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/business/expected-payments', methods=['GET'])
@token_required
def get_expected_payments():
    """获取预计还款列表"""
    try:
        project_id = request.args.get('projectId')
        
        expected_list = []
        
        try:
            result = db_session.execute(
                """SELECT ep.*, cp.case_no, cp.debtor_name, cp.debt_amount, u.real_name as collector_name
                   FROM expected_payment ep
                   LEFT JOIN case_pool cp ON ep.case_id = cp.id
                   LEFT JOIN sys_user u ON ep.user_id = u.id
                   WHERE ep.project_id = :pid AND ep.status = 0
                   ORDER BY ep.expected_date ASC""",
                {'pid': project_id}
            )
            
            for row in result:
                expected_list.append({
                    'id': row.id,
                    'caseNo': row.case_no,
                    'debtorName': row.debtor_name,
                    'debtAmount': float(row.debt_amount) if row.debt_amount else 0,
                    'expectedAmount': float(row.expected_amount) if row.expected_amount else 0,
                    'expectedDate': row.expected_date.strftime('%Y-%m-%d') if row.expected_date else None,
                    'collectorName': row.collector_name,
                    'remark': row.remark,
                    'createdAt': row.created_at.strftime('%Y-%m-%d %H:%M:%S') if row.created_at else None
                })
        except:
            pass
        
        return {'code': 0, 'message': 'success', 'data': expected_list}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/project/stats', methods=['GET'])
@token_required
def get_project_stats():
    """获取项目统计数据"""
    try:
        project_id = request.args.get('projectId')
        
        case_count = 0
        total_debt = 0
        paid_amount = 0
        member_count = 0
        
        try:
            result = db_session.execute(
                "SELECT COUNT(*), COALESCE(SUM(debt_amount), 0), COALESCE(SUM(paid_amount), 0) FROM case_pool WHERE project_id = :pid",
                {'pid': project_id}
            )
            row = result.fetchone()
            if row:
                case_count = row[0]
                total_debt = float(row[1])
                paid_amount = float(row[2])
        except:
            pass
        
        try:
            result = db_session.execute(
                "SELECT COUNT(*) FROM project_member WHERE project_id = :pid AND status = 1",
                {'pid': project_id}
            )
            row = result.fetchone()
            member_count = row[0] if row else 0
        except:
            pass
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'caseCount': case_count,
                'totalDebt': total_debt,
                'paidAmount': paid_amount,
                'memberCount': member_count
            }
        }
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/project/members', methods=['GET'])
@token_required
def get_project_members():
    """获取项目人员列表"""
    try:
        project_id = request.args.get('projectId')
        
        member_list = []
        
        try:
            result = db_session.execute(
                """SELECT pm.*, u.real_name as user_name, d.dept_name,
                          (SELECT COUNT(*) FROM case_pool cp WHERE cp.collector_id = pm.user_id AND cp.project_id = :pid) as case_count,
                          (SELECT COALESCE(SUM(payment_amount), 0) FROM payment_record pr WHERE pr.collector_id = pm.user_id AND pr.project_id = :pid AND pr.verify_status = 1) as payment_amount
                   FROM project_member pm
                   LEFT JOIN sys_user u ON pm.user_id = u.id
                   LEFT JOIN sys_dept d ON u.dept_id = d.id
                   WHERE pm.project_id = :pid
                   ORDER BY pm.created_at DESC""",
                {'pid': project_id}
            )
            
            for row in result:
                member_list.append({
                    'id': row.id,
                    'userId': row.user_id,
                    'userName': row.user_name,
                    'deptName': row.dept_name,
                    'role': row.role,
                    'roleName': {'collector': '催收员', 'leader': '组长', 'visitor': '外访员'}.get(row.role, row.role),
                    'caseCount': row.case_count,
                    'paymentAmount': float(row.payment_amount) if row.payment_amount else 0,
                    'attendanceRate': 85,
                    'joinTime': row.created_at.strftime('%Y-%m-%d') if row.created_at else None,
                    'status': row.status
                })
        except:
            pass
        
        return {'code': 0, 'message': 'success', 'data': member_list}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/project/cases', methods=['GET'])
@token_required
def get_project_cases():
    """获取项目案件列表"""
    try:
        project_id = request.args.get('projectId')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('pageSize', 20))
        keyword = request.args.get('keyword', '')
        status = request.args.get('status', '')
        
        offset = (page - 1) * page_size
        
        where_clause = "WHERE project_id = :pid"
        params = {'pid': project_id}
        
        if keyword:
            where_clause += " AND (case_no LIKE :kw OR debtor_name LIKE :kw)"
            params['kw'] = f'%{keyword}%'
        
        if status:
            where_clause += " AND status = :status"
            params['status'] = int(status)
        
        result = db_session.execute(
            f"""SELECT cp.*, u.real_name as collector_name
                FROM case_pool cp
                LEFT JOIN sys_user u ON cp.collector_id = u.id
                {where_clause}
                ORDER BY cp.created_at DESC
                LIMIT :limit OFFSET :offset""",
            {**params, 'limit': page_size, 'offset': offset}
        )
        
        case_list = []
        for row in result:
            case_list.append({
                'id': row.id,
                'caseNo': row.case_no,
                'debtorName': row.debtor_name,
                'debtAmount': float(row.debt_amount) if row.debt_amount else 0,
                'paidAmount': float(row.paid_amount) if row.paid_amount else 0,
                'collectorName': row.collector_name,
                'status': row.status,
                'lastFollowTime': row.last_follow_time.strftime('%Y-%m-%d %H:%M') if row.last_follow_time else None,
                'assignTime': row.assign_time.strftime('%Y-%m-%d %H:%M') if row.assign_time else None
            })
        
        count_result = db_session.execute(
            f"SELECT COUNT(*) FROM case_pool {where_clause}",
            params
        )
        total = count_result.fetchone()[0] if count_result.fetchone() else 0
        
        return {'code': 0, 'message': 'success', 'data': {'list': case_list, 'total': total}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/project/case-stats', methods=['GET'])
@token_required
def get_project_case_stats():
    """获取项目案件状态统计"""
    try:
        project_id = request.args.get('projectId')
        
        case_list = []
        
        try:
            result = db_session.execute(
                """SELECT 
                    CASE status
                        WHEN 0 THEN '待处理'
                        WHEN 1 THEN '跟进中'
                        WHEN 2 THEN '已还款'
                        WHEN 3 THEN '已结案'
                        ELSE '其他'
                    END as name,
                    COUNT(*) as value
                   FROM case_pool
                   WHERE project_id = :pid
                   GROUP BY status""",
                {'pid': project_id}
            )
            
            for row in result:
                case_list.append({
                    'name': row.name,
                    'value': row.value
                })
        except:
            pass
        
        return {'code': 0, 'message': 'success', 'data': {'list': case_list}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/project/member', methods=['POST'])
@token_required
def add_project_member():
    """添加项目人员"""
    try:
        data = request.get_json()
        
        db_session.execute(
            """INSERT INTO project_member (project_id, user_id, role, status, created_at)
               VALUES (:pid, :uid, :role, :status, :ctime)""",
            {
                'pid': data.get('projectId'),
                'uid': data.get('userId'),
                'role': data.get('role', 'collector'),
                'status': data.get('status', 1),
                'ctime': datetime.now()
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/project/member/<int:member_id>', methods=['PUT'])
@token_required
def update_project_member(member_id):
    """更新项目人员"""
    try:
        data = request.get_json()
        
        db_session.execute(
            """UPDATE project_member SET role = :role, status = :status, updated_at = :utime
               WHERE id = :id""",
            {
                'id': member_id,
                'role': data.get('role'),
                'status': data.get('status'),
                'utime': datetime.now()
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/project/member/<int:member_id>', methods=['DELETE'])
@token_required
def delete_project_member(member_id):
    """删除项目人员"""
    try:
        db_session.execute("DELETE FROM project_member WHERE id = :id", {'id': member_id})
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}


@bp.route('/project/recruit', methods=['POST'])
@token_required
def submit_recruit_request():
    """提交人员补充申请"""
    try:
        data = request.get_json()
        
        user = db_session.query(SysUser).get(g.current_user_id)
        
        db_session.execute(
            """INSERT INTO recruit_request (project_id, position, count, reason, requirement, applicant_id, applicant_name, status, created_at)
               VALUES (:pid, :pos, :cnt, :reason, :req, :aid, :aname, 0, :ctime)""",
            {
                'pid': data.get('projectId'),
                'pos': data.get('position'),
                'cnt': data.get('count', 1),
                'reason': data.get('reason'),
                'req': data.get('requirement'),
                'aid': g.current_user_id,
                'aname': user.real_name if user else '',
                'ctime': datetime.now()
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '申请已提交'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}
