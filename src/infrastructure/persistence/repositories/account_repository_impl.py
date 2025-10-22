"""
Account Repository Implementation với SQLAlchemy
"""
from typing import Optional, List
from flask import session
from sqlalchemy.orm import Session

from src.domain.repositories import IAccountRepository
from src.domain.models import Account
from src.domain.value_objects import AccountType
from src.domain.exceptions import AccountNotFoundError

from ..sqlalchemy_models import AccountORM
from ...mappers import AccountMapper


class AccountRepositoryImpl(IAccountRepository):
    """
    Implementation của IAccountRepository với SQLAlchemy.
    
    Responsibility: Chỉ data access - không có business logic.
    """
    
    def __init__(self, session: Session):
        """
        Khởi tạo repository
        
        Args:
            session: SQLAlchemy session
        """
        self._session = session
        self._mapper = AccountMapper
    
    def find_by_id(self, account_id: int) -> Optional[Account]:
        """Tìm account theo ID"""
        uid = session.get('user_id')
        query = self._session.query(AccountORM).filter_by(id=account_id)
        if uid is not None:
            query = query.filter(AccountORM.user_id == uid)
        orm_account = query.first()
        
        if orm_account is None:
            return None
        
        return self._mapper.to_domain(orm_account)
    
    def find_all(self) -> List[Account]:
        """Lấy tất cả accounts"""
        uid = session.get('user_id')
        query = self._session.query(AccountORM)
        if uid is not None:
            query = query.filter(AccountORM.user_id == uid)
        orm_accounts = query.all()
        return [self._mapper.to_domain(orm) for orm in orm_accounts]
    
    def find_by_type(self, account_type: AccountType) -> List[Account]:
        """Tìm accounts theo loại"""
        uid = session.get('user_id')
        query = self._session.query(AccountORM).filter_by(type=account_type.value)
        if uid is not None:
            query = query.filter(AccountORM.user_id == uid)
        orm_accounts = query.all()
        
        return [self._mapper.to_domain(orm) for orm in orm_accounts]
    
    def save(self, account: Account) -> Account:
        """
        Lưu account (insert hoặc update)
        
        Returns:
            Account với ID đã được set
        """
        if account.id is None:
            # Insert new
            orm_account = self._mapper.to_orm(account)
            uid = session.get('user_id')
            if uid is not None:
                orm_account.user_id = uid
            self._session.add(orm_account)
            self._session.flush()  # Get ID
            
            # Return updated domain object with ID
            return self._mapper.to_domain(orm_account)
        else:
            # Update existing
            orm_account = self._session.query(AccountORM).filter_by(
                id=account.id
            ).first()
            
            if orm_account is None:
                raise AccountNotFoundError(account.id)
            
            self._mapper.update_orm(account, orm_account)
            self._session.flush()
            
            return self._mapper.to_domain(orm_account)
    
    def delete(self, account: Account) -> None:
        """Xóa account"""
        if account.id is None:
            return
        
        orm_account = self._session.query(AccountORM).filter_by(
            id=account.id
        ).first()
        
        if orm_account:
            self._session.delete(orm_account)
            self._session.flush()
    
    def exists(self, account_id: int) -> bool:
        """Kiểm tra account có tồn tại không"""
        uid = session.get('user_id')
        query = self._session.query(AccountORM).filter_by(id=account_id)
        if uid is not None:
            query = query.filter(AccountORM.user_id == uid)
        count = query.count()
        return count > 0
    
    def count(self) -> int:
        """Đếm số lượng accounts"""
        uid = session.get('user_id')
        query = self._session.query(AccountORM)
        if uid is not None:
            query = query.filter(AccountORM.user_id == uid)
        return query.count()

