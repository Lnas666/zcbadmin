from functools import wraps
from flask import g, request, jsonify
from app import db_session

def get_data_scope_user_ids(user_id):
    """获取用户数据权限范围内的用户ID列表"""
    try:
        result = db_session.execute(
            """SELECT role_code FROM sys_user_role sur 
               LEFT JOIN sys_role sr ON sur.role_id = sr.id 
               WHERE sur.user_id = :uid""",
            {'uid': user_id}
        )
        role = result.fetchone()
        
        if role and role.role_code == 'super_admin':
            return None
        
        result = db_session.execute(
            """SELECT data_scope FROM sys_user WHERE id = :uid""",
            {'uid': user_id}
        )
        user = result.fetchone()
        
        if not user:
            return [user_id]
        
        data_scope = user.data_scope
        
        if data_scope == 1:
            return None
        elif data_scope == 2:
            result = db_session.execute(
                """SELECT user_id FROM sys_user WHERE dept_id = (
                    SELECT dept_id FROM sys_user WHERE id = :uid
                )""",
                {'uid': user_id}
            )
            return [row.user_id for row in result]
        elif data_scope == 3:
            result = db_session.execute(
                """SELECT user_id FROM sys_user WHERE dept_id IN (
                    SELECT id FROM sys_dept WHERE parent_id = (
                        SELECT dept_id FROM sys_user WHERE id = :uid
                    ) OR dept_id = (
                        SELECT dept_id FROM sys_user WHERE id = :uid
                    )
                )""",
                {'uid': user_id}
            )
            return [row.user_id for row in result]
        else:
            return [user_id]
    except:
        return [user_id]

def check_project_access(f):
    """检查项目访问权限"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        project_id = kwargs.get('project_id') or request.view_args.get('project_id') or request.args.get('projectId')
        
        if not project_id:
            return f(*args, **kwargs)
        
        if g.role_code == 'super_admin':
            return f(*args, **kwargs)
        
        result = db_session.execute(
            """SELECT manager_id FROM project WHERE id = :pid AND del_flag = 0""",
            {'pid': int(project_id)}
        )
        project = result.fetchone()
        
        if not project:
            return {'code': 404, 'message': '项目不存在'}
        
        if project.manager_id == g.user_id:
            return f(*args, **kwargs)
        
        result = db_session.execute(
            """SELECT id FROM project_member 
               WHERE project_id = :pid AND user_id = :uid AND status = 1""",
            {'pid': int(project_id), 'uid': g.user_id}
        )
        
        if result.fetchone():
            return f(*args, **kwargs)
        
        return {'code': 403, 'message': '无权访问该项目'}
    
    return decorated_function

def check_case_access(f):
    """检查案件访问权限"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        case_id = kwargs.get('case_id') or request.view_args.get('case_id') or request.args.get('caseId')
        
        if not case_id:
            return f(*args, **kwargs)
        
        if g.role_code == 'super_admin':
            return f(*args, **kwargs)
        
        result = db_session.execute(
            """SELECT cp.project_id, cp.collector_id, p.manager_id 
               FROM case_pool cp 
               LEFT JOIN project p ON cp.project_id = p.id
               WHERE cp.id = :cid""",
            {'cid': int(case_id)}
        )
        case = result.fetchone()
        
        if not case:
            return {'code': 404, 'message': '案件不存在'}
        
        if case.manager_id == g.user_id:
            return f(*args, **kwargs)
        
        if case.collector_id == g.user_id:
            return f(*args, **kwargs)
        
        result = db_session.execute(
            """SELECT id FROM project_member 
               WHERE project_id = :pid AND user_id = :uid AND status = 1""",
            {'pid': case.project_id, 'uid': g.user_id}
        )
        
        if result.fetchone():
            return f(*args, **kwargs)
        
        return {'code': 403, 'message': '无权访问该案件'}
    
    return decorated_function

def check_visit_access(f):
    """检查外访任务访问权限"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        visit_id = kwargs.get('visit_id') or request.view_args.get('visit_id') or request.args.get('visitId')
        
        if not visit_id:
            return f(*args, **kwargs)
        
        if g.role_code == 'super_admin':
            return f(*args, **kwargs)
        
        result = db_session.execute(
            """SELECT v.project_id, v.visitor_id, p.manager_id 
               FROM visit_order v 
               LEFT JOIN project p ON v.project_id = p.id
               WHERE v.id = :vid""",
            {'vid': int(visit_id)}
        )
        visit = result.fetchone()
        
        if not visit:
            return {'code': 404, 'message': '外访任务不存在'}
        
        if visit.manager_id == g.user_id:
            return f(*args, **kwargs)
        
        if visit.visitor_id == g.user_id:
            return f(*args, **kwargs)
        
        result = db_session.execute(
            """SELECT id FROM project_member 
               WHERE project_id = :pid AND user_id = :uid AND status = 1""",
            {'pid': visit.project_id, 'uid': g.user_id}
        )
        
        if result.fetchone():
            return f(*args, **kwargs)
        
        return {'code': 403, 'message': '无权访问该外访任务'}
    
    return decorated_function

def filter_projects_by_access(user_id, role_code):
    """根据权限过滤项目列表"""
    if role_code == 'super_admin':
        result = db_session.execute(
            "SELECT id FROM project WHERE del_flag = 0"
        )
    else:
        result = db_session.execute(
            """SELECT DISTINCT p.id 
               FROM project p
               LEFT JOIN project_member pm ON p.id = pm.project_id
               WHERE p.del_flag = 0 
                 AND (p.manager_id = :uid OR pm.user_id = :uid)""",
            {'uid': user_id}
        )
    
    return [row.id for row in result]

def filter_cases_by_access(user_id, role_code):
    """根据权限过滤案件列表"""
    if role_code == 'super_admin':
        return None
    
    result = db_session.execute(
        """SELECT DISTINCT cp.id 
           FROM case_pool cp
           LEFT JOIN project p ON cp.project_id = p.id
           LEFT JOIN project_member pm ON cp.project_id = pm.project_id
           WHERE cp.del_flag = 0 
             AND (p.manager_id = :uid OR cp.collector_id = :uid OR pm.user_id = :uid)""",
        {'uid': user_id}
    )
    
    return [row.id for row in result]

def get_user_role_in_project(user_id, project_id):
    """获取用户在项目中的角色"""
    result = db_session.execute(
        """SELECT manager_id FROM project WHERE id = :pid""",
        {'pid': project_id}
    )
    project = result.fetchone()
    
    if project and project.manager_id == user_id:
        return 'manager'
    
    result = db_session.execute(
        """SELECT role FROM project_member 
           WHERE project_id = :pid AND user_id = :uid AND status = 1""",
        {'pid': project_id, 'uid': user_id}
    )
    member = result.fetchone()
    
    if member:
        return member.role
    
    return None

def can_edit_case(user_id, role_code, case_id):
    """检查是否可以编辑案件"""
    if role_code == 'super_admin':
        return True
    
    result = db_session.execute(
        """SELECT cp.project_id, cp.collector_id, p.manager_id 
           FROM case_pool cp 
           LEFT JOIN project p ON cp.project_id = p.id
           WHERE cp.id = :cid""",
        {'cid': case_id}
    )
    case = result.fetchone()
    
    if not case:
        return False
    
    if case.manager_id == user_id:
        return True
    
    if case.collector_id == user_id:
        return True
    
    result = db_session.execute(
        """SELECT role FROM project_member 
           WHERE project_id = :pid AND user_id = :uid AND status = 1""",
        {'pid': case.project_id, 'uid': user_id}
    )
    member = result.fetchone()
    
    if member and member.role == 'leader':
        return True
    
    return False

def can_assign_case(user_id, role_code, project_id):
    """检查是否可以分配案件"""
    if role_code == 'super_admin':
        return True
    
    result = db_session.execute(
        """SELECT manager_id FROM project WHERE id = :pid""",
        {'pid': project_id}
    )
    project = result.fetchone()
    
    if project and project.manager_id == user_id:
        return True
    
    result = db_session.execute(
        """SELECT role FROM project_member 
           WHERE project_id = :pid AND user_id = :uid AND status = 1""",
        {'pid': project_id, 'uid': user_id}
    )
    member = result.fetchone()
    
    if member and member.role == 'leader':
        return True
    
    return False
