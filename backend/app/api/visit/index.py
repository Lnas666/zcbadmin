from flask import Blueprint, request, jsonify
from app import db_session
from app.models.system import SysUser as User
from app.utils.auth import token_required, generate_token, verify_password, hash_password
from datetime import datetime, date, timedelta
from sqlalchemy import func, text, or_
import requests
import json
import random
import string

bp = Blueprint('visit_mobile', __name__, url_prefix='/visit')


@bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        remember_me = data.get('rememberMe', False)
        
        if not all([username, password]):
            return {'code': 400, 'message': '请输入用户名和密码'}
        
        user = db_session.query(User).filter(
            or_(User.userName == username, User.phone == username, User.empNo == username),
            User.status == 1
        ).first()
        
        if not user:
            return {'code': 400, 'message': '用户不存在'}
        
        if not verify_password(password, user.password):
            return {'code': 400, 'message': '密码错误'}
        
        if user.userType not in ['collector', 'visitor']:
            return {'code': 400, 'message': '无外访权限'}
        
        token = generate_token(user.id, remember_me)
        
        return {
            'code': 0,
            'message': '登录成功',
            'data': {
                'token': token,
                'userInfo': {
                    'id': user.id,
                    'userName': user.userName,
                    'nickName': user.nickName,
                    'avatar': user.avatar,
                    'phone': user.phone,
                    'deptName': user.deptName if hasattr(user, 'deptName') else '外访部',
                    'userType': user.userType
                }
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/send-sms', methods=['POST'])
def send_sms():
    try:
        data = request.get_json()
        phone = data.get('phone')
        sms_type = data.get('type', 'reset_password')
        
        if not phone or len(phone) != 11:
            return {'code': 400, 'message': '请输入正确的手机号'}
        
        code = ''.join(random.choices(string.digits, k=6))
        
        print(f"SMS to {phone}: code={code}, type={sms_type}")
        
        return {'code': 0, 'message': '验证码已发送'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/reset-password', methods=['POST'])
def reset_password():
    try:
        data = request.get_json()
        phone = data.get('phone')
        code = data.get('code')
        new_password = data.get('newPassword')
        
        if not all([phone, code, new_password]):
            return {'code': 400, 'message': '参数不完整'}
        
        user = db_session.query(User).filter(User.phone == phone).first()
        if not user:
            return {'code': 400, 'message': '用户不存在'}
        
        user.password = hash_password(new_password)
        db_session.commit()
        
        return {'code': 0, 'message': '密码重置成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/check-token', methods=['GET'])
@token_required
def check_token():
    return {'code': 0, 'message': 'Token有效'}


@bp.route('/clock-info', methods=['GET'])
@token_required
def get_clock_info():
    try:
        user_id = request.user_id
        today = date.today()
        
        result = db_session.execute(
            text("SELECT * FROM visit_clock WHERE handler_id = :user_id AND DATE(clock_in_time) = :today"),
            {'user_id': user_id, 'today': today}
        ).fetchone()
        
        if result:
            clock_in_time = result.clock_in_time
            clock_out_time = result.clock_out_time
            
            work_start = datetime.strptime('09:00', '%H:%M').time()
            work_end = datetime.strptime('18:00', '%H:%M').time()
            
            on_time = clock_in_time.time() <= work_start if clock_in_time else True
            early_leave = clock_out_time.time() < work_end if clock_out_time else False
            
            return {
                'code': 0,
                'data': {
                    'todayClocked': True,
                    'clockInTime': clock_in_time.strftime('%H:%M') if clock_in_time else '',
                    'clockOutTime': clock_out_time.strftime('%H:%M') if clock_out_time else '',
                    'onTime': on_time,
                    'earlyLeave': early_leave
                }
            }
        
        return {
            'code': 0,
            'data': {
                'todayClocked': False,
                'clockInTime': '',
                'clockOutTime': '',
                'onTime': True,
                'earlyLeave': False
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/clock', methods=['POST'])
@token_required
def clock():
    try:
        user_id = request.user_id
        data = request.get_json()
        
        clock_type = data.get('type')
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        address = data.get('address', '')
        
        today = date.today()
        
        existing = db_session.execute(
            text("SELECT * FROM visit_clock WHERE handler_id = :user_id AND DATE(clock_in_time) = :today"),
            {'user_id': user_id, 'today': today}
        ).fetchone()
        
        now = datetime.now()
        
        if clock_type == 'clock_in':
            if existing:
                return {'code': 400, 'message': '今日已上班打卡'}
            
            db_session.execute(
                text("""
                    INSERT INTO visit_clock (handler_id, clock_in_time, clock_in_lat, clock_in_lng, clock_in_address, created_at)
                    VALUES (:user_id, :now, :lat, :lng, :addr, :now)
                """),
                {'user_id': user_id, 'now': now, 'lat': latitude, 'lng': longitude, 'addr': address}
            )
        else:
            if not existing:
                return {'code': 400, 'message': '请先上班打卡'}
            
            if existing.clock_out_time:
                return {'code': 400, 'message': '今日已下班打卡'}
            
            db_session.execute(
                text("""
                    UPDATE visit_clock 
                    SET clock_out_time = :now, clock_out_lat = :lat, clock_out_lng = :lng, clock_out_address = :addr
                    WHERE handler_id = :user_id AND DATE(clock_in_time) = :today
                """),
                {'user_id': user_id, 'now': now, 'lat': latitude, 'lng': longitude, 'addr': address, 'today': today}
            )
        
        db_session.commit()
        
        return {'code': 0, 'message': '打卡成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/geocode', methods=['GET'])
def reverse_geocode():
    try:
        latitude = request.args.get('latitude')
        longitude = request.args.get('longitude')
        
        url = f"https://restapi.amap.com/v3/geocode/regeo?key=your_amap_key&location={longitude},{latitude}&extensions=base"
        response = requests.get(url)
        result = response.json()
        
        if result.get('status') == '1':
            address = result['regeocode']['formatted_address']
            return {'code': 0, 'data': {'address': address}}
        
        return {'code': 400, 'message': '获取地址失败'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/weather', methods=['GET'])
def get_weather():
    try:
        latitude = request.args.get('latitude')
        longitude = request.args.get('longitude')
        
        weather_data = {
            'temperature': random.randint(15, 30),
            'text': random.choice(['晴', '多云', '阴', '小雨']),
            'feelsLike': random.randint(14, 31),
            'humidity': random.randint(40, 80),
            'wind': random.choice(['微风', '东南风3级', '北风2级'])
        }
        
        return {'code': 0, 'data': weather_data}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/statistics', methods=['GET'])
@token_required
def get_statistics():
    try:
        user_id = request.user_id
        
        route_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_route WHERE handler_id = :user_id AND status = 0"),
            {'user_id': user_id}
        ).scalar() or 0
        
        customer_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_customer WHERE handler_id = :user_id AND status IN (0, 1)"),
            {'user_id': user_id}
        ).scalar() or 0
        
        delay_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_delay WHERE handler_id = :user_id AND status = 0"),
            {'user_id': user_id}
        ).scalar() or 0
        
        return_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_return WHERE handler_id = :user_id AND status = 0"),
            {'user_id': user_id}
        ).scalar() or 0
        
        return {
            'code': 0,
            'data': {
                'routeCount': route_count,
                'customerCount': customer_count,
                'delayCount': delay_count,
                'returnCount': return_count
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/today-tasks', methods=['GET'])
@token_required
def get_today_tasks():
    try:
        user_id = request.user_id
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('pageSize', 10))
        
        tasks = db_session.execute(
            text("""
                SELECT id, customer_name, address, status, priority
                FROM visit_customer 
                WHERE handler_id = :user_id AND visit_date = :today
                ORDER BY priority ASC, created_at ASC
                LIMIT :limit OFFSET :offset
            """),
            {'user_id': user_id, 'today': date.today(), 'limit': page_size, 'offset': (page - 1) * page_size}
        ).fetchall()
        
        task_list = [{
            'id': t.id,
            'customerName': t.customer_name,
            'address': t.address,
            'status': t.status,
            'priority': t.priority
        } for t in tasks]
        
        return {'code': 0, 'data': {'list': task_list}}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/routes', methods=['GET'])
@token_required
def get_routes():
    try:
        user_id = request.user_id
        
        routes = db_session.execute(
            text("""
                SELECT r.*, COUNT(c.id) as customer_count
                FROM visit_route r
                LEFT JOIN visit_customer c ON r.id = c.route_id
                WHERE r.handler_id = :user_id
                GROUP BY r.id
                ORDER BY r.created_at DESC
            """),
            {'user_id': user_id}
        ).fetchall()
        
        route_list = [{
            'id': r.id,
            'routeName': r.route_name,
            'area': r.area,
            'estimatedTime': r.estimated_time or 4,
            'distance': r.distance or 20,
            'customerCount': r.customer_count,
            'status': r.status,
            'tags': json.loads(r.tags) if r.tags else []
        } for r in routes]
        
        return {'code': 0, 'data': route_list}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/select-route', methods=['POST'])
@token_required
def select_route():
    try:
        user_id = request.user_id
        data = request.get_json()
        route_id = data.get('routeId')
        
        customers = db_session.execute(
            text("""
                SELECT * FROM visit_customer 
                WHERE route_id = :route_id AND handler_id = :user_id
                ORDER BY priority ASC, sort_order ASC
            """),
            {'route_id': route_id, 'user_id': user_id}
        ).fetchall()
        
        customer_list = [{
            'id': c.id,
            'customerName': c.customer_name,
            'phone': c.phone,
            'address': c.address,
            'amount': float(c.amount) if c.amount else 0,
            'priority': c.priority,
            'latitude': c.latitude,
            'longitude': c.longitude
        } for c in customers]
        
        db_session.execute(
            text("UPDATE visit_route SET status = 1 WHERE id = :route_id"),
            {'route_id': route_id}
        )
        db_session.commit()
        
        return {'code': 0, 'data': {'customers': customer_list}}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/customer-counts', methods=['GET'])
@token_required
def get_customer_counts():
    try:
        user_id = request.user_id
        
        all_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_customer WHERE handler_id = :user_id"),
            {'user_id': user_id}
        ).scalar() or 0
        
        pending_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_customer WHERE handler_id = :user_id AND status = 0"),
            {'user_id': user_id}
        ).scalar() or 0
        
        processing_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_customer WHERE handler_id = :user_id AND status = 1"),
            {'user_id': user_id}
        ).scalar() or 0
        
        completed_count = db_session.execute(
            text("SELECT COUNT(*) FROM visit_customer WHERE handler_id = :user_id AND status = 2"),
            {'user_id': user_id}
        ).scalar() or 0
        
        return {
            'code': 0,
            'data': {
                'all': all_count,
                'pending': pending_count,
                'processing': processing_count,
                'completed': completed_count
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/customers', methods=['GET'])
@token_required
def get_customers():
    try:
        user_id = request.user_id
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('pageSize', 10))
        keyword = request.args.get('keyword', '')
        status = request.args.get('status', '')
        priority = request.args.get('priority', '')
        
        sql = "SELECT * FROM visit_customer WHERE handler_id = :user_id"
        params = {'user_id': user_id}
        
        if keyword:
            sql += " AND (customer_name LIKE :keyword OR phone LIKE :keyword)"
            params['keyword'] = f'%{keyword}%'
        
        if status:
            sql += " AND status = :status"
            params['status'] = int(status)
        
        if priority:
            sql += " AND priority = :priority"
            params['priority'] = int(priority)
        
        sql += " ORDER BY priority ASC, created_at DESC"
        sql += f" LIMIT {page_size} OFFSET {(page - 1) * page_size}"
        
        customers = db_session.execute(text(sql), params).fetchall()
        
        customer_list = [{
            'id': c.id,
            'customerName': c.customer_name,
            'phone': c.phone,
            'address': c.address,
            'amount': float(c.amount) if c.amount else 0,
            'priority': c.priority,
            'status': c.status,
            'delayDays': c.delay_days or 0,
            'latitude': c.latitude,
            'longitude': c.longitude
        } for c in customers]
        
        return {'code': 0, 'data': {'list': customer_list}}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/delay', methods=['POST'])
@token_required
def create_delay():
    try:
        user_id = request.user_id
        data = request.get_json()
        
        customer_id = data.get('customerId')
        delay_days = data.get('delayDays')
        reason = data.get('reason')
        
        if not all([customer_id, delay_days, reason]):
            return {'code': 400, 'message': '参数不完整'}
        
        db_session.execute(
            text("""
                INSERT INTO visit_delay (customer_id, handler_id, delay_days, reason, status, created_at)
                VALUES (:customer_id, :user_id, :delay_days, :reason, 0, :now)
            """),
            {'customer_id': customer_id, 'user_id': user_id, 'delay_days': delay_days, 'reason': reason, 'now': datetime.now()}
        )
        
        db_session.execute(
            text("UPDATE visit_customer SET delay_days = delay_days + :days WHERE id = :id"),
            {'days': int(delay_days.replace('天', '')) if '天' in delay_days else 1, 'id': customer_id}
        )
        
        db_session.commit()
        
        return {'code': 0, 'message': '延迟提交成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/return', methods=['POST'])
@token_required
def create_return():
    try:
        user_id = request.user_id
        data = request.get_json()
        
        customer_id = data.get('customerId')
        reason = data.get('reason')
        detail = data.get('detail', '')
        
        if not all([customer_id, reason]):
            return {'code': 400, 'message': '参数不完整'}
        
        db_session.execute(
            text("""
                INSERT INTO visit_return (customer_id, handler_id, reason, detail, status, created_at)
                VALUES (:customer_id, :user_id, :reason, :detail, 0, :now)
            """),
            {'customer_id': customer_id, 'user_id': user_id, 'reason': reason, 'detail': detail, 'now': datetime.now()}
        )
        
        db_session.execute(
            text("UPDATE visit_customer SET status = 3 WHERE id = :id"),
            {'id': customer_id}
        )
        
        db_session.commit()
        
        return {'code': 0, 'message': '退单提交成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}
