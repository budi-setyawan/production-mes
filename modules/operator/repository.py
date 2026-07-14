from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.operator.entity import Operator


class OperatorRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_code(self, code: str) -> Operator | None:
        return self.session.scalar(select(Operator).where(Operator.operator_code == code))

    def add(self, operator: Operator) -> Operator:
        self.session.add(operator)
        self.session.flush()
        return operator

    def list(self) -> list[Operator]:
        return list(self.session.scalars(select(Operator).order_by(Operator.operator_code)))
