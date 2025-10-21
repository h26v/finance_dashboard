"""
Category Repository Implementation
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from src.domain.repositories import ICategoryRepository
from src.domain.models import Category
from src.domain.value_objects import TransactionType
from src.domain.exceptions import TransactionNotFoundError

from ..sqlalchemy_models import CategoryORM
from ...mappers import CategoryMapper


class CategoryRepositoryImpl(ICategoryRepository):
    """Implementation của ICategoryRepository"""
    
    def __init__(self, session: Session):
        self._session = session
        self._mapper = CategoryMapper
    
    def find_by_id(self, category_id: int) -> Optional[Category]:
        orm = self._session.query(CategoryORM).filter_by(id=category_id).first()
        return self._mapper.to_domain(orm) if orm else None
    
    def find_all(self) -> List[Category]:
        orms = self._session.query(CategoryORM).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def find_by_name(self, name: str) -> Optional[Category]:
        orm = self._session.query(CategoryORM).filter_by(name=name).first()
        return self._mapper.to_domain(orm) if orm else None
    
    def find_by_type(self, transaction_type: TransactionType) -> List[Category]:
        orms = self._session.query(CategoryORM).filter_by(
            type=transaction_type.value
        ).all()
        return [self._mapper.to_domain(orm) for orm in orms]
    
    def save(self, category: Category) -> Category:
        if category.id is None:
            orm = self._mapper.to_orm(category)
            self._session.add(orm)
            self._session.flush()
            return self._mapper.to_domain(orm)
        else:
            orm = self._session.query(CategoryORM).filter_by(id=category.id).first()
            if orm is None:
                raise TransactionNotFoundError(category.id)
            self._mapper.update_orm(category, orm)
            self._session.flush()
            return self._mapper.to_domain(orm)
    
    def delete(self, category: Category) -> None:
        if category.id:
            orm = self._session.query(CategoryORM).filter_by(id=category.id).first()
            if orm:
                self._session.delete(orm)
                self._session.flush()
    
    def exists(self, category_id: int) -> bool:
        return self._session.query(CategoryORM).filter_by(id=category_id).count() > 0
    
    def exists_by_name(self, name: str) -> bool:
        return self._session.query(CategoryORM).filter_by(name=name).count() > 0

