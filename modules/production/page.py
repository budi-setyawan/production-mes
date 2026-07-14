"""Database-backed Production Run workspace."""

from collections.abc import Callable

from nicegui import ui
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from core.exceptions import DomainError
from database import SessionLocal
from modules.machine.entity import Machine
from modules.operator.entity import Operator
from modules.production.entity import ProductionRun
from modules.production.repository import ProductionRunRepository
from modules.production.service import ProductionRunService
from modules.work_order.entity import WorkOrder
from ui.layouts.main_layout import page_heading


RUN_COLUMNS = [
    {'name': 'process_code', 'label': 'Process', 'field': 'process_code', 'sortable': True},
    {'name': 'work_order', 'label': 'Work order', 'field': 'work_order', 'sortable': True},
    {'name': 'machine', 'label': 'Machine', 'field': 'machine'},
    {'name': 'operator', 'label': 'Operator', 'field': 'operator'},
    {'name': 'shift', 'label': 'Shift', 'field': 'shift'},
    {'name': 'status', 'label': 'Status', 'field': 'status'},
    {'name': 'started', 'label': 'Started', 'field': 'started', 'sortable': True},
]


def _reference_options() -> tuple[dict[int, str], dict[int, str], dict[int, str]]:
    with SessionLocal() as session:
        machines = {m.id: f'{m.machine_code} — {m.machine_name}' for m in session.scalars(select(Machine).where(Machine.status == 'ACTIVE').order_by(Machine.machine_code))}
        operators = {o.id: f'{o.operator_code} — {o.operator_name}' for o in session.scalars(select(Operator).where(Operator.status == 'ACTIVE').order_by(Operator.operator_code))}
        orders = {w.id: w.work_order_number for w in session.scalars(select(WorkOrder).where(WorkOrder.status.in_(['PLANNED', 'RELEASED', 'IN_PROGRESS'])).order_by(WorkOrder.due_date))}
    return machines, operators, orders


def _run_rows() -> list[dict[str, str | int]]:
    with SessionLocal() as session:
        statement = select(ProductionRun).options(
            joinedload(ProductionRun.machine), joinedload(ProductionRun.operator), joinedload(ProductionRun.work_order)
        ).order_by(ProductionRun.start_time.desc())
        runs = session.scalars(statement).unique().all()
        return [
            {
                'id': run.id,
                'process_code': run.process_code,
                'work_order': run.work_order.work_order_number,
                'machine': run.machine.machine_code,
                'operator': run.operator.operator_name,
                'shift': run.shift or '—',
                'status': run.status,
                'started': run.start_time.strftime('%Y-%m-%d %H:%M'),
            }
            for run in runs
        ]


def page() -> None:
    page_heading('Execution', 'Production runs', 'Create and track real shop-floor execution records stored in the MES database.')
    machine_options, operator_options, work_order_options = _reference_options()
    table = ui.table(columns=RUN_COLUMNS, rows=[], row_key='id').classes('w-full')

    def refresh() -> None:
        table.rows = _run_rows()
        table.update()

    def start_run(values: dict[str, str | int | None]) -> None:
        if not all(values[name] is not None for name in ('machine_id', 'operator_id', 'work_order_id')):
            ui.notify('Select a machine, operator, and work order first.', type='negative')
            return
        with SessionLocal() as session:
            try:
                ProductionRunService(ProductionRunRepository(session)).start(
                    process_code=str(values['process_code']),
                    machine_id=int(values['machine_id']),
                    operator_id=int(values['operator_id']),
                    work_order_id=int(values['work_order_id']),
                    shift=str(values['shift']),
                )
                session.commit()
            except DomainError as error:
                session.rollback()
                ui.notify(str(error), type='negative')
                return
        ui.notify('Production run started and recorded.', type='positive')
        refresh()

    with ui.row().classes('w-full gap-6 mt-7 items-start'):
        with ui.card().classes('section-card w-96 shrink-0 p-5'):
            ui.label('Start production run').classes('text-base font-bold')
            ui.label('This creates a traceable run and its START event.').classes('text-sm text-slate-500 mb-2')
            process_code = ui.input('Process code', placeholder='e.g. EXTRUSION').classes('w-full')
            machine_id = ui.select(machine_options, label='Machine').classes('w-full')
            operator_id = ui.select(operator_options, label='Operator').classes('w-full')
            work_order_id = ui.select(work_order_options, label='Work order').classes('w-full')
            shift = ui.select(['A', 'B', 'C'], value='A', label='Shift').classes('w-full')

            def submit() -> None:
                start_run({
                    'process_code': process_code.value or '', 'machine_id': machine_id.value,
                    'operator_id': operator_id.value, 'work_order_id': work_order_id.value,
                    'shift': shift.value or '',
                })

            ui.button('Start run', icon='play_arrow', on_click=submit).classes('w-full mt-3')
            if not (machine_options and operator_options and work_order_options):
                ui.separator().classes('my-4')
                ui.label('Setup required').classes('text-sm font-bold text-amber-700')
                ui.label('A production run needs active machines, operators, and released work orders. The selectors load these records directly from the database.').classes('text-xs text-slate-500')

        with ui.card().classes('section-card table-card grow p-5'):
            with ui.row().classes('w-full items-center justify-between mb-3'):
                with ui.column().classes('gap-0'):
                    ui.label('Recorded production runs').classes('text-base font-bold')
                    ui.label('Newest execution records appear first.').classes('text-sm text-slate-500')
                ui.button('Refresh', icon='refresh', on_click=refresh).props('flat dense')
            table
            run_picker = ui.select({}, label='Open production detail').classes('w-full mt-4')
            def refresh_picker() -> None:
                run_picker.options = {row['id']: f"#{row['id']} · {row['process_code']} · {row['work_order']}" for row in _run_rows()}
                run_picker.update()
            def open_detail() -> None:
                if run_picker.value is not None:
                    ui.navigate.to(f'/production/{int(run_picker.value)}')
            ui.button('Open detail', icon='open_in_new', on_click=open_detail).props('flat').classes('mt-1')
    refresh()
    refresh_picker()
