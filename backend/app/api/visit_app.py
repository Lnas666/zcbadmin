from flask import Blueprint, request, jsonify
from app import db_session
from app.models.case import CasePool
from app.models.system import SysUser as User
from app.models.visit import (
    VisitTask, VisitTrack, VisitEvidence, VisitCollectionRecord,
    EmergencyHelp, LocationReport, OfflineSync, AppConfig
)
from app.utils.auth import token_required, generate_token, verify_password
from app.utils.snowflake import generate_distributed_id
from datetime import datetime, date, timedelta
from sqlalchemy import func
import json
import os

bp = Blueprint('visit_app', __name__, url_prefix='/api/visit_app')


@bp.route('/task/list', methods=['GET'])
@token_required
def get_task_list():
    try:
        user_id = request.user_id
        status = request.args.get('status', '')
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 10))
        
        query = db_session.query(VisitTask).filter(
            VisitTask.handler_id == user_id
        )
        
        if status:
            query = query.filter(VisitTask.status == int(status))
        
        total = query.count()
        list_data = query.order_by(VisitTask.priority.desc(), VisitTask.plan_date.asc()).offset((page - 1) * pageSize).limit(pageSize).all()
        
        return {
            'code': 0,
            'data': {
                'total': total,
                'list': [item.to_dict() for item in list_data]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/task/<int:task_id>', methods=['GET'])
@token_required
def get_task_detail(task_id):
    try:
        task = db_session.query(VisitTask).filter(VisitTask.id == task_id).first()
        
        if not task:
            return {'code': 404, 'message': '任务不存在'}
        
        tracks = db_session.query(VisitTrack).filter(
            VisitTrack.task_id == task_id
        ).order_by(VisitTrack.created_at.desc()).limit(50).all()
        
        evidences = db_session.query(VisitEvidence).filter(
            VisitEvidence.task_id == task_id,
            VisitEvidence.status == 1
        ).all()
        
        records = db_session.query(VisitCollectionRecord).filter(
            VisitCollectionRecord.task_id == task_id
        ).order_by(VisitCollectionRecord.created_at.desc()).all()
        
        return {
            'code': 0,
            'data': {
                'task': task.to_dict(),
                'tracks': [t.to_dict() for t in tracks],
                'evidences': [e.to_dict() for e in evidences],
                'records': [r.to_dict() for r in records]
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/task/<int:task_id>/accept', methods=['POST'])
@token_required
def accept_task(task_id):
    try:
        user_id = request.user_id
        
        task = db_session.query(VisitTask).filter(VisitTask.id == task_id).first()
        if not task:
            return {'code': 404, 'message': '任务不存在'}
        
        if task.handler_id != user_id:
            return {'code': 403, 'message': '无权限操作'}
        
        if task.status != 0:
            return {'code': 400, 'message': '任务状态不允许接收'}
        
        task.status = 1
        task.accept_time = datetime.now()
        db_session.commit()
        
        return {'code': 0, 'message': '任务已接收', 'data': task.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/task/<int:task_id>/start', methods=['POST'])
@token_required
def start_task(task_id):
    try:
        user_id = request.user_id
        
        task = db_session.query(VisitTask).filter(VisitTask.id == task_id).first()
        if not task:
            return {'code': 404, 'message': '任务不存在'}
        
        if task.handler_id != user_id:
            return {'code': 403, 'message': '无权限操作'}
        
        if task.status != 1:
            return {'code': 400, 'message': '任务状态不允许开始'}
        
        task.status = 2
        task.start_time = datetime.now()
        db_session.commit()
        
        return {'code': 0, 'message': '任务已开始', 'data': task.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/task/<int:task_id>/complete', methods=['POST'])
@token_required
def complete_task(task_id):
    try:
        user_id = request.user_id
        data = request.get_json() or {}
        
        task = db_session.query(VisitTask).filter(VisitTask.id == task_id).first()
        if not task:
            return {'code': 404, 'message': '任务不存在'}
        
        if task.handler_id != user_id:
            return {'code': 403, 'message': '无权限操作'}
        
        if task.status not in [1, 2]:
            return {'code': 400, 'message': '任务状态不允许完成'}
        
        task.status = 3
        task.finish_time = datetime.now()
        task.remark = data.get('remark', task.remark)
        db_session.commit()
        
        return {'code': 0, 'message': '任务已完成', 'data': task.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/task/create', methods=['POST'])
@token_required
def create_task():
    try:
        user_id = request.user_id
        user = db_session.query(User).filter(User.id == user_id).first()
        data = request.get_json()
        
        case_id = data.get('caseId')
        case = db_session.query(CasePool).filter(CasePool.id == case_id).first()
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        task_no = f'VT{datetime.now().strftime("%Y%m%d%H%M%S")}'
        
        task = VisitTask(
            task_no=task_no,
            case_id=case_id,
            case_no=case.case_no,
            debtor_name=case.debtor_name,
            debtor_phone=case.debtor_phone,
            province=case.province,
            city=case.city,
            district=case.district,
            address=case.debtor_address,
            full_address=case.debtor_address,
            latitude=case.latitude,
            longitude=case.longitude,
            task_type=data.get('taskType', 'normal'),
            priority=data.get('priority', 1),
            plan_date=data.get('planDate'),
            plan_time=data.get('planTime'),
            task_content=data.get('taskContent', ''),
            assign_user_id=user_id,
            assign_user_name=user.real_name or user.user_name if user else '',
            assign_time=datetime.now(),
            handler_id=data.get('handlerId', user_id),
            handler_name=data.get('handlerName', user.real_name or user.user_name if user else ''),
            status=0
        )
        
        db_session.add(task)
        db_session.commit()
        
        return {'code': 0, 'message': '任务创建成功', 'data': task.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/track/add', methods=['POST'])
@token_required
def add_track():
    try:
        user_id = request.user_id
        user = db_session.query(User).filter(User.id == user_id).first()
        data = request.get_json()
        
        track = VisitTrack(
            task_id=data.get('taskId'),
            handler_id=user_id,
            handler_name=user.real_name or user.user_name if user else '',
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            address=data.get('address', ''),
            track_type=data.get('trackType', 'location'),
            speed=data.get('speed'),
            direction=data.get('direction'),
            altitude=data.get('altitude'),
            accuracy=data.get('accuracy'),
            remark=data.get('remark', '')
        )
        
        db_session.add(track)
        db_session.commit()
        
        return {'code': 0, 'message': '轨迹记录成功', 'data': track.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/track/<int:task_id>', methods=['GET'])
@token_required
def get_task_tracks(task_id):
    try:
        start_time = request.args.get('startTime')
        end_time = request.args.get('endTime')
        
        query = db_session.query(VisitTrack).filter(
            VisitTrack.task_id == task_id
        )
        
        if start_time:
            query = query.filter(VisitTrack.created_at >= start_time)
        if end_time:
            query = query.filter(VisitTrack.created_at <= end_time)
        
        tracks = query.order_by(VisitTrack.created_at.asc()).all()
        
        return {
            'code': 0,
            'data': [t.to_dict() for t in tracks]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/evidence/upload', methods=['POST'])
@token_required
def upload_evidence():
    try:
        user_id = request.user_id
        user = db_session.query(User).filter(User.id == user_id).first()
        
        task_id = request.form.get('taskId', type=int)
        case_id = request.form.get('caseId', type=int)
        evidence_type = request.form.get('evidenceType')
        evidence_name = request.form.get('evidenceName', '')
        description = request.form.get('description', '')
        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')
        address = request.form.get('address', '')
        
        file = request.files.get('file')
        if not file:
            return {'code': 400, 'message': '请上传文件'}
        
        upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'uploads', 'evidence')
        os.makedirs(upload_dir, exist_ok=True)
        
        filename = f'{datetime.now().strftime("%Y%m%d%H%M%S")}_{user_id}_{file.filename}'
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        
        file_size = os.path.getsize(filepath)
        file_ext = os.path.splitext(filename)[1]
        
        evidence = VisitEvidence(
            task_id=task_id,
            case_id=case_id,
            handler_id=user_id,
            handler_name=user.real_name or user.user_name if user else '',
            evidence_type=evidence_type,
            evidence_name=evidence_name or filename,
            file_path=f'/uploads/evidence/{filename}',
            file_size=file_size,
            file_ext=file_ext,
            shoot_time=datetime.now(),
            latitude=latitude,
            longitude=longitude,
            address=address,
            description=description,
            upload_time=datetime.now(),
            is_synced=1
        )
        
        db_session.add(evidence)
        db_session.commit()
        
        return {'code': 0, 'message': '上传成功', 'data': evidence.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/evidence/<int:task_id>', methods=['GET'])
@token_required
def get_task_evidences(task_id):
    try:
        evidences = db_session.query(VisitEvidence).filter(
            VisitEvidence.task_id == task_id,
            VisitEvidence.status == 1
        ).order_by(VisitEvidence.created_at.desc()).all()
        
        return {
            'code': 0,
            'data': [e.to_dict() for e in evidences]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/record/create', methods=['POST'])
@token_required
def create_record():
    try:
        user_id = request.user_id
        user = db_session.query(User).filter(User.id == user_id).first()
        data = request.get_json()
        
        record = VisitCollectionRecord(
            id=generate_distributed_id(),
            task_id=data.get('taskId'),
            case_id=data.get('caseId'),
            case_no=data.get('caseNo'),
            debtor_name=data.get('debtorName'),
            handler_id=user_id,
            handler_name=user.real_name or user.user_name if user else '',
            contact_name=data.get('contactName'),
            contact_relation=data.get('contactRelation'),
            contact_phone=data.get('contactPhone'),
            visit_result=data.get('visitResult'),
            result_detail=data.get('resultDetail'),
            promise_amount=data.get('promiseAmount', 0),
            promise_date=data.get('promiseDate'),
            repay_ability=data.get('repayAbility'),
            follow_type=data.get('followType'),
            follow_content=data.get('followContent'),
            next_follow_time=data.get('nextFollowTime'),
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            address=data.get('address'),
            evidence_ids=data.get('evidenceIds'),
            is_offline=0
        )
        
        db_session.add(record)
        db_session.commit()
        
        return {'code': 0, 'message': '记录保存成功', 'data': record.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/record/<int:task_id>', methods=['GET'])
@token_required
def get_task_records(task_id):
    try:
        records = db_session.query(VisitCollectionRecord).filter(
            VisitCollectionRecord.task_id == task_id
        ).order_by(VisitCollectionRecord.created_at.desc()).all()
        
        return {
            'code': 0,
            'data': [r.to_dict() for r in records]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/emergency/create', methods=['POST'])
@token_required
def create_emergency():
    try:
        user_id = request.user_id
        user = db_session.query(User).filter(User.id == user_id).first()
        data = request.get_json()
        
        emergency = EmergencyHelp(
            user_id=user_id,
            user_name=user.real_name or user.user_name if user else '',
            user_phone=user.phone,
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            address=data.get('address', ''),
            help_type=data.get('helpType', 'emergency'),
            description=data.get('description', ''),
            task_id=data.get('taskId'),
            case_id=data.get('caseId'),
            status=0
        )
        
        db_session.add(emergency)
        db_session.commit()
        
        return {'code': 0, 'message': '求助已发送', 'data': emergency.to_dict()}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/emergency/list', methods=['GET'])
@token_required
def get_emergency_list():
    try:
        user_id = request.user_id
        status = request.args.get('status', '')
        
        query = db_session.query(EmergencyHelp).filter(
            EmergencyHelp.user_id == user_id
        )
        
        if status:
            query = query.filter(EmergencyHelp.status == int(status))
        
        list_data = query.order_by(EmergencyHelp.created_at.desc()).limit(20).all()
        
        return {
            'code': 0,
            'data': [e.to_dict() for e in list_data]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/location/report', methods=['POST'])
@token_required
def report_location():
    try:
        user_id = request.user_id
        user = db_session.query(User).filter(User.id == user_id).first()
        data = request.get_json()
        
        location = LocationReport(
            user_id=user_id,
            user_name=user.real_name or user.user_name if user else '',
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            address=data.get('address', ''),
            speed=data.get('speed'),
            direction=data.get('direction'),
            altitude=data.get('altitude'),
            accuracy=data.get('accuracy'),
            battery_level=data.get('batteryLevel'),
            network_type=data.get('networkType'),
            is_charging=data.get('isCharging', 0),
            report_type=data.get('reportType', 'auto')
        )
        
        db_session.add(location)
        db_session.commit()
        
        return {'code': 0, 'message': '位置上报成功'}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/location/history', methods=['GET'])
@token_required
def get_location_history():
    try:
        user_id = request.user_id
        start_time = request.args.get('startTime')
        end_time = request.args.get('endTime')
        
        query = db_session.query(LocationReport).filter(
            LocationReport.user_id == user_id
        )
        
        if start_time:
            query = query.filter(LocationReport.created_at >= start_time)
        if end_time:
            query = query.filter(LocationReport.created_at <= end_time)
        
        locations = query.order_by(LocationReport.created_at.desc()).limit(100).all()
        
        return {
            'code': 0,
            'data': [l.to_dict() for l in locations]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/offline/sync', methods=['POST'])
@token_required
def sync_offline_data():
    try:
        user_id = request.user_id
        data = request.get_json()
        
        sync_list = data.get('data', [])
        
        for item in sync_list:
            data_type = item.get('dataType')
            data_content = json.dumps(item.get('data'))
            
            sync = OfflineSync(
                user_id=user_id,
                data_type=data_type,
                data_id=item.get('dataId'),
                action=item.get('action', 'create'),
                data_content=data_content,
                sync_status=1,
                sync_time=datetime.now()
            )
            
            db_session.add(sync)
        
        db_session.commit()
        
        return {'code': 0, 'message': '同步成功'}
        
    except Exception as e:
        db_session.rollback()
        return {'code': 500, 'message': str(e)}


@bp.route('/offline/pending', methods=['GET'])
@token_required
def get_pending_offline_data():
    try:
        user_id = request.user_id
        
        syncs = db_session.query(OfflineSync).filter(
            OfflineSync.user_id == user_id,
            OfflineSync.sync_status == 0
        ).all()
        
        return {
            'code': 0,
            'data': [s.to_dict() for s in syncs]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/config', methods=['GET'])
@token_required
def get_config():
    try:
        configs = db_session.query(AppConfig).filter(
            AppConfig.status == 1
        ).all()
        
        result = {}
        for c in configs:
            if c.config_type == 'number':
                result[c.config_key] = int(c.config_value) if c.config_value else 0
            elif c.config_type == 'boolean':
                result[c.config_key] = c.config_value == 'true'
            elif c.config_type == 'json':
                result[c.config_key] = json.loads(c.config_value) if c.config_value else None
            else:
                result[c.config_key] = c.config_value
        
        return {'code': 0, 'data': result}
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/case/search', methods=['GET'])
@token_required
def search_case():
    try:
        keyword = request.args.get('keyword', '')
        
        if not keyword:
            return {'code': 400, 'message': '请输入搜索关键词'}
        
        cases = db_session.query(CasePool).filter(
            (CasePool.debtor_name.like(f'%{keyword}%')) |
            (CasePool.debtor_phone.like(f'%{keyword}%')) |
            (CasePool.case_no.like(f'%{keyword}%'))
        ).limit(20).all()
        
        return {
            'code': 0,
            'data': [{
                'id': c.id,
                'caseNo': c.case_no,
                'debtorName': c.debtor_name,
                'debtorPhone': c.debtor_phone,
                'debtAmount': float(c.debt_amount) if c.debt_amount else 0,
                'address': c.debtor_address,
                'latitude': float(c.latitude) if c.latitude else None,
                'longitude': float(c.longitude) if c.longitude else None
            } for c in cases]
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/statistics/summary', methods=['GET'])
@token_required
def get_summary():
    try:
        user_id = request.user_id
        today = date.today()
        
        total_tasks = db_session.query(func.count(VisitTask.id)).filter(
            VisitTask.handler_id == user_id
        ).scalar() or 0
        
        pending_tasks = db_session.query(func.count(VisitTask.id)).filter(
            VisitTask.handler_id == user_id,
            VisitTask.status.in_([0, 1, 2])
        ).scalar() or 0
        
        completed_tasks = db_session.query(func.count(VisitTask.id)).filter(
            VisitTask.handler_id == user_id,
            VisitTask.status == 3,
            func.date(VisitTask.finish_time) == today
        ).scalar() or 0
        
        today_visits = db_session.query(func.count(VisitCollectionRecord.id)).filter(
            VisitCollectionRecord.handler_id == user_id,
            func.date(VisitCollectionRecord.created_at) == today
        ).scalar() or 0
        
        return {
            'code': 0,
            'data': {
                'totalTasks': total_tasks,
                'pendingTasks': pending_tasks,
                'completedTasks': completed_tasks,
                'todayVisits': today_visits
            }
        }
        
    except Exception as e:
        return {'code': 500, 'message': str(e)}
