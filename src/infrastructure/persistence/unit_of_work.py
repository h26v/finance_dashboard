"""
Unit of Work Pattern Implementation với SQLAlchemy
"""
from typing import Optional
from sqlalchemy.orm import Session


class UnitOfWork:
    """
    Unit of Work Pattern để quản lý database transactions.
    
    Đảm bảo:
    - Tất cả changes được commit cùng nhau (atomicity)
    - Rollback nếu có lỗi
    - Transaction boundaries rõ ràng
    """
    
    def __init__(self, session: Session):
        """
        Khởi tạo UnitOfWork
        
        Args:
            session: SQLAlchemy session
        """
        self._session = session
        self._is_active = False
    
    def __enter__(self):
        """Context manager entry"""
        self._is_active = True
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit với auto rollback on error"""
        try:
            if exc_type is not None:
                # Có exception, rollback
                self.rollback()
            else:
                # Không có exception, commit
                self.commit()
        except Exception:
            self.rollback()
            raise
        finally:
            self._is_active = False
    
    def commit(self) -> None:
        """
        Commit tất cả changes vào database.
        
        Raises:
            Exception: Nếu commit fails
        """
        if not self._is_active:
            raise RuntimeError("UnitOfWork is not active. Use with context manager.")
        
        self._session.commit()
    
    def rollback(self) -> None:
        """Rollback tất cả changes"""
        self._session.rollback()
    
    def flush(self) -> None:
        """Flush changes nhưng chưa commit"""
        self._session.flush()
    
    @property
    def session(self) -> Session:
        """Trả về session (để repositories sử dụng)"""
        return self._session


class UnitOfWorkFactory:
    """
    Factory để tạo UnitOfWork instances.
    
    Giúp decouple việc tạo UnitOfWork khỏi implementation.
    """
    
    def __init__(self, session_factory):
        """
        Args:
            session_factory: Callable trả về SQLAlchemy session
        """
        self._session_factory = session_factory
    
    def create(self) -> UnitOfWork:
        """
        Tạo UnitOfWork mới.
        
        Returns:
            UnitOfWork instance
        """
        session = self._session_factory()
        return UnitOfWork(session)

