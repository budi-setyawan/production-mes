from datetime import datetime
from core.exceptions import DomainError
from modules.material.entity import MaterialLot
from modules.production.entity import MaterialUsage, ProductionEvent, ProductionRun
from modules.production.repository import ProductionRunRepository

class ProductionRunService:
    def __init__(self, repo: ProductionRunRepository): self.repo = repo
    def start(self, *, process_code: str, machine_id: int, operator_id: int, work_order_id: int, shift: str = '') -> ProductionRun:
        if not process_code.strip(): raise DomainError('Process code is required.')
        run = ProductionRun(process_code=process_code.strip(), machine_id=machine_id, operator_id=operator_id, work_order_id=work_order_id, shift=shift, status='RUNNING')
        run.events.append(ProductionEvent(event_type='START'))
        return self.repo.add(run)
    def consume_material(self, run_id: int, lot: MaterialLot, used_length: float, payoff_position: str = '') -> MaterialUsage:
        run = self.repo.get(run_id)
        if run is None: raise DomainError('Production run was not found.')
        if run.status not in {'STARTED', 'RUNNING'}: raise DomainError('Material can only be consumed on an active production run.')
        if used_length <= 0 or used_length > lot.remaining_length: raise DomainError('Used length must be positive and available in the material lot.')
        lot.remaining_length -= used_length
        usage = MaterialUsage(payoff_position=payoff_position, used_length=used_length, remaining_length=lot.remaining_length)
        run.material_usages.append(usage)
        usage.material_lot = lot
        run.events.append(ProductionEvent(event_type='MATERIAL_CHANGE', description=f'Consumed {used_length:g}'))
        return usage
    def finish(self, run_id: int, produced_length: float = 0, produced_quantity: int = 0) -> ProductionRun:
        run = self.repo.get(run_id)
        if run is None: raise DomainError('Production run was not found.')
        if run.status == 'FINISHED': raise DomainError('Production run is already finished.')
        run.status, run.end_time = 'FINISHED', datetime.now()
        run.produced_length, run.produced_quantity = produced_length, produced_quantity
        run.events.append(ProductionEvent(event_type='FINISH'))
        return run
