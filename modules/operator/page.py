from nicegui import ui

from core.exceptions import DomainError
from database import SessionLocal
from modules.operator.repository import OperatorRepository
from modules.operator.service import OperatorService
from ui.layouts.main_layout import page_heading


OPERATOR_COLUMNS = [
    {'name': 'operator_code', 'label': 'Code', 'field': 'operator_code', 'sortable': True},
    {'name': 'operator_name', 'label': 'Name', 'field': 'operator_name', 'sortable': True},
    {'name': 'department', 'label': 'Department', 'field': 'department'},
    {'name': 'status', 'label': 'Status', 'field': 'status'},
]


def page() -> None:
    page_heading('Master data', 'Operator registry', 'Maintain the operators that can be assigned to and traced through production runs.')
    table = ui.table(columns=OPERATOR_COLUMNS, rows=[], row_key='id').classes('w-full')

    def refresh() -> None:
        with SessionLocal() as session:
            operators = OperatorService(OperatorRepository(session)).repo.list()
            table.rows = [
                {'id': o.id, 'operator_code': o.operator_code, 'operator_name': o.operator_name,
                 'department': o.department or '—', 'status': o.status}
                for o in operators
            ]
        table.update()

    with ui.row().classes('w-full gap-6 mt-7 items-start'):
        with ui.card().classes('section-card w-96 shrink-0 p-5'):
            ui.label('Register operator').classes('text-base font-bold')
            ui.label('Active operators become available in Production Runs.').classes('text-sm text-slate-500 mb-2')
            code = ui.input('Operator code').classes('w-full')
            name = ui.input('Operator name').classes('w-full')
            department = ui.input('Department').classes('w-full')
            status = ui.select(['ACTIVE', 'INACTIVE'], value='ACTIVE', label='Status').classes('w-full')

            def save() -> None:
                with SessionLocal() as session:
                    try:
                        OperatorService(OperatorRepository(session)).create(
                            operator_code=code.value or '', operator_name=name.value or '',
                            department=department.value or '', status=status.value or 'ACTIVE',
                        )
                        session.commit()
                    except DomainError as error:
                        session.rollback()
                        ui.notify(str(error), type='negative')
                        return
                ui.notify('Operator saved', type='positive')
                refresh()

            ui.button('Save operator', icon='save', on_click=save).classes('w-full mt-3')
        with ui.card().classes('section-card table-card grow p-5'):
            with ui.row().classes('w-full items-center justify-between mb-3'):
                ui.label('Registered operators').classes('text-base font-bold')
                ui.button('Refresh', icon='refresh', on_click=refresh).props('flat dense')
            table
    refresh()
