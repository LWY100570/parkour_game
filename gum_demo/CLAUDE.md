# Python项目代码生成规范

## 项目结构规范
- 遵循标准Python包结构
- 使用绝对导入
- 模块化设计，每个文件职责单一
- 测试文件与源码分离

## 编码规范
- 遵循PEP 8风格指南
- 使用类型提示 (Python 3.5+)
- 函数和类必须有docstring
- 使用4个空格缩进
- 最大行长度79字符

## 安全规范
- 使用参数化查询防止SQL注入
- 对用户输入进行验证和清理
- 使用JWT进行认证
- 敏感配置使用环境变量

## Flask项目规范
### 应用结构
```python
# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
socketio = SocketIO()
jwt = JWTManager()

def create_app(config_class='config.Config'):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    socketio.init_app(app)
    jwt.init_app(app)
    
    from app.routes import main
    app.register_blueprint(main)
    
    return app
```

### 模型规范
```python
# app/models/user.py
from app import db
from datetime import datetime
from typing import Optional

class User(db.Model):
    """用户模型"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # 关系
    games = db.relationship('Game', backref='player', lazy=True)
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }
```

### 路由规范
```python
# app/routes/auth.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.models.user import User
from app import db
from typing import Dict, Any

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['POST'])
def register() -> Dict[str, Any]:
    """用户注册"""
    data = request.get_json()
    
    # 验证输入
    if not all(key in data for key in ('username', 'email', 'password')):
        return jsonify({'error': '缺少必要字段'}), 400
    
    # 检查用户是否存在
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 409
    
    # 创建用户
    user = User(
        username=data['username'],
        email=data['email']
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': '注册成功', 'user': user.to_dict()}), 201

@auth.route('/login', methods=['POST'])
def login() -> Dict[str, Any]:
    """用户登录"""
    data = request.get_json()
    
    user = User.query.filter_by(email=data['email']).first()
    if user and user.check_password(data['password']):
        access_token = create_access_token(identity=user.id)
        return jsonify({'access_token': access_token}), 200
    
    return jsonify({'error': '无效的邮箱或密码'}), 401
```

### WebSocket规范
```python
# app/services/game_socket.py
from flask_socketio import emit, join_room, leave_room
from app import socketio
from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from typing import Dict, Any

@socketio.on('join_game')
@jwt_required()
def handle_join_game(data: Dict[str, Any]) -> None:
    """处理加入游戏房间"""
    user_id = get_jwt_identity()
    room_id = data.get('room_id')
    
    if not room_id:
        emit('error', {'message': '缺少房间ID'})
        return
    
    join_room(room_id)
    emit('player_joined', {'user_id': user_id}, room=room_id)

@socketio.on('player_move')
@jwt_required()
def handle_player_move(data: Dict[str, Any]) -> None:
    """处理玩家移动"""
    user_id = get_jwt_identity()
    room_id = data.get('room_id')
    position = data.get('position')
    
    # 验证位置数据
    if not all(key in position for key in ('x', 'y')):
        emit('error', {'message': '无效的位置数据'})
        return
    
    emit('player_moved', {
        'user_id': user_id,
        'position': position
    }, room=room_id)
```

### 测试规范
```python
# tests/test_auth.py
import pytest
from app import create_app, db
from app.models.user import User
from datetime import datetime

class TestAuth:
    """认证测试"""
    
    def setup_method(self):
        """测试设置"""
        self.app = create_app('config.TestConfig')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
    
    def teardown_method(self):
        """测试清理"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_register(self):
        """测试用户注册"""
        response = self.client.post('/auth/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['message'] == '注册成功'
    
    def test_login(self):
        """测试用户登录"""
        # 创建测试用户
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        response = self.client.post('/auth/login', json={
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'access_token' in data
```

## 工具配置规范
- 使用Black进行代码格式化
- 使用Flake8进行代码检查
- 使用pytest进行测试
- 使用coverage进行代码覆盖率检查

## 性能优化规范
- 使用数据库连接池
- 实现缓存机制（Redis）
- 异步处理耗时操作
- 使用CDN加速静态资源

## 部署规范
- 使用Gunicorn作为WSGI服务器
- Nginx作为反向代理
- 使用Supervisor管理进程
- 配置HTTPS