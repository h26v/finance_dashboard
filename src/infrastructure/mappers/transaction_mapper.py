"""
Transaction Mapper - Convert Domain Transaction ↔ ORM TransactionORM
"""
from src.domain.models import Transaction
from src.domain.value_objects import Money, TransactionType
from ..persistence.sqlalchemy_models import TransactionORM


class TransactionMapper:
    """Mapper cho Transaction"""
    
    @staticmethod
    def to_domain(orm_transaction: TransactionORM) -> Transaction:
        """Convert ORM → Domain"""
        if orm_transaction is None:
            return None
        
        return Transaction(
            transaction_id=orm_transaction.id,
            transaction_type=TransactionType.from_string(orm_transaction.type),
            amount=Money(orm_transaction.amount),
            date=orm_transaction.date,
            description=orm_transaction.description,
            account_id=orm_transaction.account_id,
            category_id=orm_transaction.category_id,
            created_at=orm_transaction.created_at
        )
    
    @staticmethod
    def to_orm(domain_transaction: Transaction) -> TransactionORM:
        """Convert Domain → ORM"""
        orm_transaction = TransactionORM()
        
        if domain_transaction.id is not None:
            orm_transaction.id = domain_transaction.id
        
        orm_transaction.type = domain_transaction.transaction_type.value
        orm_transaction.amount = domain_transaction.amount.value
        orm_transaction.date = domain_transaction.date
        orm_transaction.description = domain_transaction.description
        orm_transaction.account_id = domain_transaction.account_id
        orm_transaction.category_id = domain_transaction.category_id
        orm_transaction.created_at = domain_transaction.created_at
        
        return orm_transaction
    
    @staticmethod
    def update_orm(domain_transaction: Transaction, orm_transaction: TransactionORM) -> None:
        """Update ORM from Domain"""
        orm_transaction.type = domain_transaction.transaction_type.value
        orm_transaction.amount = domain_transaction.amount.value
        orm_transaction.date = domain_transaction.date
        orm_transaction.description = domain_transaction.description
        orm_transaction.account_id = domain_transaction.account_id
        orm_transaction.category_id = domain_transaction.category_id



