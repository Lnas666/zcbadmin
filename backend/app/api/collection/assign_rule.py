from flask import Blueprint, request, jsonify
from app import db_session
from app.utils.auth import token_required
from datetime import datetime
import json

bp = Blueprint('assign_rule', __name__, url_prefix='/assign-rule')

@bp.route('/list', methods=['GET'])
@token_required
def get_rule_list():
    """获取自动分配规则列表"""
    try:
        project_id = request.args.get('projectId')
        
        result = db_session.execute(
            """SELECT * FROM assign_rule 
               WHERE project_id = :pid 
               ORDER BY priority ASC, created_at DESC""",
            {'pid': project_id}
        )
        
        rule_list = []
        for row in result:
            rule_list.append({
                'id': row.id,
                'ruleName': row.rule_name,
                'ruleType': row.rule_type,
                'minAmount': float(row.min_amount) if row.min_amount else 0,
                'maxAmount': float(row.max_amount) if row.max_amount else 0,
                'minDays': row.min_days or 0,
                'maxDays': row.max_days or 0,
                'regions': json.loads(row.regions) if row.regions else [],
                'assignTo': row.assign_to,
                'priority': row.priority,
                'enabled': bool(row.enabled),
                'createdAt': row.created_at.strftime('%Y-%m-%d %H:%M:%S') if row.created_at else None
            })
        
        return {'code': 0, 'data': rule_list}
    except Exception as e:
        return {'code': 400, 'message': str(e)}

@bp.route('/create', methods=['POST'])
@token_required
def create_rule():
    """创建自动分配规则"""
    try:
        data = request.get_json()
        
        db_session.execute(
            """INSERT INTO assign_rule 
               (project_id, rule_name, rule_type, min_amount, max_amount, 
                min_days, max_days, regions, assign_to, priority, enabled, created_at)
               VALUES 
               (:pid, :name, :type, :min_amt, :max_amt, 
                :min_days, :max_days, :regions, :assign_to, :priority, :enabled, :ctime)""",
            {
                'pid': data.get('projectId'),
                'name': data.get('ruleName'),
                'type': data.get('ruleType'),
                'min_amt': data.get('minAmount', 0),
                'max_amt': data.get('maxAmount', 0),
                'min_days': data.get('minDays', 0),
                'max_days': data.get('maxDays', 0),
                'regions': json.dumps(data.get('regions', [])),
                'assign_to': data.get('assignTo'),
                'priority': data.get('priority', 10),
                'enabled': 1 if data.get('enabled', True) else 0,
                'ctime': datetime.now()
            }
        )
        db_session.commit()
        
        return {'code': 0, 'message': '创建成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/update/<int:rule_id>', methods=['PUT'])
@token_required
def update_rule(rule_id):
    """更新自动分配规则"""
    try:
        data = request.get_json()
        
        update_fields = []
        params = {'id': rule_id}
        
        if 'ruleName' in data:
            update_fields.append('rule_name = :name')
            params['name'] = data['ruleName']
        
        if 'ruleType' in data:
            update_fields.append('rule_type = :type')
            params['type'] = data['ruleType']
        
        if 'minAmount' in data:
            update_fields.append('min_amount = :min_amt')
            params['min_amt'] = data['minAmount']
        
        if 'maxAmount' in data:
            update_fields.append('max_amount = :max_amt')
            params['max_amt'] = data['maxAmount']
        
        if 'minDays' in data:
            update_fields.append('min_days = :min_days')
            params['min_days'] = data['minDays']
        
        if 'maxDays' in data:
            update_fields.append('max_days = :max_days')
            params['max_days'] = data['maxDays']
        
        if 'regions' in data:
            update_fields.append('regions = :regions')
            params['regions'] = json.dumps(data['regions'])
        
        if 'assignTo' in data:
            update_fields.append('assign_to = :assign_to')
            params['assign_to'] = data['assignTo']
        
        if 'priority' in data:
            update_fields.append('priority = :priority')
            params['priority'] = data['priority']
        
        if 'enabled' in data:
            update_fields.append('enabled = :enabled')
            params['enabled'] = 1 if data['enabled'] else 0
        
        if not update_fields:
            return {'code': 400, 'message': '没有要更新的字段'}
        
        update_fields.append('updated_at = :utime')
        params['utime'] = datetime.now()
        
        sql = f"UPDATE assign_rule SET {', '.join(update_fields)} WHERE id = :id"
        db_session.execute(sql, params)
        db_session.commit()
        
        return {'code': 0, 'message': '更新成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/delete/<int:rule_id>', methods=['DELETE'])
@token_required
def delete_rule(rule_id):
    """删除自动分配规则"""
    try:
        db_session.execute(
            "DELETE FROM assign_rule WHERE id = :id",
            {'id': rule_id}
        )
        db_session.commit()
        
        return {'code': 0, 'message': '删除成功'}
    except Exception as e:
        db_session.rollback()
        return {'code': 400, 'message': str(e)}

@bp.route('/match', methods=['POST'])
@token_required
def match_rule():
    """匹配自动分配规则"""
    try:
        data = request.get_json()
        project_id = data.get('projectId')
        case_data = data.get('caseData', {})
        
        result = db_session.execute(
            """SELECT * FROM assign_rule 
               WHERE project_id = :pid AND enabled = 1 
               ORDER BY priority ASC""",
            {'pid': project_id}
        )
        
        rules = list(result)
        
        for rule in rules:
            matched = False
            
            if rule.rule_type == 'amount':
                amount = case_data.get('debtAmount', 0)
                if rule.min_amount <= amount <= rule.max_amount:
                    matched = True
            
            elif rule.rule_type == 'overdue':
                days = case_data.get('overdueDays', 0)
                if rule.min_days <= days <= rule.max_days:
                    matched = True
            
            elif rule.rule_type == 'region':
                regions = json.loads(rule.regions) if rule.regions else []
                case_region = case_data.get('province', '')
                if not regions or case_region in regions:
                    matched = True
            
            if matched:
                return {
                    'code': 0,
                    'data': {
                        'matched': True,
                        'assignTo': rule.assign_to,
                        'ruleName': rule.rule_name
                    }
                }
        
        return {'code': 0, 'data': {'matched': False}}
    except Exception as e:
        return {'code': 400, 'message': str(e)}
