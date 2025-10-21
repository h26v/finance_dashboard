"""
Category Mapper - Convert Domain Category ↔ ORM CategoryORM
"""
from src.domain.models import Category
from src.domain.value_objects import TransactionType
from ..persistence.sqlalchemy_models import CategoryORM


class CategoryMapper:
    """Mapper cho Category"""
    
    @staticmethod
    def to_domain(orm_category: CategoryORM) -> Category:
        """Convert ORM → Domain"""
        if orm_category is None:
            return None
        
        return Category(
            category_id=orm_category.id,
            name=orm_category.name,
            transaction_type=TransactionType.from_string(orm_category.type)
        )
    
    @staticmethod
    def to_orm(domain_category: Category) -> CategoryORM:
        """Convert Domain → ORM"""
        orm_category = CategoryORM()
        
        if domain_category.id is not None:
            orm_category.id = domain_category.id
        
        orm_category.name = domain_category.name
        orm_category.type = domain_category.transaction_type.value
        
        return orm_category
    
    @staticmethod
    def update_orm(domain_category: Category, orm_category: CategoryORM) -> None:
        """Update ORM from Domain"""
        orm_category.name = domain_category.name
        orm_category.type = domain_category.transaction_type.value

