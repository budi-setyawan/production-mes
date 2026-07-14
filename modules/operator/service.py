from core.exceptions import DomainError
from modules.operator.entity import Operator
from modules.operator.repository import OperatorRepository


class OperatorService:
    def __init__(self, repo: OperatorRepository):
        self.repo = repo

    def create(self, *, operator_code: str, operator_name: str, department: str = '', status: str = 'ACTIVE') -> Operator:
        code = operator_code.strip().upper()
        if not code or not operator_name.strip():
            raise DomainError('Operator code and name are required.')
        if self.repo.get_by_code(code):
            raise DomainError(f"Operator code '{code}' already exists.")
        return self.repo.add(Operator(operator_code=code, operator_name=operator_name.strip(), department=department.strip(), status=status))
