from flask import Blueprint, request, g
from datetime import datetime
from app import db_session
from app.utils.auth import token_required
from app.services.task_scheduler import TaskScheduler, SCHEDULE_TASKS

bp = Blueprint('scheduler', __name__, url_prefix='/api/scheduler')


task_status = {}


@bp.route('/list', methods=['GET'])
@token_required
def get_task_list():
    try:
        tasks = []
        for task in SCHEDULE_TASKS:
            status = task_status.get(task['id'], {})
            tasks.append({
                'id': task['id'],
                'name': task['name'],
                'description': task['description'],
                'trigger': task['trigger'],
                'interval': task.get('hours', task.get('minutes', 0)),
                'intervalUnit': 'hours' if 'hours' in task else 'minutes',
                'lastRunTime': status.get('lastRunTime'),
                'lastRunResult': status.get('lastRunResult'),
                'nextRunTime': status.get('nextRunTime'),
                'isRunning': status.get('isRunning', False)
            })
        
        return {
            'code': 0,
            'message': 'success',
            'data': tasks
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/run/<task_id>', methods=['POST'])
@token_required
def run_task(task_id):
    try:
        task = next((t for t in SCHEDULE_TASKS if t['id'] == task_id), None)
        if not task:
            return {'code': 404, 'message': '任务不存在'}
        
        if task_status.get(task_id, {}).get('isRunning', False):
            return {'code': 400, 'message': '任务正在运行中'}
        
        task_status[task_id] = {
            'isRunning': True,
            'lastRunTime': datetime.now().isoformat()
        }
        
        try:
            result = task['func']()
            task_status[task_id]['lastRunResult'] = 'success' if result else 'failed'
            task_status[task_id]['result'] = result
        except Exception as e:
            task_status[task_id]['lastRunResult'] = 'error'
            task_status[task_id]['error'] = str(e)
        finally:
            task_status[task_id]['isRunning'] = False
        
        return {
            'code': 0,
            'message': '任务执行完成',
            'data': task_status[task_id]
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/status/<task_id>', methods=['GET'])
@token_required
def get_task_status(task_id):
    try:
        task = next((t for t in SCHEDULE_TASKS if t['id'] == task_id), None)
        if not task:
            return {'code': 404, 'message': '任务不存在'}
        
        status = task_status.get(task_id, {})
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'id': task_id,
                'name': task['name'],
                **status
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/run-all', methods=['POST'])
@token_required
def run_all_tasks():
    try:
        results = []
        for task in SCHEDULE_TASKS:
            task_id = task['id']
            
            if task_status.get(task_id, {}).get('isRunning', False):
                results.append({
                    'id': task_id,
                    'name': task['name'],
                    'status': 'skipped',
                    'message': '任务正在运行中'
                })
                continue
            
            task_status[task_id] = {
                'isRunning': True,
                'lastRunTime': datetime.now().isoformat()
            }
            
            try:
                result = task['func']()
                task_status[task_id]['lastRunResult'] = 'success'
                task_status[task_id]['result'] = result
                results.append({
                    'id': task_id,
                    'name': task['name'],
                    'status': 'success',
                    'result': result
                })
            except Exception as e:
                task_status[task_id]['lastRunResult'] = 'error'
                task_status[task_id]['error'] = str(e)
                results.append({
                    'id': task_id,
                    'name': task['name'],
                    'status': 'error',
                    'error': str(e)
                })
            finally:
                task_status[task_id]['isRunning'] = False
        
        return {
            'code': 0,
            'message': '所有任务执行完成',
            'data': results
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/history', methods=['GET'])
@token_required
def get_task_history():
    try:
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 20))
        task_id = request.args.get('taskId', '')
        
        history = []
        for tid, status in task_status.items():
            if task_id and tid != task_id:
                continue
            if status.get('lastRunTime'):
                history.append({
                    'taskId': tid,
                    'taskName': next((t['name'] for t in SCHEDULE_TASKS if t['id'] == tid), ''),
                    'runTime': status.get('lastRunTime'),
                    'result': status.get('lastRunResult'),
                    'isRunning': status.get('isRunning', False)
                })
        
        history.sort(key=lambda x: x['runTime'], reverse=True)
        
        total = len(history)
        history = history[(page - 1) * pageSize:page * pageSize]
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': history,
                'total': total,
                'page': page,
                'pageSize': pageSize
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}
