from flask import Flask
from flask_cors import CORS
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.ext.declarative import declarative_base
import redis

Base = declarative_base()
engine = None
Session = None
db_session = None
redis_client = None


def init_db(app):
    global engine, Session, db_session
    
    engine = create_engine(
        app.config['SQLALCHEMY_DATABASE_URI'],
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=app.config.get('SQLALCHEMY_ECHO', False)
    )
    
    Session = scoped_session(sessionmaker(bind=engine))
    db_session = Session
    
    return engine


def create_app(config_name='default'):
    from config import config
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    init_db(app)
    
    try:
        global redis_client
        redis_client = redis.Redis(
            host=app.config['REDIS_HOST'],
            port=app.config['REDIS_PORT'],
            password=app.config.get('REDIS_PASSWORD', ''),
            db=app.config.get('REDIS_DB', 0),
            decode_responses=True
        )
    except:
        redis_client = None
    
    from app.api.system import auth, user, dept, dict, menu, role, workflow, log, scheduler, file, swagger, cache_api, reminder
    from app.api.collection import case, follow, payment, template, project, visit, document, repayment, member, assign_rule
    from app.api.lawyer import lawsuit, pool
    from app.api.finance import expense, budget, salary
    from app.api.finance import payment as finance_payment
    from app.api import management
    from app.api.mini import index as mini
    from app.api.visit import index as visit_api
    from app.api import visit_app
    from app.api.hr import employee
    
    app.register_blueprint(auth.bp, url_prefix='/api/auth')
    app.register_blueprint(user.bp, url_prefix='/api/user')
    app.register_blueprint(dept.bp, url_prefix='/api/dept')
    app.register_blueprint(dict.bp, url_prefix='/api/dict')
    app.register_blueprint(menu.bp, url_prefix='/api/menu')
    app.register_blueprint(role.bp, url_prefix='/api/role')
    app.register_blueprint(workflow.bp, url_prefix='/api/workflow')
    app.register_blueprint(log.bp)
    app.register_blueprint(scheduler.bp)
    app.register_blueprint(file.bp)
    app.register_blueprint(swagger.bp)
    app.register_blueprint(cache_api.bp)
    app.register_blueprint(reminder.bp, url_prefix='/api/reminder')
    app.register_blueprint(management.bp, url_prefix='/api/management')
    app.register_blueprint(case.bp, url_prefix='/api/case')
    app.register_blueprint(follow.bp, url_prefix='/api/follow')
    app.register_blueprint(payment.bp, url_prefix='/api/payment')
    app.register_blueprint(template.bp, url_prefix='/api/template')
    app.register_blueprint(project.bp, url_prefix='/api/project')
    app.register_blueprint(visit.bp, url_prefix='/api/collection/visit')
    app.register_blueprint(document.bp, url_prefix='/api/document')
    app.register_blueprint(repayment.bp, url_prefix='/api/repayment')
    app.register_blueprint(member.bp, url_prefix='/api/member')
    app.register_blueprint(assign_rule.bp, url_prefix='/api/assign-rule')
    app.register_blueprint(lawsuit.bp, url_prefix='/api/lawsyer')
    app.register_blueprint(pool.bp, url_prefix='/api/lawsuit-pool')
    app.register_blueprint(expense.bp, url_prefix='/api/finance/expense')
    app.register_blueprint(finance_payment.bp, url_prefix='/api/finance/payment')
    app.register_blueprint(budget.bp, url_prefix='/api/finance/budget')
    app.register_blueprint(salary.bp, url_prefix='/api/finance/salary')
    app.register_blueprint(mini.bp, url_prefix='/api/mini')
    app.register_blueprint(visit_api.bp, url_prefix='/api/visit')
    app.register_blueprint(visit_app.bp)
    app.register_blueprint(employee.bp, url_prefix='/api/hr')
    
    @app.route('/api/health')
    def health_check():
        return {'status': 'ok', 'message': 'Service is running'}
    
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        if db_session:
            db_session.remove()
    
    return app
