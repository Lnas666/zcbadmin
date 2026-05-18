from flask import Blueprint, request, g
from app import db_session
from app.services.auth_service import AuthService
from app.utils.auth import token_required, generate_token, decode_token

bp = Blueprint('auth', __name__)


@bp.route('/login', methods=['POST'])
def login():
    """登录"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return {'code': 400, 'message': '用户名和密码不能为空'}
        
        login_info = {
            'ip': request.remote_addr,
            'user_agent': request.headers.get('User-Agent', ''),
            'device': '',
            'browser': '',
            'os': ''
        }
        
        result = AuthService.login(username, password, login_info)
        
        return {'code': 0, 'data': result, 'message': '登录成功'}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/logout', methods=['POST'])
@token_required
def logout():
    """退出登录"""
    try:
        token = g.token
        AuthService.logout(token)
        return {'code': 0, 'message': '退出成功'}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/info', methods=['GET'])
@token_required
def get_info():
    """获取当前用户信息"""
    try:
        user_id = g.current_user_id
        result = AuthService.get_user_info(user_id)
        
        if not result:
            return {'code': 404, 'message': '用户不存在'}
        
        return {'code': 0, 'data': result}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/menus', methods=['GET'])
@token_required
def get_menus():
    """获取当前用户菜单"""
    try:
        user_id = g.current_user_id
        menus = AuthService.get_user_menus(user_id)
        return {'code': 0, 'data': menus}
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    """修改密码"""
    try:
        user_id = g.current_user_id
        data = request.get_json()
        
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')
        
        if not old_password or not new_password or not confirm_password:
            return {'code': 400, 'message': '参数不完整'}
        
        if new_password != confirm_password:
            return {'code': 400, 'message': '两次输入的密码不一致'}
        
        if len(new_password) < 8:
            return {'code': 400, 'message': '密码长度不能少于8位'}
        
        AuthService.change_password(user_id, old_password, new_password)
        
        return {'code': 0, 'message': '密码修改成功'}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/force-change-password', methods=['POST'])
def force_change_password():
    """强制修改密码"""
    try:
        data = request.get_json()
        temp_token = data.get('temp_token')
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')
        
        if not temp_token or not new_password or not confirm_password:
            return {'code': 400, 'message': '参数不完整'}
        
        if new_password != confirm_password:
            return {'code': 400, 'message': '两次输入的密码不一致'}
        
        if len(new_password) < 8:
            return {'code': 400, 'message': '密码长度不能少于8位'}
        
        payload = decode_token(temp_token)
        if not payload or payload.get('type') != 'temp':
            return {'code': 400, 'message': 'Token无效或已过期'}
        
        user_id = payload.get('user_id')
        
        from app.models.system import SysUser
        from app import db_session
        from app.utils.auth import hash_password
        from datetime import datetime, timedelta
        
        user = db_session.query(SysUser).get(user_id)
        if not user:
            return {'code': 404, 'message': '用户不存在'}
        
        user.password = hash_password(new_password)
        user.need_change_pwd = 0
        user.pwd_expire_time = datetime.now() + timedelta(days=90)
        db_session.commit()
        
        return {'code': 0, 'message': '密码修改成功，请重新登录'}
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/refresh', methods=['POST'])
def refresh_token():
    """刷新Token"""
    try:
        data = request.get_json()
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return {'code': 400, 'message': 'refresh_token不能为空'}
        
        payload = decode_token(refresh_token)
        if not payload or payload.get('type') != 'refresh':
            return {'code': 400, 'message': 'refresh_token无效或已过期'}
        
        user_id = payload.get('user_id')
        
        from app.models.system import SysUser
        from app import db_session
        
        user = db_session.query(SysUser).get(user_id)
        if not user or user.status != 1:
            return {'code': 400, 'message': '用户状态异常'}
        
        new_token = generate_token(user_id, 'access')
        new_refresh_token = generate_token(user_id, 'refresh')
        
        return {
            'code': 0,
            'data': {
                'token': new_token,
                'refresh_token': new_refresh_token,
                'expire_time': (datetime.now() + timedelta(hours=24)).isoformat()
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/stats', methods=['GET'])
@token_required
def get_stats():
    """获取统计数据：在线人数和碰案个数"""
    try:
        from app.models.system import SysUserOnline
        from app.models.case import CollectionRecord
        from app import db_session
        from datetime import datetime, date
        
        # 获取在线人数
        online_count = db_session.query(SysUserOnline).filter(
            SysUserOnline.status == 1,
            SysUserOnline.expire_time > datetime.now()
        ).count()
        
        # 获取当天的碰案个数（当天有跟进记录的不同案件数）
        today = date.today()
        touch_case_count = db_session.query(CollectionRecord.case_id).filter(
            CollectionRecord.created_at >= datetime.combine(today, datetime.min.time()),
            CollectionRecord.created_at <= datetime.combine(today, datetime.max.time())
        ).distinct().count()
        
        return {
            'code': 0,
            'data': {
                'onlineCount': online_count,
                'touchCaseCount': touch_case_count
            }
        }
    
    except Exception as e:
        return {'code': 400, 'message': str(e)}


@bp.route('/dashboard', methods=['GET'])
@token_required
def get_dashboard():
    """获取工作台首页数据"""
    try:
        from app.models.system import SysUser, SysUserRole, SysRole, SysUserOnline
        from app.models.case import CasePool, CollectionRecord, PaymentRecord
        from app.models.workflow import TodoItem, WorkOrder, Notification
        from sqlalchemy import func, or_
        from datetime import datetime, date, timedelta
        
        user_id = g.current_user_id
        today = date.today()
        today_start = datetime.combine(today, datetime.min.time())
        today_end = datetime.combine(today, datetime.max.time())
        
        # 获取用户角色
        user_roles = db_session.query(SysRole).join(
            SysUserRole, SysUserRole.role_id == SysRole.id
        ).filter(SysUserRole.user_id == user_id).all()
        role_codes = [r.role_code for r in user_roles]
        
        # 案件统计
        total_cases = db_session.query(CasePool).filter(CasePool.del_flag == 0).count()
        my_cases = 0
        if 'phone_collector' in role_codes or 'visit_collector' in role_codes:
            my_query = db_session.query(CasePool).filter(CasePool.del_flag == 0)
            if 'phone_collector' in role_codes and 'visit_collector' not in role_codes:
                my_query = my_query.filter(CasePool.current_handler_id == user_id)
            elif 'visit_collector' in role_codes and 'phone_collector' not in role_codes:
                my_query = my_query.filter(CasePool.visit_handler_id == user_id)
            else:
                my_query = my_query.filter(
                    or_(
                        CasePool.current_handler_id == user_id,
                        CasePool.visit_handler_id == user_id
                    )
                )
            my_cases = my_query.count()
        
        # 欠款总额和已回款
        total_amount = db_session.query(func.sum(CasePool.debt_amount)).filter(
            CasePool.del_flag == 0
        ).scalar() or 0
        collected_amount = db_session.query(func.sum(PaymentRecord.payment_amount)).filter(
            PaymentRecord.verify_status == 1
        ).scalar() or 0
        
        collection_rate = 0
        if total_amount and total_amount > 0:
            collection_rate = round((collected_amount / total_amount) * 100, 2)
        
        # 今日跟进数
        today_follow = db_session.query(CollectionRecord).filter(
            CollectionRecord.created_at >= today_start,
            CollectionRecord.created_at <= today_end
        ).count()
        
        # 今日回款
        today_payment = db_session.query(func.sum(PaymentRecord.payment_amount)).filter(
            PaymentRecord.verify_status == 1,
            PaymentRecord.payment_date >= today_start,
            PaymentRecord.payment_date <= today_end
        ).scalar() or 0
        
        # 待办统计
        todo_count = db_session.query(TodoItem).filter(
            TodoItem.user_id == user_id,
            TodoItem.status == 0
        ).count()
        
        work_order_count = db_session.query(WorkOrder).filter(
            WorkOrder.handler_id == user_id,
            WorkOrder.status == 0
        ).count()
        
        notify_count = db_session.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == 0
        ).count()
        
        # 在线人数
        online_count = db_session.query(SysUserOnline).filter(
            SysUserOnline.status == 1,
            SysUserOnline.expire_time > datetime.now()
        ).count()
        
        # 最近待办（前5条）
        recent_todos = db_session.query(TodoItem).filter(
            TodoItem.user_id == user_id,
            TodoItem.status == 0
        ).order_by(TodoItem.priority.desc(), TodoItem.plan_time.asc()).limit(5).all()
        
        todo_list = []
        for t in recent_todos:
            todo_list.append({
                'id': t.id,
                'title': t.todo_title,
                'priority': t.priority,
                'planTime': t.plan_time.isoformat() if t.plan_time else None,
                'type': t.todo_type
            })
        
        # 最近工单（前5条）
        recent_orders = db_session.query(WorkOrder).filter(
            WorkOrder.handler_id == user_id,
            WorkOrder.status == 0
        ).order_by(WorkOrder.created_at.desc()).limit(5).all()
        
        order_list = []
        for o in recent_orders:
            order_list.append({
                'id': o.id,
                'orderNo': o.order_no,
                'title': o.order_title,
                'type': o.order_type,
                'applyTime': o.created_at.isoformat() if o.created_at else None
            })
        
        # 最近通知（前5条）
        recent_notify = db_session.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == 0
        ).order_by(Notification.created_at.desc()).limit(5).all()
        
        notify_list = []
        for n in recent_notify:
            notify_list.append({
                'id': n.id,
                'title': n.notify_title,
                'content': n.notify_content[:50] + '...' if len(n.notify_content or '') > 50 else n.notify_content,
                'time': n.created_at.isoformat() if n.created_at else None
            })
        
        # 最近案件（前5条）
        recent_cases = db_session.query(CasePool).filter(
            CasePool.del_flag == 0
        ).order_by(CasePool.updated_at.desc()).limit(5).all()
        
        case_list = []
        for c in recent_cases:
            case_list.append({
                'id': c.id,
                'caseNo': c.case_no,
                'debtorName': c.debtor_name,
                'oweAmount': float(c.debt_amount or 0),
                'status': c.case_status,
                'handlerName': c.current_handler_name
            })
        
        # 最近催记（前5条）
        recent_records = db_session.query(CollectionRecord).order_by(
            CollectionRecord.created_at.desc()
        ).limit(5).all()
        
        record_list = []
        for r in recent_records:
            case = db_session.query(CasePool).get(r.case_id)
            record_list.append({
                'id': r.id,
                'caseNo': r.case_no,
                'debtorName': case.debtor_name if case else '',
                'content': r.follow_content[:30] + '...' if len(r.follow_content or '') > 30 else r.follow_content,
                'type': r.follow_type,
                'time': r.created_at.isoformat() if r.created_at else None,
                'creator': r.handler_name
            })
        
        payment_trend = []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            d_start = datetime.combine(d, datetime.min.time())
            d_end = datetime.combine(d, datetime.max.time())
            amount = db_session.query(func.sum(PaymentRecord.payment_amount)).filter(
                PaymentRecord.verify_status == 1,
                PaymentRecord.payment_date >= d_start,
                PaymentRecord.payment_date <= d_end
            ).scalar() or 0
            payment_trend.append({
                'date': d.strftime('%m/%d'),
                'amount': float(amount or 0)
            })
        
        case_status_data = db_session.query(
            CasePool.case_status,
            func.count(CasePool.id)
        ).filter(CasePool.del_flag == 0).group_by(CasePool.case_status).all()
        
        status_labels = {0: '待分配', 1: '催收中', 2: '已结清', 3: '已关闭'}
        status_colors = {0: '#909399', 1: '#E6A23C', 2: '#67C23A', 3: '#F56C6C'}
        case_status_list = []
        for status, count in case_status_data:
            case_status_list.append({
                'name': status_labels.get(status, '未知'),
                'value': count,
                'itemStyle': {'color': status_colors.get(status, '#909399')}
            })
        
        collector_rank = db_session.query(
            SysUser.real_name,
            func.sum(PaymentRecord.payment_amount).label('total_amount')
        ).join(
            PaymentRecord, PaymentRecord.collector_id == SysUser.id
        ).filter(
            PaymentRecord.verify_status == 1,
            PaymentRecord.payment_date >= today - timedelta(days=30)
        ).group_by(SysUser.id).order_by(
            func.sum(PaymentRecord.payment_amount).desc()
        ).limit(5).all()
        
        collector_rank_list = []
        for name, amount in collector_rank:
            collector_rank_list.append({
                'name': name or '未知',
                'amount': float(amount or 0)
            })
        
        return {
            'code': 0,
            'data': {
                'stats': {
                    'totalCases': total_cases,
                    'myCases': my_cases,
                    'totalAmount': float(total_amount or 0),
                    'collectedAmount': float(collected_amount or 0),
                    'collectionRate': collection_rate,
                    'todayFollow': today_follow,
                    'todayPayment': float(today_payment or 0),
                    'onlineCount': online_count
                },
                'pending': {
                    'todo': todo_count,
                    'workOrder': work_order_count,
                    'notification': notify_count,
                    'total': todo_count + work_order_count + notify_count
                },
                'recentTodos': todo_list,
                'recentOrders': order_list,
                'recentNotify': notify_list,
                'recentCases': case_list,
                'recentRecords': record_list,
                'chartData': {
                    'paymentTrend': payment_trend,
                    'caseStatus': case_status_list,
                    'collectorRank': collector_rank_list
                }
            }
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'code': 400, 'message': str(e)}
