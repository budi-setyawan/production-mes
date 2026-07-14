from sqlalchemy.exc import IntegrityError

from core.exceptions import DomainError
from modules.machine.entity import Machine
from modules.machine.repository import MachineRepository


class MachineService:
    def __init__(self, repo: MachineRepository):
        self.repo = repo

    def create(self, *, machine_code: str, machine_name: str, **values: str) -> Machine:
        code = machine_code.strip().upper()
        if not code or not machine_name.strip():
            raise DomainError("Machine code and name are required.")
        if self.repo.get_by_code(code):
            raise DomainError(f"Machine code '{code}' already exists.")
        return self.repo.add(Machine(machine_code=code, machine_name=machine_name.strip(), **values))

    def update(self, machine_id: int, **values: str) -> Machine:
        machine = self.repo.get(machine_id)
        if machine is None:
            raise DomainError("Machine was not found.")
        for name, value in values.items():
            if hasattr(machine, name):
                setattr(machine, name, value.strip() if isinstance(value, str) else value)
        return machine

    def delete(self, machine_id: int) -> None:
        machine = self.repo.get(machine_id)
        if machine is None:
            raise DomainError("Machine was not found.")
        self.repo.delete(machine)
