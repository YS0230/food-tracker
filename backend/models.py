from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# Association table for many-to-many relationship between Food and FoodCategory
food_categories = db.Table('food_food_categories',
    db.Column('food_id', db.Integer, db.ForeignKey('foods.id'), primary_key=True),
    db.Column('category_id', db.Integer, db.ForeignKey('food_categories.id'), primary_key=True)
)

class FoodCategory(db.Model):
    __tablename__ = 'food_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False)
    
    foods = db.relationship('Food', secondary=food_categories, back_populates='categories', lazy=True)
    single_category_foods = db.relationship('Food', backref='category', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Food(db.Model):
    __tablename__ = 'foods'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('food_categories.id'), nullable=True)  # Keep for backward compatibility
    description = db.Column(db.Text)
    active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False)
    
    categories = db.relationship('FoodCategory', secondary=food_categories, back_populates='foods', lazy=True)
    meal_items = db.relationship('MealItem', backref='food', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category_id': self.category_id,  # Keep for backward compatibility
            'category_ids': [cat.id for cat in self.categories],
            'category_name': self.category.name if self.category else None,
            'categories': [{'id': cat.id, 'name': cat.name} for cat in self.categories],
            'description': self.description,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class MealRecord(db.Model):
    __tablename__ = 'meal_records'
    
    id = db.Column(db.Integer, primary_key=True)
    meal_date = db.Column(db.Date, nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False)
    
    meal_items = db.relationship('MealItem', backref='meal_record', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'meal_date': self.meal_date.isoformat() if self.meal_date else None,
            'meal_type': self.meal_type,
            'notes': self.notes,
            'meal_items': [item.to_dict() for item in self.meal_items],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class MealItem(db.Model):
    __tablename__ = 'meal_items'
    
    id = db.Column(db.Integer, primary_key=True)
    meal_record_id = db.Column(db.Integer, db.ForeignKey('meal_records.id'), nullable=False)
    food_id = db.Column(db.Integer, db.ForeignKey('foods.id'), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'meal_record_id': self.meal_record_id,
            'food_id': self.food_id,
            'food_name': self.food.name if self.food else None,
            'food_category': self.food.category.name if self.food and self.food.category else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }