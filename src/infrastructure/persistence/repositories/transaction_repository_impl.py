"""
Transaction Repository Implementation
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc
from flask import session

from src.domain.repositories import ITransactionRepository
from src.domain.models import Transaction
from src.domain.value_objects import TransactionType
from src.domain.exceptions import TransactionNotFoundError

from ..sqlalchemy_models import TransactionORM
from ...mappers import TransactionMapper


class TransactionRepositoryImpl(ITransactionRepository):
    """Implementation của ITransactionRepository"""
    
    def __init__(self, session: Session):
        self._session = session
        self._mapper = TransactionMapper
    
    def find_by_id(self, transaction_id: int) -> Optional[Transaction]:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM).filter_by(id=transaction_id)
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        orm = query.first()
        return self._mapper.to_domain(orm) if orm else None
    
    def find_all(self) -> List[Transaction]:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM)
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        orms = query.order_by(desc(TransactionORM.date)).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def find_by_account(self, account_id: int) -> List[Transaction]:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM).filter_by(account_id=account_id)
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        orms = query.order_by(desc(TransactionORM.date)).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def find_by_type(self, transaction_type: TransactionType) -> List[Transaction]:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM).filter_by(type=transaction_type.value)
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        orms = query.order_by(desc(TransactionORM.date)).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def find_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Transaction]:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM).filter(
            TransactionORM.date >= start_date,
            TransactionORM.date <= end_date
        )
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        orms = query.order_by(desc(TransactionORM.date)).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def find_by_category(self, category_id: int) -> List[Transaction]:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM).filter_by(category_id=category_id)
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        orms = query.order_by(desc(TransactionORM.date)).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def find_recent(self, limit: int = 10) -> List[Transaction]:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM)
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        orms = query.order_by(desc(TransactionORM.date)).limit(limit).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def save(self, transaction: Transaction) -> Transaction:
        if transaction.id is None:
            orm = self._mapper.to_orm(transaction)
            uid = session.get('user_id')
            if uid is not None:
                orm.user_id = uid
            self._session.add(orm)
            self._session.flush()
            return self._mapper.to_domain(orm)
        else:
            orm = self._session.query(TransactionORM).filter_by(id=transaction.id).first()
            if orm is None:
                raise TransactionNotFoundError(transaction.id)
            self._mapper.update_orm(transaction, orm)
            self._session.flush()
            return self._mapper.to_domain(orm)
    
    def delete(self, transaction: Transaction) -> None:
        if transaction.id:
            orm = self._session.query(TransactionORM).filter_by(id=transaction.id).first()
            if orm:
                self._session.delete(orm)
                self._session.flush()
    
    def count(self) -> int:
        uid = session.get('user_id')
        query = self._session.query(TransactionORM)
        if uid is not None:
            query = query.filter(TransactionORM.user_id == uid)
        return query.count()



