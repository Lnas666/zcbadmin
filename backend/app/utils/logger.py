import logging
import os
from datetime import datetime


log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'logs')
if not os.path.exists(log_dir):
    os.makedirs(log_dir, exist_ok=True)


log_file = os.path.join(log_dir, f'app_{datetime.now().strftime("%Y%m%d")}.log')


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)


logger = logging.getLogger('app')


def get_logger(name):
    return logging.getLogger(name)


def log_info(message, module=None):
    if module:
        logging.getLogger(module).info(message)
    else:
        logger.info(message)


def log_error(message, module=None, exc_info=False):
    if module:
        logging.getLogger(module).error(message, exc_info=exc_info)
    else:
        logger.error(message, exc_info=exc_info)


def log_warning(message, module=None):
    if module:
        logging.getLogger(module).warning(message)
    else:
        logger.warning(message)


def log_debug(message, module=None):
    if module:
        logging.getLogger(module).debug(message)
    else:
        logger.debug(message)


def log_exception(message, module=None):
    if module:
        logging.getLogger(module).exception(message)
    else:
        logger.exception(message)
