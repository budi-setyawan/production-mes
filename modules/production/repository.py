from sqlalchemy import select
from sqlalchemy.orm import Session
from modules.production.entity import ProductionRun

class ProductionRunRepository:
    def __init__(self, session: Session): self.session = session
    def add(self, run: ProductionRun) -> ProductionRun:
        self.session.add(run); self.session.flush(); return run
    def get(self, run_id: int) -> ProductionRun | None: return self.session.get(ProductionRun, run_id)
    def list(self) -> list[ProductionRun]:
        return list(self.session.scalars(select(ProductionRun).order_by(ProductionRun.start_time.desc())))
