from flask import Flask, request, jsonify, send_from_directory, render_template_string
from flask_cors import CORS
from models import db, FoodCategory, Food, MealRecord, MealItem
from datetime import datetime, date, time
from functools import wraps
import os
import jwt
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', static_url_path='/static')

# 配置
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///food_tracker.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'food-tracker-secret-key')
app.config['JWT_ALGORITHM'] = os.getenv('JWT_ALGORITHM', 'HS256')
app.config['ADMIN_ACCOUNT'] = os.getenv('ADMIN_ACCOUNT', 'admin')
app.config['ADMIN_PASSWORD'] = os.getenv('ADMIN_PASSWORD', 'password')

# 初始化
db.init_app(app)
CORS(app)

# 建立資料庫表格
with app.app_context():
    db.create_all()
    
    # 建立預設食物類別
    if FoodCategory.query.count() == 0:
        default_categories = [
            '主食類',
            '蛋白質類', 
            '蔬菜類',
            '水果類',
            '點心類',
            '飲品類',
            '調味料'
        ]
        
        for cat_name in default_categories:
            now = datetime.now()
            category = FoodCategory(
                name=cat_name,
                active=True,
                created_at=now,
                updated_at=now
            )
            db.session.add(category)
        
        db.session.commit()

# JWT 認證裝飾器
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'error': '缺少認證令牌', 'code': 'NO_TOKEN'}), 401
        
        try:
            data = jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=[app.config['JWT_ALGORITHM']])
        except jwt.InvalidTokenError:
            return jsonify({'error': '無效的認證令牌', 'code': 'INVALID_TOKEN'}), 401
        
        return f(*args, **kwargs)
    
    return decorated

# 登入 API
@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': '請提供帳號和密碼'}), 400
        
        if username == app.config['ADMIN_ACCOUNT'] and password == app.config['ADMIN_PASSWORD']:
            token = jwt.encode(
                {'username': username}, 
                app.config['JWT_SECRET_KEY'], 
                algorithm=app.config['JWT_ALGORITHM']
            )
            
            return jsonify({'token': token, 'message': '登入成功'}), 200
        else:
            return jsonify({'error': '帳號或密碼錯誤'}), 401
    
    except Exception as e:
        return jsonify({'error': f'登入失敗: {str(e)}'}), 500

# 食物類別 API
@app.route('/api/food-categories', methods=['GET'])
@token_required
def get_food_categories():
    try:
        categories = FoodCategory.query.all()
        return jsonify([category.to_dict() for category in categories])
    except Exception as e:
        return jsonify({'error': f'查詢食物類別失敗: {str(e)}'}), 500

@app.route('/api/food-categories', methods=['POST'])
@token_required
def create_food_category():
    try:
        data = request.json
        name = data.get('name')
        
        if not name:
            return jsonify({'error': '類別名稱不能為空'}), 400
        
        now = datetime.now()
        category = FoodCategory(
            name=name,
            active=data.get('active', True),
            created_at=now,
            updated_at=now
        )
        
        db.session.add(category)
        db.session.commit()
        
        return jsonify(category.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'新增食物類別失敗: {str(e)}'}), 500

@app.route('/api/food-categories/<int:category_id>', methods=['PUT'])
@token_required
def update_food_category(category_id):
    try:
        category = FoodCategory.query.get_or_404(category_id)
        data = request.json
        
        category.name = data.get('name', category.name)
        category.active = data.get('active', category.active)
        category.updated_at = datetime.now()
        
        db.session.commit()
        
        return jsonify(category.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新食物類別失敗: {str(e)}'}), 500

@app.route('/api/food-categories/<int:category_id>', methods=['DELETE'])
@token_required
def delete_food_category(category_id):
    try:
        category = FoodCategory.query.get_or_404(category_id)
        
        # 檢查是否有食物使用此類別
        food_count = Food.query.filter_by(category_id=category_id).count()
        if food_count > 0:
            return jsonify({'error': f'此類別下有 {food_count} 個食物，無法刪除'}), 400
        
        db.session.delete(category)
        db.session.commit()
        
        return jsonify({'message': '食物類別刪除成功'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'刪除食物類別失敗: {str(e)}'}), 500

# 食物 API
@app.route('/api/foods', methods=['GET'])
@token_required
def get_foods():
    try:
        category_id = request.args.get('category_id')
        search = request.args.get('search')
        
        query = Food.query
        
        if category_id:
            query = query.filter_by(category_id=category_id)
        
        if search:
            query = query.filter(Food.name.contains(search))
        
        foods = query.all()
        return jsonify([food.to_dict() for food in foods])
    
    except Exception as e:
        return jsonify({'error': f'查詢食物失敗: {str(e)}'}), 500

@app.route('/api/foods', methods=['POST'])
@token_required
def create_food():
    try:
        data = request.json
        name = data.get('name')
        category_ids = data.get('category_ids', [])
        category_id = data.get('category_id')  # Backward compatibility
        
        # Support both new multi-select and old single-select formats
        if not category_ids and category_id:
            category_ids = [category_id]
        
        if not name or not category_ids:
            return jsonify({'error': '食物名稱和類別不能為空'}), 400
        
        now = datetime.now()
        food = Food(
            name=name,
            category_id=category_ids[0] if category_ids else None,  # Keep first category for backward compatibility
            description=data.get('description', ''),
            active=data.get('active', True),
            created_at=now,
            updated_at=now
        )
        
        # Add categories to the many-to-many relationship
        categories = FoodCategory.query.filter(FoodCategory.id.in_(category_ids)).all()
        food.categories = categories
        
        db.session.add(food)
        db.session.commit()
        
        return jsonify(food.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'新增食物失敗: {str(e)}'}), 500

@app.route('/api/foods/<int:food_id>', methods=['PUT'])
@token_required
def update_food(food_id):
    try:
        food = Food.query.get_or_404(food_id)
        data = request.json
        
        food.name = data.get('name', food.name)
        food.description = data.get('description', food.description)
        food.active = data.get('active', food.active)
        food.updated_at = datetime.now()
        
        # Handle category updates
        category_ids = data.get('category_ids', [])
        category_id = data.get('category_id')  # Backward compatibility
        
        # Support both new multi-select and old single-select formats
        if not category_ids and category_id:
            category_ids = [category_id]
        
        if category_ids:
            # Update both single category (backward compatibility) and multiple categories
            food.category_id = category_ids[0]
            categories = FoodCategory.query.filter(FoodCategory.id.in_(category_ids)).all()
            food.categories = categories
        
        db.session.commit()
        
        return jsonify(food.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新食物失敗: {str(e)}'}), 500

@app.route('/api/foods/<int:food_id>', methods=['DELETE'])
@token_required
def delete_food(food_id):
    try:
        food = Food.query.get_or_404(food_id)
        
        # 檢查是否有飲食紀錄使用此食物
        meal_item_count = MealItem.query.filter_by(food_id=food_id).count()
        if meal_item_count > 0:
            return jsonify({'error': f'此食物已被使用於 {meal_item_count} 筆飲食紀錄中，無法刪除'}), 400
        
        db.session.delete(food)
        db.session.commit()
        
        return jsonify({'message': '食物刪除成功'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'刪除食物失敗: {str(e)}'}), 500

# 飲食紀錄 API
@app.route('/api/meal-records', methods=['GET'])
@token_required
def get_meal_records():
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        meal_type = request.args.get('meal_type')
        
        query = MealRecord.query
        
        if start_date:
            query = query.filter(MealRecord.meal_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
        
        if end_date:
            query = query.filter(MealRecord.meal_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
        
        if meal_type:
            query = query.filter_by(meal_type=meal_type)
        
        meal_records = query.order_by(MealRecord.meal_date.desc(), MealRecord.created_at.desc()).all()
        return jsonify([record.to_dict() for record in meal_records])
    
    except Exception as e:
        return jsonify({'error': f'查詢飲食紀錄失敗: {str(e)}'}), 500

@app.route('/api/meal-records', methods=['POST'])
@token_required
def create_meal_record():
    try:
        data = request.json
        meal_date = data.get('meal_date')
        meal_type = data.get('meal_type')
        food_ids = data.get('food_ids', [])
        
        if not meal_date or not meal_type:
            return jsonify({'error': '用餐日期和餐次不能為空'}), 400
        
        now = datetime.now()
        
        meal_record = MealRecord(
            meal_date=datetime.strptime(meal_date, '%Y-%m-%d').date(),
            meal_type=meal_type,
            notes=data.get('notes', ''),
            created_at=now,
            updated_at=now
        )
        
        db.session.add(meal_record)
        db.session.flush()
        
        # 新增飲食項目
        for food_id in food_ids:
            meal_item = MealItem(
                meal_record_id=meal_record.id,
                food_id=food_id,
                created_at=now,
                updated_at=now
            )
            db.session.add(meal_item)
        
        db.session.commit()
        
        return jsonify(meal_record.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'新增飲食紀錄失敗: {str(e)}'}), 500

@app.route('/api/meal-records/<int:record_id>', methods=['PUT'])
@token_required
def update_meal_record(record_id):
    try:
        meal_record = MealRecord.query.get_or_404(record_id)
        data = request.json
        
        if data.get('meal_date'):
            meal_record.meal_date = datetime.strptime(data.get('meal_date'), '%Y-%m-%d').date()
        
        meal_record.meal_type = data.get('meal_type', meal_record.meal_type)
        meal_record.notes = data.get('notes', meal_record.notes)
        meal_record.updated_at = datetime.now()
        
        # 更新飲食項目
        if 'food_ids' in data:
            # 刪除舊的飲食項目
            MealItem.query.filter_by(meal_record_id=record_id).delete()
            
            # 新增新的飲食項目
            now = datetime.now()
            for food_id in data.get('food_ids', []):
                meal_item = MealItem(
                    meal_record_id=record_id,
                    food_id=food_id,
                    created_at=now,
                    updated_at=now
                )
                db.session.add(meal_item)
        
        db.session.commit()
        
        return jsonify(meal_record.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新飲食紀錄失敗: {str(e)}'}), 500

@app.route('/api/meal-records/<int:record_id>', methods=['DELETE'])
@token_required
def delete_meal_record(record_id):
    try:
        meal_record = MealRecord.query.get_or_404(record_id)
        
        db.session.delete(meal_record)
        db.session.commit()
        
        return jsonify({'message': '飲食紀錄刪除成功'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'刪除飲食紀錄失敗: {str(e)}'}), 500

# 統計 API
@app.route('/api/statistics', methods=['GET'])
@token_required
def get_statistics():
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'error': '請提供開始和結束日期'}), 400
        
        query = MealRecord.query.filter(
            MealRecord.meal_date >= datetime.strptime(start_date, '%Y-%m-%d').date(),
            MealRecord.meal_date <= datetime.strptime(end_date, '%Y-%m-%d').date()
        )
        
        meal_records = query.all()
        
        # 統計數據
        total_meals = len(meal_records)
        meal_types_count = {}
        food_frequency = {}
        
        for record in meal_records:
            # 餐次統計
            if record.meal_type in meal_types_count:
                meal_types_count[record.meal_type] += 1
            else:
                meal_types_count[record.meal_type] = 1
            
            # 食物頻率統計
            for item in record.meal_items:
                food_name = item.food.name if item.food else '未知食物'
                if food_name in food_frequency:
                    food_frequency[food_name] += 1
                else:
                    food_frequency[food_name] = 1
        
        # 排序食物頻率
        sorted_foods = sorted(food_frequency.items(), key=lambda x: x[1], reverse=True)
        
        return jsonify({
            'total_meals': total_meals,
            'meal_types_count': meal_types_count,
            'top_foods': sorted_foods[:10]  # 前10名常吃食物
        })
    
    except Exception as e:
        return jsonify({'error': f'統計查詢失敗: {str(e)}'}), 500

# 首頁路由
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    app.run(
        host=os.getenv('FLASK_RUN_HOST', '127.0.0.1'),
        port=int(os.getenv('FLASK_RUN_PORT', 5000)),
        debug=os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    )