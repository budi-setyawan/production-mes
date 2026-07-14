from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.machine.entity import Machine


class MachineRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, machine: Machine) -> Machine:
        self.session.add(machine)
        self.session.flush()
        return machine

    def get(self, machine_id: int) -> Machine | None:
        return self.session.get(Machine, machine_id)

    def get_by_code(self, machine_code: str) -> Machine | None:
        return self.session.scalar(select(Machine).where(Machine.machine_code == machine_code))

    def list(self) -> list[Machine]:
        return list(self.session.scalars(select(Machine).order_by(Machine.machine_code)))

    def delete(self, machine: Machine) -> None:
        self.session.delete(machine)
