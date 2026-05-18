from flask import Blueprint, request, jsonify
from app import db_session
from app.models.case import CasePool, CollectionRecord, RepaymentRecord, VisitOrder, Project
from app.models.system import SysUser as User
from app.utils.auth import token_required, generate_token, verify_password
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date
from sqlalchemy import func, text
import requests
import json

bp = Blueprint('mini', __name__, url_prefix='/mini')


@bp.route('/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return {'code': 400, 'message': '用户名和密码不能为空'}
        
        user = db_session.query(User).filter(
            (User.user_name == username) | (User.phone == username)
        ).first()
        
        if not user:
            return {'code': 400, 'message': '用户不存在'}
        
        if user.status != 1:
            return {'code': 400, 'message': '账号已被禁用'}
        
        if not verify_password(password, user.password):
            return {'code': 400, 'message': '密码错误'}
        
        token = generate_token(user.id)
        
        return {
            'code': 0,
            'message': '登录成功',
            'data': {
                'token': token,
                'userInfo': {
                    'id': user.id,
                    'userName': user.user_name,
                    'nickName': user.real_name or user.user_name,
                    'avatar': user.avatar,
                    'userType': 'collector' if user.user_type == 1 else ('admin' if user.user_type == 2 else 'collector'),
                    'phone': user.phone
                }
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/approval/list', methods=['GET'])
@token_required
def get_approval_list():
    try:
        status = request.args.get('status', '0')
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 10))
        
        query = db_session.query(VisitOrder).filter(
            VisitOrder.status == int(status)
        )
        
        total = query.count()
        list_data = query.order_by(VisitOrder.created_at.desc()).offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'list': [item.to_dict() for item in list_data]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/approval/<int:id>/approve', methods=['POST'])
@token_required
def approve_visit(id):
    try:
        data = request.get_json()
        status = data.get('status', 1)
        
        visit = db_session.query(VisitOrder).filter(VisitOrder.id == id).first()
        if not visit:
            return {'code': 404, 'message': '记录不存在'}
        
        visit.status = status
        visit.approve_time = datetime.now()
        db_session.commit()
        
        return {'code': 0, 'message': '操作成功'}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/staff/list', methods=['GET'])
@token_required
def get_staff_list():
    try:
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 10))
        keyword = request.args.get('keyword', '')
        
        query = db_session.query(User).filter(User.status == 1)
        
        if keyword:
            query = query.filter(
                (User.user_name.like(f'%{keyword}%')) |
                (User.real_name.like(f'%{keyword}%')) |
                (User.phone.like(f'%{keyword}%'))
            )
        
        total = query.count()
        list_data = query.offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'list': [{
                    'id': u.id,
                    'userName': u.user_name,
                    'realName': u.real_name,
                    'phone': u.phone,
                    'deptName': u.dept_name
                } for u in list_data]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/debtor/info', methods=['GET'])
@token_required
def get_debtor_info():
    try:
        user_id = request.user_id
        
        user = db_session.query(User).filter(User.id == user_id).first()
        if not user:
            return {'code': 404, 'message': '用户不存在'}
        
        cases = db_session.query(CasePool).filter(
            CasePool.debtor_phone == user.phone
        ).all() if user.phone else []
        
        total_debt = sum(float(c.debt_amount or 0) for c in cases)
        
        return {
            'code': 0,
            'data': {
                'name': user.real_name or user.user_name,
                'phone': user.phone,
                'totalDebt': total_debt,
                'caseCount': len(cases)
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/debtor/debts', methods=['GET'])
@token_required
def get_debtor_debts():
    try:
        user_id = request.user_id
        
        user = db_session.query(User).filter(User.id == user_id).first()
        if not user or not user.phone:
            return {'code': 0, 'data': []}
        
        cases = db_session.query(CasePool).filter(
            CasePool.debtor_phone == user.phone
        ).all()
        
        return {
            'code': 0,
            'data': [c.to_dict() for c in cases]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/debtor/repayments', methods=['GET'])
@token_required
def get_debtor_repayments():
    try:
        user_id = request.user_id
        
        user = db_session.query(User).filter(User.id == user_id).first()
        if not user or not user.phone:
            return {'code': 0, 'data': []}
        
        cases = db_session.query(CasePool.id).filter(
            CasePool.debtor_phone == user.phone
        ).all()
        
        case_ids = [c.id for c in cases]
        
        repayments = db_session.query(RepaymentRecord).filter(
            RepaymentRecord.case_id.in_(case_ids)
        ).order_by(RepaymentRecord.created_at.desc()).all()
        
        return {
            'code': 0,
            'data': [r.to_dict() for r in repayments]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/follow', methods=['GET'])
@token_required
def get_follow_list():
    try:
        user_id = request.user_id
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 10))
        
        query = db_session.query(CollectionRecord).filter(
            CollectionRecord.handler_id == user_id
        )
        
        total = query.count()
        list_data = query.order_by(CollectionRecord.created_at.desc()).offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'list': [item.to_dict() for item in list_data]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/repayment', methods=['GET'])
@token_required
def get_repayment_list():
    try:
        user_id = request.user_id
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 10))
        
        query = db_session.query(RepaymentRecord).filter(
            RepaymentRecord.operator_id == user_id
        )
        
        total = query.count()
        list_data = query.order_by(RepaymentRecord.created_at.desc()).offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'list': [item.to_dict() for item in list_data]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/auth/wechat-login', methods=['POST'])
def wechat_login():
    try:
        data = request.get_json()
        code = data.get('code')
        
        if not code:
            return {'code': 400, 'message': '缺少code参数'}
        
        appid = 'your_wechat_appid'
        secret = 'your_wechat_secret'
        
        url = f'https://api.weixin.qq.com/sns/jscode2session?appid={appid}&secret={secret}&js_code={code}&grant_type=authorization_code'
        response = requests.get(url)
        result = response.json()
        
        if 'errcode' in result and result['errcode'] != 0:
            return {'code': 400, 'message': result.get('errmsg', '微信登录失败')}
        
        openid = result.get('openid')
        session_key = result.get('session_key')
        
        user = db_session.query(User).filter(User.openid == openid).first()
        
        if not user:
            user = User(
                userName=f'wx_{openid[-8:]}',
                nickName='微信用户',
                openid=openid,
                userType='collector',
                status=1,
                created_at=datetime.now()
            )
            db_session.add(user)
            db_session.commit()
        
        from app.utils.auth import generate_token
        token = generate_token(user.id)
        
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
                    'userType': user.userType
                }
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/statistics/overview', methods=['GET'])
@token_required
def get_overview():
    try:
        user_id = request.user_id
        today = date.today()
        
        my_cases = db_session.query(func.count(CasePool.id)).filter(
            CasePool.current_handler_id == user_id,
            CasePool.case_status.in_([0, 1])
        ).scalar() or 0
        
        today_follow = db_session.query(func.count(CollectionRecord.id)).filter(
            CollectionRecord.handler_id == user_id,
            func.date(CollectionRecord.created_at) == today
        ).scalar() or 0
        
        today_repayment = db_session.query(func.count(RepaymentRecord.id)).filter(
            RepaymentRecord.handler_id == user_id,
            func.date(RepaymentRecord.created_at) == today
        ).scalar() or 0
        
        today_visit = db_session.query(func.count(VisitOrder.id)).filter(
            VisitOrder.handler_id == user_id,
            func.date(VisitOrder.created_at) == today
        ).scalar() or 0
        
        today_amount = db_session.query(func.sum(RepaymentRecord.amount)).filter(
            RepaymentRecord.handler_id == user_id,
            func.date(RepaymentRecord.created_at) == today
        ).scalar() or 0
        
        return {
            'code': 0,
            'data': {
                'myCases': my_cases,
                'todayFollow': today_follow,
                'todayRepayment': today_repayment,
                'todayVisit': today_visit,
                'todayAmount': float(today_amount) if today_amount else '0.00'
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/case/my-cases', methods=['GET'])
@token_required
def get_my_cases():
    try:
        user_id = request.user_id
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 10))
        keyword = request.args.get('keyword', '')
        status = request.args.get('status', '')
        projectId = request.args.get('projectId', '')
        
        query = db_session.query(CasePool).filter(
            CasePool.current_handler_id == user_id
        )
        
        if keyword:
            query = query.filter(
                (CasePool.debtor_name.like(f'%{keyword}%')) |
                (CasePool.debtor_phone.like(f'%{keyword}%')) |
                (CasePool.case_no.like(f'%{keyword}%'))
            )
        
        if status:
            query = query.filter(CasePool.case_status == int(status))
        
        if projectId:
            query = query.filter(CasePool.project_id == int(projectId))
        
        total = query.count()
        list_data = query.order_by(CasePool.created_at.desc()).offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'list': [item.to_dict() for item in list_data]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/case/<int:case_id>', methods=['GET'])
@token_required
def get_case_detail(case_id):
    try:
        case = db_session.query(CasePool).filter(CasePool.id == case_id).first()
        
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        follows = db_session.query(CollectionRecord).filter(
            CollectionRecord.case_id == case_id
        ).order_by(CollectionRecord.created_at.desc()).limit(10).all()
        
        repayments = db_session.query(RepaymentRecord).filter(
            RepaymentRecord.case_id == case_id
        ).order_by(RepaymentRecord.created_at.desc()).limit(10).all()
        
        visits = db_session.query(VisitOrder).filter(
            VisitOrder.case_id == case_id
        ).order_by(VisitOrder.created_at.desc()).limit(10).all()
        
        return {
            'code': 0,
            'data': {
                'case': case.to_dict(),
                'follows': [f.to_dict() for f in follows],
                'repayments': [r.to_dict() for r in repayments],
                'visits': [v.to_dict() for v in visits]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/follow/create', methods=['POST'])
@token_required
def create_follow():
    try:
        user_id = request.user_id
        data = request.get_json()
        
        case_id = data.get('caseId')
        follow_type = data.get('followType')
        follow_content = data.get('followContent')
        
        if not all([case_id, follow_type, follow_content]):
            return {'code': 400, 'message': '参数不完整'}
        
        case = db_session.query(CasePool).filter(CasePool.id == case_id).first()
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        user = db_session.query(User).filter(User.id == user_id).first()
        
        follow = CollectionRecord(
            id=generate_distributed_id(),
            case_id=case_id,
            case_no=case.case_no,
            handler_id=user_id,
            handler_name=user.nickName or user.userName if user else '',
            follow_type=follow_type,
            follow_content=follow_content,
            created_at=datetime.now()
        )
        
        db_session.add(follow)
        db_session.commit()
        
        return {'code': 0, 'message': '添加成功', 'data': follow.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/repayment/create', methods=['POST'])
@token_required
def create_repayment():
    try:
        user_id = request.user_id
        data = request.get_json()
        
        case_id = data.get('caseId')
        amount = data.get('amount')
        repayment_type = data.get('repaymentType', 'bank')
        remark = data.get('remark', '')
        
        if not all([case_id, amount]):
            return {'code': 400, 'message': '参数不完整'}
        
        case = db_session.query(CasePool).filter(CasePool.id == case_id).first()
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        user = db_session.query(User).filter(User.id == user_id).first()
        
        repayment = RepaymentRecord(
            case_id=case_id,
            project_id=case.project_id,
            repayment_no=f'R{datetime.now().strftime("%Y%m%d%H%M%S")}{case_id}',
            amount=amount,
            repayment_date=date.today(),
            repayment_type=repayment_type,
            remark=remark,
            operator_id=user_id,
            operator_name=user.nickName or user.userName if user else '',
            status=0,
            created_at=datetime.now()
        )
        
        db_session.add(repayment)
        db_session.commit()
        
        return {'code': 0, 'message': '上报成功', 'data': repayment.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/visit/clock-in', methods=['POST'])
@token_required
def visit_clock_in():
    try:
        user_id = request.user_id
        data = request.get_json()
        
        case_id = data.get('caseId')
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        address = data.get('address', '')
        
        if not all([case_id, latitude, longitude]):
            return {'code': 400, 'message': '参数不完整'}
        
        case = db_session.query(CasePool).filter(CasePool.id == case_id).first()
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        user = db_session.query(User).filter(User.id == user_id).first()
        
        visit = VisitOrder(
            visit_no=f'V{datetime.now().strftime("%Y%m%d%H%M%S")}{case_id}',
            case_id=case_id,
            handler_id=user_id,
            handler_name=user.nickName or user.userName if user else '',
            applicant_id=user_id,
            applicant_name=user.nickName or user.userName if user else '',
            full_address=address,
            visit_time=datetime.now(),
            status=0,
            created_at=datetime.now()
        )
        
        db_session.add(visit)
        db_session.commit()
        
        return {'code': 0, 'message': '打卡成功', 'data': visit.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/statistics/my-performance', methods=['GET'])
@token_required
def get_my_performance():
    try:
        user_id = request.user_id
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        
        query = db_session.query(
            func.date(RepaymentRecord.created_at).label('date'),
            func.sum(RepaymentRecord.amount).label('amount'),
            func.count(RepaymentRecord.id).label('count')
        ).filter(
            RepaymentRecord.handler_id == user_id,
            RepaymentRecord.status == 1
        )
        
        if start_date:
            query = query.filter(func.date(RepaymentRecord.created_at) >= start_date)
        if end_date:
            query = query.filter(func.date(RepaymentRecord.created_at) <= end_date)
        
        result = query.group_by(func.date(RepaymentRecord.created_at)).all()
        
        return {
            'code': 0,
            'data': [{
                'date': str(r.date),
                'amount': float(r.amount) if r.amount else 0,
                'count': r.count
            } for r in result]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/statistics/ranking', methods=['GET'])
@token_required
def get_ranking():
    try:
        ranking_type = request.args.get('type', 'amount')
        start_date = request.args.get('startDate')
        end_date = request.args.get('endDate')
        
        if ranking_type == 'amount':
            query = db_session.query(
                User.id,
                User.nickName,
                User.userName,
                func.sum(RepaymentRecord.amount).label('value')
            ).join(
                RepaymentRecord, User.id == RepaymentRecord.handler_id
            ).filter(
                RepaymentRecord.status == 1
            )
            
            if start_date:
                query = query.filter(func.date(RepaymentRecord.created_at) >= start_date)
            if end_date:
                query = query.filter(func.date(RepaymentRecord.created_at) <= end_date)
            
            result = query.group_by(User.id).order_by(text('value DESC')).limit(20).all()
            
        else:
            query = db_session.query(
                User.id,
                User.nickName,
                User.userName,
                func.count(RepaymentRecord.id).label('value')
            ).join(
                RepaymentRecord, User.id == RepaymentRecord.handler_id
            ).filter(
                RepaymentRecord.status == 1
            )
            
            if start_date:
                query = query.filter(func.date(RepaymentRecord.created_at) >= start_date)
            if end_date:
                query = query.filter(func.date(RepaymentRecord.created_at) <= end_date)
            
            result = query.group_by(User.id).order_by(text('value DESC')).limit(20).all()
        
        return {
            'code': 0,
            'data': [{
                'userId': r.id,
                'userName': r.nickName or r.userName,
                'value': float(r.value) if ranking_type == 'amount' else r.value
            } for r in result]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/debtor/debt-info', methods=['GET'])
def get_debtor_debt_info():
    try:
        phone = request.args.get('phone')
        
        if not phone:
            return {'code': 400, 'message': '请输入手机号'}
        
        cases = db_session.query(CasePool).filter(
            CasePool.debtor_phone.like(f'%{phone}%')
        ).all()
        
        if not cases:
            return {'code': 404, 'message': '未找到相关信息'}
        
        total_amount = sum(float(c.debt_amount or 0) for c in cases)
        
        return {
            'code': 0,
            'data': {
                'phone': phone,
                'totalAmount': total_amount,
                'cases': [c.to_dict() for c in cases]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}
