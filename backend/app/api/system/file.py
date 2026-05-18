from flask import Blueprint, request, g, send_file, send_from_directory
from datetime import datetime
from app import db_session
from app.utils.auth import token_required
from app.utils.file_storage import file_storage, UPLOAD_FOLDER

bp = Blueprint('file', __name__, url_prefix='/api/file')


@bp.route('/upload', methods=['POST'])
@token_required
def upload_file():
    try:
        file = request.files.get('file')
        category = request.form.get('category', 'common')
        sub_folder = request.form.get('subFolder', None)
        
        if not file:
            return {'code': 400, 'message': '请选择要上传的文件'}
        
        result, error = file_storage.save_file(file, category, sub_folder)
        
        if error:
            return {'code': 400, 'message': error}
        
        return {
            'code': 0,
            'message': '上传成功',
            'data': result
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/upload-batch', methods=['POST'])
@token_required
def upload_batch():
    try:
        files = request.files.getlist('files')
        category = request.form.get('category', 'common')
        sub_folder = request.form.get('subFolder', None)
        
        if not files:
            return {'code': 400, 'message': '请选择要上传的文件'}
        
        results = []
        errors = []
        
        for i, file in enumerate(files):
            result, error = file_storage.save_file(file, category, sub_folder)
            if error:
                errors.append({'index': i, 'name': file.filename, 'error': error})
            else:
                results.append(result)
        
        return {
            'code': 0,
            'message': f'成功上传{len(results)}个文件',
            'data': {
                'success': results,
                'failed': errors,
                'total': len(files),
                'successCount': len(results),
                'failedCount': len(errors)
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/download/<path:file_path>', methods=['GET'])
@token_required
def download_file(file_path):
    try:
        full_path = file_storage.get_file_info(file_path)
        if not full_path:
            return {'code': 404, 'message': '文件不存在'}
        
        directory = os.path.join(UPLOAD_FOLDER, os.path.dirname(file_path))
        filename = os.path.basename(file_path)
        
        return send_from_directory(directory, filename, as_attachment=True)
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/preview/<path:file_path>', methods=['GET'])
@token_required
def preview_file(file_path):
    try:
        import os
        
        full_path = os.path.join(UPLOAD_FOLDER, file_path)
        if not os.path.exists(full_path):
            return {'code': 404, 'message': '文件不存在'}
        
        directory = os.path.dirname(full_path)
        filename = os.path.basename(full_path)
        
        ext = os.path.splitext(filename)[1].lower()
        image_exts = ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp']
        
        if ext in image_exts:
            return send_from_directory(directory, filename)
        else:
            return send_from_directory(directory, filename, as_attachment=True)
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/delete', methods=['DELETE'])
@token_required
def delete_file():
    try:
        data = request.get_json()
        file_path = data.get('filePath')
        
        if not file_path:
            return {'code': 400, 'message': '文件路径不能为空'}
        
        success = file_storage.delete_file(file_path)
        
        if success:
            return {'code': 0, 'message': '删除成功'}
        else:
            return {'code': 404, 'message': '文件不存在'}
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/info/<path:file_path>', methods=['GET'])
@token_required
def get_file_info(file_path):
    try:
        info = file_storage.get_file_info(file_path)
        
        if not info:
            return {'code': 404, 'message': '文件不存在'}
        
        return {
            'code': 0,
            'message': 'success',
            'data': info
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}


@bp.route('/list', methods=['GET'])
@token_required
def list_files():
    try:
        import os
        
        category = request.args.get('category', 'common')
        page = int(request.args.get('page', 1))
        pageSize = int(request.args.get('pageSize', 20))
        
        base_path = os.path.join(UPLOAD_FOLDER, category)
        if not os.path.exists(base_path):
            return {
                'code': 0,
                'message': 'success',
                'data': {'list': [], 'total': 0}
            }
        
        files = []
        for root, dirs, filenames in os.walk(base_path):
            for filename in filenames:
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, UPLOAD_FOLDER)
                stat = os.stat(full_path)
                
                files.append({
                    'fileName': filename,
                    'filePath': rel_path.replace('\\', '/'),
                    'fileSize': stat.st_size,
                    'createTime': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    'modifyTime': datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
        
        files.sort(key=lambda x: x['createTime'], reverse=True)
        
        total = len(files)
        files = files[(page - 1) * pageSize:page * pageSize]
        
        return {
            'code': 0,
            'message': 'success',
            'data': {
                'list': files,
                'total': total,
                'page': page,
                'pageSize': pageSize
            }
        }
    except Exception as e:
        return {'code': 500, 'message': str(e)}
