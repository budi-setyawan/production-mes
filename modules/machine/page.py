from nicegui import ui
from core.exceptions import DomainError
from database import SessionLocal
from modules.machine.form import machine_form
from modules.machine.repository import MachineRepository
from modules.machine.service import MachineService
from modules.machine.table import machine_table
from ui.layouts.main_layout import page_heading

def page() -> None:
    page_heading('Master data', 'Machine registry', 'Maintain the equipment available for production routing, parameters, and execution history.')
    table = machine_table()
    def refresh() -> None:
        with SessionLocal() as session:
            machines = MachineService(MachineRepository(session)).repo.list()
            table.rows = [{'id': m.id, 'machine_code': m.machine_code, 'machine_name': m.machine_name,
                           'machine_type': m.machine_type, 'status': m.status, 'location': m.location}
                          for m in machines]
        table.update()
    def save(values: dict[str, str]) -> None:
        with SessionLocal() as session:
            try:
                MachineService(MachineRepository(session)).create(**values)
                session.commit()
            except DomainError as error:
                session.rollback()
                ui.notify(str(error), type='negative')
                return
        ui.notify('Machine saved', type='positive')
        refresh()
    with ui.row().classes('w-full gap-6 mt-7 items-start'):
        with ui.column().classes('w-96 shrink-0'):
            machine_form(save)
        with ui.card().classes('section-card table-card grow p-5'):
            with ui.row().classes('w-full items-center justify-between mb-3'):
                with ui.column().classes('gap-0'):
                    ui.label('Registered machines').classes('text-base font-bold')
                    ui.label('Status and location of production equipment').classes('text-sm text-slate-500')
                ui.button('Refresh', icon='refresh', on_click=refresh).props('flat dense')
            table
    refresh()
