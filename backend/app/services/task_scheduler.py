from datetime import datetime, timedelta
import logging
from app import db_session
from app.models.case import CasePool
from app.models.operation_log import Notification
from app.services.message_service import notify_follow_remind

logger = logging.getLogger(__name__)


class TaskScheduler:
    
    @staticmethod
    def check_overdue_cases():
        try:
            today = datetime.now().date()
            
            overdue_cases = db_session.query(CasePool).filter(
                CasePool.case_status == 1,
                CasePool.due_date < today
            ).all()
            
            count = 0
            for case in overdue_cases:
                if case.current_handler_id:
                    notify_follow_remind(
                        case_id=case.id,
                        case_no=case.case_no,
                        handler_id=case.current_handler_id,
                        follow_time='今日'
                    )
                    count += 1
            
            logger.info(f'逾期案件提醒发送完成，共{count}条')
            return count
        except Exception as e:
            logger.error(f'检查逾期案件失败: {e}')
            return 0
    
    @staticmethod
    def check_follow_remind():
        try:
            today = datetime.now().date()
            tomorrow = today + timedelta(days=1)
            
            cases = db_session.execute(
                """
                SELECT c.id, c.case_no, c.current_handler_id, c.next_follow_time
                FROM case_pool c
                WHERE c.case_status = 1
                AND c.next_follow_time IS NOT NULL
                AND DATE(c.next_follow_time) = :tomorrow
                """,
                {'tomorrow': tomorrow}
            ).fetchall()
            
            count = 0
            for case in cases:
                if case[2]:
                    notify_follow_remind(
                        case_id=case[0],
                        case_no=case[1],
                        handler_id=case[2],
                        follow_time=case[3].strftime('%Y-%m-%d %H:%M')
                    )
                    count += 1
            
            logger.info(f'跟进提醒发送完成，共{count}条')
            return count
        except Exception as e:
            logger.error(f'检查跟进提醒失败: {e}')
            return 0
    
    @staticmethod
    def clean_old_logs():
        try:
            days = 30
            before_time = datetime.now() - timedelta(days=days)
            
            from app.models.operation_log import OperationLog, LoginLog
            
            operation_count = db_session.query(OperationLog).filter(
                OperationLog.oper_time < before_time
            ).delete()
            
            login_count = db_session.query(LoginLog).filter(
                LoginLog.login_time < before_time
            ).delete()
            
            db_session.commit()
            
            logger.info(f'清理日志完成：操作日志{operation_count}条，登录日志{login_count}条')
            return operation_count + login_count
        except Exception as e:
            db_session.rollback()
            logger.error(f'清理日志失败: {e}')
            return 0
    
    @staticmethod
    def update_case_statistics():
        try:
            db_session.execute(
                """
                UPDATE project p
                SET total_cases = (
                    SELECT COUNT(*) FROM case_pool c WHERE c.project_id = p.id
                ),
                total_amount = (
                    SELECT COALESCE(SUM(c.debt_amount), 0) FROM case_pool c WHERE c.project_id = p.id
                ),
                collected_amount = (
                    SELECT COALESCE(SUM(r.amount), 0) FROM repayment_record r 
                    WHERE r.project_id = p.id AND r.status = 1
                )
                """
            )
            
            db_session.commit()
            
            logger.info('案件统计更新完成')
            return True
        except Exception as e:
            db_session.rollback()
            logger.error(f'更新案件统计失败: {e}')
            return False
    
    @staticmethod
    def check_emergency_timeout():
        try:
            from app.models.visit import EmergencyHelp
            
            timeout_minutes = 30
            timeout_time = datetime.now() - timedelta(minutes=timeout_minutes)
            
            emergencies = db_session.query(EmergencyHelp).filter(
                EmergencyHelp.status == 0,
                EmergencyHelp.created_at < timeout_time
            ).all()
            
            count = 0
            for emergency in emergencies:
                emergency.status = 2
                
                admins = db_session.execute(
                    """
                    SELECT id FROM sys_user 
                    WHERE status = 1 AND del_flag = 0 
                    AND id IN (
                        SELECT user_id FROM sys_user_role 
                        WHERE role_id IN (SELECT id FROM sys_role WHERE role_code = 'admin')
                    )
                    """
                ).fetchall()
                
                for admin in admins:
                    Notification(
                        title='紧急求助超时提醒',
                        content=f'外访人员{emergency.handler_name}的紧急求助已超时{timeout_minutes}分钟，请立即处理！',
                        notification_type='emergency',
                        priority=3,
                        receiver_id=admin[0],
                        extra_data={'emergencyId': emergency.id}
                    )
                
                count += 1
            
            db_session.commit()
            logger.info(f'紧急求助超时检查完成，共{count}条')
            return count
        except Exception as e:
            db_session.rollback()
            logger.error(f'检查紧急求助超时失败: {e}')
            return 0


SCHEDULE_TASKS = [
    {
        'id': 'check_overdue_cases',
        'name': '检查逾期案件',
        'func': TaskScheduler.check_overdue_cases,
        'trigger': 'interval',
        'hours': 24,
        'description': '每日检查逾期案件并发送提醒'
    },
    {
        'id': 'check_follow_remind',
        'name': '跟进提醒',
        'func': TaskScheduler.check_follow_remind,
        'trigger': 'interval',
        'hours': 24,
        'description': '每日检查次日跟进计划并发送提醒'
    },
    {
        'id': 'clean_old_logs',
        'name': '清理历史日志',
        'func': TaskScheduler.clean_old_logs,
        'trigger': 'interval',
        'hours': 24,
        'description': '每日清理30天前的日志'
    },
    {
        'id': 'update_case_statistics',
        'name': '更新案件统计',
        'func': TaskScheduler.update_case_statistics,
        'trigger': 'interval',
        'hours': 1,
        'description': '每小时更新项目案件统计'
    },
    {
        'id': 'check_emergency_timeout',
        'name': '紧急求助超时检查',
        'func': TaskScheduler.check_emergency_timeout,
        'trigger': 'interval',
        'minutes': 5,
        'description': '每5分钟检查紧急求助超时'
    }
]
