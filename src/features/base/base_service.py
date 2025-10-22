"""
Base Service - Abstract base class cho tất cả services
"""
from abc import ABC, abstractmethod
from src.models import db
from flask import session
from werkzeug.exceptions import NotFound


class BaseService(ABC):
    """
    Abstract base class cho tất cả services
    Cung cấp các phương thức CRUD cơ bản
    """
    
    model = None  # Subclass phải định nghĩa model class
    
    @classmethod
    def get_all(cls):
        """Lấy tất cả records"""
        if cls.model is None:
            raise NotImplementedError("Subclass must define 'model' attribute")
        query = cls.model.query
        # Nếu bảng có cột user_id thì lọc theo người dùng hiện tại
        if hasattr(cls.model, 'user_id'):
            uid = session.get('user_id')
            if uid is not None:
                query = query.filter(cls.model.user_id == uid)
            else:
                # Chưa đăng nhập → trả rỗng để tránh lộ dữ liệu
                return []
        return query.all()
    
    @classmethod
    def get_by_id(cls, id):
        """Lấy record theo ID"""
        if cls.model is None:
            raise NotImplementedError("Subclass must define 'model' attribute")
        query = cls.model.query.filter_by(id=id)
        if hasattr(cls.model, 'user_id'):
            uid = session.get('user_id')
            if uid is not None:
                query = query.filter(cls.model.user_id == uid)
            else:
                raise NotFound()
        instance = query.first()
        if not instance:
            raise NotFound()
        return instance
    
    @classmethod
    def create(cls, **kwargs):
        """Tạo record mới"""
        if cls.model is None:
            raise NotImplementedError("Subclass must define 'model' attribute")
        
        # Gán user_id nếu model hỗ trợ
        if hasattr(cls.model, 'user_id'):
            uid = session.get('user_id')
            if uid is not None:
                kwargs.setdefault('user_id', uid)
        instance = cls.model(**kwargs)
        db.session.add(instance)
        db.session.commit()
        return instance
    
    @classmethod
    def update(cls, id, **kwargs):
        """Cập nhật record"""
        instance = cls.get_by_id(id)
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        db.session.commit()
        return instance
    
    @classmethod
    def delete(cls, id):
        """Xóa record"""
        instance = cls.get_by_id(id)
        db.session.delete(instance)
        db.session.commit()
        return True
    
    @classmethod
    def commit(cls):
        """Commit changes to database"""
        db.session.commit()
    
    @classmethod
    def rollback(cls):
        """Rollback changes"""
        db.session.rollback()


class BaseValidator(ABC):
    """
    Abstract base class cho tất cả validators
    """
    
    @staticmethod
    @abstractmethod
    def validate(**kwargs):
        """Phương thức validate - bắt buộc implement"""
        pass
    
    @staticmethod
    def is_empty(value):
        """Kiểm tra giá trị rỗng"""
        return value is None or (isinstance(value, str) and len(value.strip()) == 0)
    
    @staticmethod
    def is_positive(value):
        """Kiểm tra số dương"""
        try:
            return float(value) > 0
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def is_non_negative(value):
        """Kiểm tra số không âm"""
        try:
            return float(value) >= 0
        except (ValueError, TypeError):
            return False
