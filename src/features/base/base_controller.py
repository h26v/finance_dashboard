"""
Base Controller - Abstract base class cho tất cả controllers
"""
from abc import ABC, abstractmethod
from flask import flash, redirect, url_for


class BaseController(ABC):
    """
    Abstract base class cho tất cả controllers
    Cung cấp các phương thức chung như validation, flash messages, redirects
    """
    
    def flash_success(self, message):
        """Hiển thị thông báo thành công"""
        flash(message, 'success')
    
    def flash_error(self, message):
        """Hiển thị thông báo lỗi"""
        flash(message, 'error')
    
    def flash_warning(self, message):
        """Hiển thị thông báo cảnh báo"""
        flash(message, 'warning')
    
    def flash_info(self, message):
        """Hiển thị thông báo thông tin"""
        flash(message, 'info')
    
    def redirect_to(self, endpoint, **kwargs):
        """Redirect đến endpoint khác"""
        return redirect(url_for(endpoint, **kwargs))
    
    def handle_errors(self, errors):
        """Xử lý và hiển thị danh sách lỗi"""
        for error in errors:
            self.flash_error(error)
    
    @abstractmethod
    def index(self):
        """Phương thức hiển thị danh sách - bắt buộc implement"""
        pass
    
    @abstractmethod
    def create(self):
        """Phương thức tạo mới - bắt buộc implement"""
        pass
