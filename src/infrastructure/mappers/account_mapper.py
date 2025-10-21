"""
Account Mapper - Convert Domain Account ↔ ORM AccountORM
"""
from typing import Optional
from src.domain.models import Account
from src.domain.value_objects import Money, AccountType
from ..persistence.sqlalchemy_models import AccountORM


class AccountMapper:
    """
    Mapper để convert giữa Account (Domain) và AccountORM (Infrastructure).
    
    Đây là pattern Data Mapper - tách biệt domain khỏi persistence.
    """
    
    @staticmethod
    def to_domain(orm_account: AccountORM) -> Account:
        """
        Convert ORM model → Domain model
        
        Args:
            orm_account: AccountORM instance
            
        Returns:
            Account domain model
        """
        if orm_account is None:
            return None
        
        return Account(
            account_id=orm_account.id,
            name=orm_account.name,
            account_type=AccountType.from_string(orm_account.type),
            balance=Money(orm_account.balance),
            created_at=orm_account.created_at
        )
    
    @staticmethod
    def to_orm(domain_account: Account) -> AccountORM:
        """
        Convert Domain model → ORM model
        
        Args:
            domain_account: Account domain model
            
        Returns:
            AccountORM instance
        """
        orm_account = AccountORM()
        
        # Copy data
        if domain_account.id is not None:
            orm_account.id = domain_account.id
        
        orm_account.name = domain_account.name
        orm_account.type = domain_account.account_type.value
        orm_account.balance = domain_account.balance.value
        orm_account.created_at = domain_account.created_at
        
        return orm_account
    
    @staticmethod
    def update_orm(domain_account: Account, orm_account: AccountORM) -> None:
        """
        Update ORM model từ Domain model (cho update operations)
        
        Args:
            domain_account: Account domain model (source)
            orm_account: AccountORM (target)
        """
        orm_account.name = domain_account.name
        orm_account.type = domain_account.account_type.value
        orm_account.balance = domain_account.balance.value
        # ID và created_at không update

