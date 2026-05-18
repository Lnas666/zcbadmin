import os
import uuid
import hashlib
from datetime import datetime
from flask import request, g
from werkzeug.utils import secure_filename
from app import db_session
from app.utils.auth import token_required
from app.models.case import CasePool


UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {
    'image': {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'},
    'document': {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt'},
    'video': {'mp4', 'avi', 'mov', 'wmv', 'flv'},
    'audio': {'mp3', 'wav', 'amr', 'm4a'},
    'all': {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'pdf', 'doc', 'docx', 
            'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'mp4', 'avi', 'mov', 'wmv', 
            'flv', 'mp3', 'wav', 'amr', 'm4a'}
}

MAX_FILE_SIZE = 50 * 1024 * 1024


class FileStorage:
    
    @staticmethod
    def get_upload_path(category='common', date_based=True):
        base_path = os.path.join(UPLOAD_FOLDER, category)
        
        if date_based:
            today = datetime.now()
            date_path = os.path.join(base_path, str(today.year), 
                                    f'{today.month:02d}', f'{today.day:02d}')
        else:
            date_path = base_path
        
        if not os.path.exists(date_path):
            os.makedirs(date_path, exist_ok=True)
        
        return date_path
    
    @staticmethod
    def generate_filename(original_filename):
        ext = os.path.splitext(original_filename)[1].lower()
        unique_id = uuid.uuid4().hex
        return f'{unique_id}{ext}'
    
    @staticmethod
    def get_file_md5(file_path):
        md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                md5.update(chunk)
        return md5.hexdigest()
    
    @staticmethod
    def check_file_type(filename, file_type='all'):
        ext = os.path.splitext(filename)[1].lower().replace('.', '')
        allowed = ALLOWED_EXTENSIONS.get(file_type, ALLOWED_EXTENSIONS['all'])
        return ext in allowed
    
    @staticmethod
    def check_file_size(file):
        file.seek(0, 2)
        size = file.tell()
        file.seek(0)
        return size <= MAX_FILE_SIZE
    
    @staticmethod
    def save_file(file, category='common', sub_folder=None):
        try:
            if not file or not file.filename:
                return None, '文件不能为空'
            
            original_filename = secure_filename(file.filename)
            
            if not FileStorage.check_file_type(original_filename):
                return None, '不支持的文件类型'
            
            if not FileStorage.check_file_size(file):
                return None, f'文件大小超过限制({MAX_FILE_SIZE // 1024 // 1024}MB)'
            
            upload_path = FileStorage.get_upload_path(category)
            if sub_folder:
                upload_path = os.path.join(upload_path, sub_folder)
                if not os.path.exists(upload_path):
                    os.makedirs(upload_path, exist_ok=True)
            
            new_filename = FileStorage.generate_filename(original_filename)
            file_path = os.path.join(upload_path, new_filename)
            
            file.save(file_path)
            
            file_size = os.path.getsize(file_path)
            file_md5 = FileStorage.get_file_md5(file_path)
            
            relative_path = os.path.relpath(file_path, UPLOAD_FOLDER)
            
            return {
                'originalName': original_filename,
                'fileName': new_filename,
                'filePath': relative_path.replace('\\', '/'),
                'fileSize': file_size,
                'fileMd5': file_md5,
                'fileType': os.path.splitext(original_filename)[1].lower().replace('.', ''),
                'uploadTime': datetime.now().isoformat()
            }, None
            
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def delete_file(file_path):
        try:
            full_path = os.path.join(UPLOAD_FOLDER, file_path)
            if os.path.exists(full_path):
                os.remove(full_path)
                return True
            return False
        except Exception as e:
            print(f'删除文件失败: {e}')
            return False
    
    @staticmethod
    def get_file_info(file_path):
        try:
            full_path = os.path.join(UPLOAD_FOLDER, file_path)
            if not os.path.exists(full_path):
                return None
            
            stat = os.stat(full_path)
            return {
                'filePath': file_path,
                'fileSize': stat.st_size,
                'createTime': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modifyTime': datetime.fromtimestamp(stat.st_mtime).isoformat()
            }
        except Exception as e:
            return None


file_storage = FileStorage()
