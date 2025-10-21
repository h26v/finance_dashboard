# 🏗️ Finance Dashboard - Clean Architecture with DDD

## 📐 Kiến Trúc Tổng Quan

```
┌─────────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Routes     │→ │ Controllers  │→ │  Templates   │          │
│  │  (Flask BP)  │  │ (HTTP Layer) │  │  (Jinja2)    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                            ↓DTO/Request
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                             │
│  ┌───────────────────────────────────────────────────┐          │
│  │          Application Services (Use Cases)         │          │
│  │  - AccountApplicationService                      │          │
│  │  - TransactionApplicationService                  │          │
│  │  - LoanApplicationService                         │          │
│  │  Role: Orchestration, Transaction Management      │          │
│  └───────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                            ↓Domain Objects
┌─────────────────────────────────────────────────────────────────┐
│                      DOMAIN LAYER (Core)                         │
│  ┌──────────────────────────────────────────────────┐           │
│  │              Domain Models (Entities)            │           │
│  │  ┌──────────┐ ┌───────────┐ ┌────────────┐     │           │
│  │  │ Account  │ │Transaction│ │   Loan     │     │           │
│  │  │ +balance │ │ +amount   │ │ +calculate │     │           │
│  │  │ +deposit │ │ +validate │ │ +pay       │     │           │
│  │  │ +withdraw│ │ +apply    │ │ +status    │     │           │
│  │  │ +transfer│ │           │ │            │     │           │
│  │  └──────────┘ └───────────┘ └────────────┘     │           │
│  └──────────────────────────────────────────────────┘           │
│                                                                  │
│  ┌──────────────────────────────────────────────────┐           │
│  │         Value Objects (Immutable)                │           │
│  │  ┌─────────┐ ┌────────┐ ┌──────────────┐       │           │
│  │  │  Money  │ │Interest│ │ AccountType  │       │           │
│  │  │ +amount │ │ +rate  │ │ (Enum)       │       │           │
│  │  │ +valid? │ │ +valid?│ │              │       │           │
│  │  └─────────┘ └────────┘ └──────────────┘       │           │
│  └──────────────────────────────────────────────────┘           │
│                                                                  │
│  ┌──────────────────────────────────────────────────┐           │
│  │            Domain Services                       │           │
│  │  - TransferDomainService                         │           │
│  │  - InterestCalculator                            │           │
│  │  Role: Complex business logic across entities    │           │
│  └──────────────────────────────────────────────────┘           │
│                                                                  │
│  ┌──────────────────────────────────────────────────┐           │
│  │         Repository Interfaces                    │           │
│  │  - IAccountRepository                            │           │
│  │  - ITransactionRepository                        │           │
│  │  - ILoanRepository                               │           │
│  └──────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                            ↓Implementation
┌─────────────────────────────────────────────────────────────────┐
│                   INFRASTRUCTURE LAYER                           │
│  ┌──────────────────────────────────────────────────┐           │
│  │      Repository Implementations                  │           │
│  │  - SQLAlchemyAccountRepository                   │           │
│  │  - SQLAlchemyTransactionRepository               │           │
│  │  - SQLAlchemyLoanRepository                      │           │
│  └──────────────────────────────────────────────────┘           │
│                                                                  │
│  ┌──────────────────────────────────────────────────┐           │
│  │            Unit of Work                          │           │
│  │  - SQLAlchemyUnitOfWork                          │           │
│  │  Role: Transaction boundaries, commit/rollback   │           │
│  └──────────────────────────────────────────────────┘           │
│                                                                  │
│  ┌──────────────────────────────────────────────────┐           │
│  │         Dependency Injection                     │           │
│  │  - ServiceContainer                              │           │
│  │  - Dependency registration and resolution        │           │
│  └──────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

## 🎯 Dependency Rule

**Quy tắc quan trọng nhất:**
```
Infrastructure → Domain ← Application ← Presentation
     ↓                                        ↓
   [DB, Framework]              [HTTP, Templates, Routes]
```

- **Domain Layer**: Không depend vào bất kỳ layer nào (Pure Python)
- **Application Layer**: Chỉ depend vào Domain
- **Infrastructure**: Implement interfaces từ Domain
- **Presentation**: Depend vào Application và Domain

## 📁 Cấu Trúc Thư Mục Mới

```
finance_dashboard/
├── src/
│   ├── domain/                    # DOMAIN LAYER (Core Business)
│   │   ├── models/                # Entities (Rich Models)
│   │   │   ├── __init__.py
│   │   │   ├── account.py         # Account Entity với business logic
│   │   │   ├── transaction.py     # Transaction Entity
│   │   │   ├── loan.py           # Loan Entity
│   │   │   └── category.py       # Category Entity
│   │   │
│   │   ├── value_objects/         # Immutable Value Objects
│   │   │   ├── __init__.py
│   │   │   ├── money.py          # Money VO
│   │   │   ├── interest_rate.py  # InterestRate VO
│   │   │   └── account_type.py   # AccountType Enum
│   │   │
│   │   ├── repositories/          # Repository Interfaces (ABC)
│   │   │   ├── __init__.py
│   │   │   ├── account_repository.py
│   │   │   ├── transaction_repository.py
│   │   │   └── loan_repository.py
│   │   │
│   │   ├── services/              # Domain Services
│   │   │   ├── __init__.py
│   │   │   ├── transfer_service.py    # Complex transfer logic
│   │   │   └── interest_calculator.py # Interest calculations
│   │   │
│   │   └── exceptions.py          # Domain Exceptions
│   │
│   ├── application/               # APPLICATION LAYER
│   │   ├── services/              # Application Services (Use Cases)
│   │   │   ├── __init__.py
│   │   │   ├── account_service.py
│   │   │   ├── transaction_service.py
│   │   │   ├── loan_service.py
│   │   │   └── dashboard_service.py
│   │   │
│   │   ├── dto/                   # Data Transfer Objects
│   │   │   ├── __init__.py
│   │   │   ├── account_dto.py
│   │   │   └── transaction_dto.py
│   │   │
│   │   └── interfaces/            # Application Interfaces
│   │       └── unit_of_work.py    # UoW Interface
│   │
│   ├── infrastructure/            # INFRASTRUCTURE LAYER
│   │   ├── persistence/           # Database Implementation
│   │   │   ├── __init__.py
│   │   │   ├── sqlalchemy_models.py    # ORM Models (separate from Domain)
│   │   │   ├── repositories/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── account_repository_impl.py
│   │   │   │   ├── transaction_repository_impl.py
│   │   │   │   └── loan_repository_impl.py
│   │   │   │
│   │   │   └── unit_of_work.py    # SQLAlchemy UoW Implementation
│   │   │
│   │   ├── mappers/               # Domain ↔ ORM Mappers
│   │   │   ├── __init__.py
│   │   │   ├── account_mapper.py
│   │   │   └── transaction_mapper.py
│   │   │
│   │   └── di/                    # Dependency Injection
│   │       ├── __init__.py
│   │       └── container.py       # Service Container
│   │
│   └── presentation/              # PRESENTATION LAYER
│       ├── web/                   # Flask Web Interface
│       │   ├── controllers/
│       │   │   ├── __init__.py
│       │   │   ├── account_controller.py
│       │   │   ├── transaction_controller.py
│       │   │   └── dashboard_controller.py
│       │   │
│       │   ├── routes/
│       │   │   ├── __init__.py
│       │   │   ├── account_routes.py
│       │   │   └── transaction_routes.py
│       │   │
│       │   └── forms/             # Flask Forms (validation)
│       │       ├── __init__.py
│       │       └── account_forms.py
│       │
│       └── cli/                   # CLI Commands (optional)
│
├── templates/                     # Jinja2 Templates
├── static/                        # CSS, JS, Images
├── tests/                         # Tests
│   ├── unit/                      # Unit tests (Domain)
│   ├── integration/               # Integration tests
│   └── e2e/                       # End-to-end tests
│
├── app.py                         # Application Factory
├── config.py                      # Configuration
└── requirements.txt
```

## 🔑 Các Thay Đổi Chính

### 1. **Rich Domain Models** (Thay vì Anemic Models)
```python
# TRƯỚC (Anemic):
class Account(db.Model):
    balance = db.Column(db.Float)

# SAU (Rich):
class Account:
    def __init__(self, account_id, name, account_type, balance):
        self._id = account_id
        self._name = name
        self._type = account_type
        self._balance = Money(balance)  # Value Object
    
    def deposit(self, amount: Money):
        """Business logic trong model"""
        if amount.is_negative():
            raise InvalidAmountError()
        self._balance = self._balance.add(amount)
    
    def withdraw(self, amount: Money):
        if amount.is_negative():
            raise InvalidAmountError()
        if self._balance.is_less_than(amount):
            raise InsufficientFundsError()
        self._balance = self._balance.subtract(amount)
    
    @property
    def balance(self) -> Money:
        return self._balance
```

### 2. **Repository Pattern** (Thay vì Service với CRUD)
```python
# Interface (trong domain/repositories/)
class IAccountRepository(ABC):
    @abstractmethod
    def find_by_id(self, account_id: int) -> Optional[Account]:
        pass
    
    @abstractmethod
    def save(self, account: Account) -> None:
        pass
    
    @abstractmethod
    def delete(self, account: Account) -> None:
        pass

# Implementation (trong infrastructure/persistence/)
class SQLAlchemyAccountRepository(IAccountRepository):
    def __init__(self, session):
        self._session = session
    
    def find_by_id(self, account_id: int) -> Optional[Account]:
        orm_account = self._session.query(AccountORM).get(account_id)
        if orm_account:
            return AccountMapper.to_domain(orm_account)
        return None
```

### 3. **Application Services** (Chỉ Orchestration)
```python
class AccountApplicationService:
    def __init__(self, 
                 account_repo: IAccountRepository,
                 uow: IUnitOfWork):
        self._account_repo = account_repo
        self._uow = uow
    
    def create_account(self, name: str, account_type: str, initial_balance: float):
        """Use case: Tạo tài khoản"""
        with self._uow:
            # Tạo domain object
            account = Account.create(name, account_type, initial_balance)
            
            # Lưu thông qua repository
            self._account_repo.save(account)
            
            # Commit transaction
            self._uow.commit()
        
        return account.id
```

### 4. **Unit of Work Pattern** (Transaction Management)
```python
class IUnitOfWork(ABC):
    @abstractmethod
    def __enter__(self):
        pass
    
    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
    
    @abstractmethod
    def commit(self):
        pass
    
    @abstractmethod
    def rollback(self):
        pass
```

### 5. **Dependency Injection Container**
```python
class ServiceContainer:
    def __init__(self, db_session):
        self._session = db_session
        self._services = {}
    
    def register_repositories(self):
        self._services['account_repo'] = SQLAlchemyAccountRepository(self._session)
        self._services['transaction_repo'] = SQLAlchemyTransactionRepository(self._session)
    
    def register_application_services(self):
        self._services['account_service'] = AccountApplicationService(
            self._services['account_repo'],
            SQLAlchemyUnitOfWork(self._session)
        )
    
    def get(self, service_name: str):
        return self._services[service_name]
```

## 🎨 Design Patterns Sử Dụng

1. **Repository Pattern**: Trừu tượng hóa data access
2. **Unit of Work Pattern**: Quản lý transactions
3. **Dependency Injection**: Loose coupling
4. **Factory Pattern**: Tạo domain objects
5. **Value Object Pattern**: Immutable business values
6. **Domain Events**: Decoupling business logic
7. **Specification Pattern**: Complex queries
8. **Mapper Pattern**: Domain ↔ ORM conversion

## ✅ Benefits

1. **Testability**: Có thể test từng layer độc lập
2. **Maintainability**: Separation of concerns rõ ràng
3. **Scalability**: Dễ thêm features mới
4. **Business Logic Centralized**: Tất cả ở Domain Layer
5. **Framework Independence**: Domain không depend Flask/SQLAlchemy
6. **Database Independence**: Có thể đổi DB dễ dàng

## 🚀 Migration Path

1. ✅ Tạo cấu trúc thư mục mới
2. ✅ Implement Domain Models (Rich)
3. ✅ Implement Value Objects
4. ✅ Create Repository Interfaces
5. ✅ Implement Repositories
6. ✅ Implement Unit of Work
7. ✅ Create Application Services
8. ✅ Refactor Controllers
9. ✅ Setup Dependency Injection
10. ✅ Update Routes

