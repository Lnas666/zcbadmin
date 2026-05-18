from flask import Blueprint, jsonify, request
from functools import wraps

bp = Blueprint('swagger', __name__, url_prefix='/api-docs')

swagger_spec = {
    "openapi": "3.0.0",
    "info": {
        "title": "案件管理系统API",
        "description": "催收案件管理系统后端API接口文档",
        "version": "1.0.0",
        "contact": {
            "name": "API Support",
            "email": "support@example.com"
        }
    },
    "servers": [
        {
            "url": "http://localhost:5000",
            "description": "开发服务器"
        },
        {
            "url": "http://192.168.9.105:5000",
            "description": "局域网服务器"
        }
    ],
    "components": {
        "securitySchemes": {
            "bearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            }
        },
        "schemas": {
            "ApiResponse": {
                "type": "object",
                "properties": {
                    "code": {"type": "integer", "description": "状态码，0表示成功"},
                    "message": {"type": "string", "description": "提示信息"},
                    "data": {"type": "object", "description": "返回数据"}
                }
            },
            "Case": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "caseNo": {"type": "string", "description": "案件编号"},
                    "projectName": {"type": "string", "description": "项目名称"},
                    "debtorName": {"type": "string", "description": "债务人姓名"},
                    "debtorPhone": {"type": "string", "description": "债务人电话"},
                    "debtAmount": {"type": "number", "description": "欠款金额"},
                    "caseStatus": {"type": "integer", "description": "案件状态"},
                    "currentHandlerName": {"type": "string", "description": "当前处理人"}
                }
            },
            "User": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "userName": {"type": "string", "description": "用户名"},
                    "realName": {"type": "string", "description": "真实姓名"},
                    "phone": {"type": "string", "description": "手机号"},
                    "deptName": {"type": "string", "description": "部门名称"}
                }
            },
            "LoginRequest": {
                "type": "object",
                "required": ["userName", "password"],
                "properties": {
                    "userName": {"type": "string", "description": "用户名"},
                    "password": {"type": "string", "description": "密码"}
                }
            },
            "PageResult": {
                "type": "object",
                "properties": {
                    "code": {"type": "integer"},
                    "message": {"type": "string"},
                    "data": {
                        "type": "object",
                        "properties": {
                            "list": {"type": "array", "items": {}},
                            "total": {"type": "integer"},
                            "page": {"type": "integer"},
                            "pageSize": {"type": "integer"}
                        }
                    }
                }
            }
        }
    },
    "paths": {
        "/api/auth/login": {
            "post": {
                "tags": ["认证"],
                "summary": "用户登录",
                "description": "通过用户名密码登录系统",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/LoginRequest"}
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "登录成功",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "code": {"type": "integer", "example": 0},
                                        "message": {"type": "string", "example": "登录成功"},
                                        "data": {
                                            "type": "object",
                                            "properties": {
                                                "token": {"type": "string"},
                                                "userInfo": {"$ref": "#/components/schemas/User"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/auth/info": {
            "get": {
                "tags": ["认证"],
                "summary": "获取用户信息",
                "security": [{"bearerAuth": []}],
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ApiResponse"}
                            }
                        }
                    }
                }
            }
        },
        "/api/case/list": {
            "get": {
                "tags": ["案件管理"],
                "summary": "获取案件列表",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                    {"name": "pageSize", "in": "query", "schema": {"type": "integer", "default": 20}},
                    {"name": "caseNo", "in": "query", "schema": {"type": "string"}},
                    {"name": "debtorName", "in": "query", "schema": {"type": "string"}},
                    {"name": "caseStatus", "in": "query", "schema": {"type": "integer"}},
                    {"name": "projectId", "in": "query", "schema": {"type": "integer"}}
                ],
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/PageResult"}
                            }
                        }
                    }
                }
            }
        },
        "/api/case/{id}": {
            "get": {
                "tags": ["案件管理"],
                "summary": "获取案件详情",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                ],
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "code": {"type": "integer"},
                                        "message": {"type": "string"},
                                        "data": {"$ref": "#/components/schemas/Case"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/case/assign": {
            "post": {
                "tags": ["案件管理"],
                "summary": "分配案件",
                "security": [{"bearerAuth": []}],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "required": ["caseIds", "handlerId"],
                                "properties": {
                                    "caseIds": {"type": "array", "items": {"type": "integer"}},
                                    "handlerId": {"type": "integer"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ApiResponse"}
                            }
                        }
                    }
                }
            }
        },
        "/api/project/list": {
            "get": {
                "tags": ["项目管理"],
                "summary": "获取项目列表",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {"name": "page", "in": "query", "schema": {"type": "integer"}},
                    {"name": "pageSize", "in": "query", "schema": {"type": "integer"}}
                ],
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/PageResult"}
                            }
                        }
                    }
                }
            }
        },
        "/api/log/operation/list": {
            "get": {
                "tags": ["日志管理"],
                "summary": "获取操作日志列表",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {"name": "page", "in": "query", "schema": {"type": "integer"}},
                    {"name": "pageSize", "in": "query", "schema": {"type": "integer"}},
                    {"name": "title", "in": "query", "schema": {"type": "string"}},
                    {"name": "operatorName", "in": "query", "schema": {"type": "string"}}
                ],
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/PageResult"}
                            }
                        }
                    }
                }
            }
        },
        "/api/log/notification/list": {
            "get": {
                "tags": ["消息通知"],
                "summary": "获取消息列表",
                "security": [{"bearerAuth": []}],
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/PageResult"}
                            }
                        }
                    }
                }
            }
        },
        "/api/scheduler/list": {
            "get": {
                "tags": ["定时任务"],
                "summary": "获取任务列表",
                "security": [{"bearerAuth": []}],
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ApiResponse"}
                            }
                        }
                    }
                }
            }
        },
        "/api/file/upload": {
            "post": {
                "tags": ["文件管理"],
                "summary": "上传文件",
                "security": [{"bearerAuth": []}],
                "requestBody": {
                    "required": True,
                    "content": {
                        "multipart/form-data": {
                            "schema": {
                                "type": "object",
                                "required": ["file"],
                                "properties": {
                                    "file": {"type": "string", "format": "binary"},
                                    "category": {"type": "string", "default": "common"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "成功",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ApiResponse"}
                            }
                        }
                    }
                }
            }
        }
    },
    "tags": [
        {"name": "认证", "description": "用户认证相关接口"},
        {"name": "案件管理", "description": "案件管理相关接口"},
        {"name": "项目管理", "description": "项目管理相关接口"},
        {"name": "日志管理", "description": "日志管理相关接口"},
        {"name": "消息通知", "description": "消息通知相关接口"},
        {"name": "定时任务", "description": "定时任务相关接口"},
        {"name": "文件管理", "description": "文件管理相关接口"}
    ]
}


@bp.route('/swagger.json', methods=['GET'])
def get_swagger_json():
    return jsonify(swagger_spec)


@bp.route('/', methods=['GET'])
def swagger_ui():
    return '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>API文档 - 案件管理系统</title>
    <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@3/swagger-ui.css">
    <style>
        html { box-sizing: border-box; overflow: -moz-scrollbars-vertical; overflow-y: scroll; }
        *, *:before, *:after { box-sizing: inherit; }
        body { margin:0; padding:0; }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@3/swagger-ui-bundle.js"></script>
    <script src="https://unpkg.com/swagger-ui-dist@3/swagger-ui-standalone-preset.js"></script>
    <script>
    window.onload = function() {
        SwaggerUIBundle({
            url: "/api-docs/swagger.json",
            dom_id: '#swagger-ui',
            presets: [
                SwaggerUIBundle.presets.apis,
                SwaggerUIStandalonePreset
            ],
            layout: "StandaloneLayout",
            deepLinking: true,
            defaultModelsExpandDepth: 1,
            defaultModelExpandDepth: 1,
        })
    }
    </script>
</body>
</html>
'''
