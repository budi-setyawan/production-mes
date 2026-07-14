from nicegui import ui
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from core.exceptions import DomainError
from database import SessionLocal
from modules.material.entity import MaterialLot
from modules.material.repository import MaterialRepository
from modules.production.entity import Inspection, MaterialUsage, ProductionRun
from modules.production.repository import ProductionRunRepository
from modules.production.service import ProductionRunService
from ui.layouts.main_layout import page_heading


def _load_run(run_id: int) -> ProductionRun | None:
    with SessionLocal() as session:
        statement = select(ProductionRun).where(ProductionRun.id == run_id).options(
            joinedload(ProductionRun.machine), joinedload(ProductionRun.operator), joinedload(ProductionRun.work_order),
            joinedload(ProductionRun.material_usages).joinedload(MaterialUsage.material_lot),
            joinedload(ProductionRun.inspections), joinedload(ProductionRun.events),
        )
        return session.scalars(statement).unique().one_or_none()


def page(run_id: int) -> None:
    run = _load_run(run_id)
    if run is None:
        page_heading('Execution', 'Production run not found', 'The requested execution record does not exist or has been removed.')
        ui.link('Back to production runs', '/production').classes('mt-6 text-blue-600')
        return
    page_heading('Production detail', f'{run.process_code} · {run.work_order.work_order_number}', f'Run #{run.id} on {run.machine.machine_code} with {run.operator.operator_name}.')
    with ui.row().classes('w-full items-center gap-3 mt-5'):
        ui.badge(run.status, color='positive' if run.status == 'RUNNING' else 'grey')
        ui.label(f'Started {run.start_time.strftime("%Y-%m-%d %H:%M")}').classes('text-sm text-slate-500')
        ui.space()
        if run.status != 'FINISHED':
            def finish() -> None:
                with SessionLocal() as session:
                    try:
                        ProductionRunService(ProductionRunRepository(session)).finish(run_id)
                        session.commit()
                    except DomainError as error:
                        session.rollback(); ui.notify(str(error), type='negative'); return
                ui.navigate.to(f'/production/{run_id}')
            ui.button('Finish run', icon='check_circle', on_click=finish).props('outline')
        ui.link('Back to runs', '/production').classes('text-blue-600')

    with ui.tabs().classes('w-full mt-6 text-slate-600') as tabs:
        ui.tab('General'); ui.tab('Materials'); ui.tab('Tools'); ui.tab('Parameters'); ui.tab('Inspection'); ui.tab('Abnormal'); ui.tab('Attachments'); ui.tab('Timeline')
    with ui.tab_panels(tabs, value='General').classes('w-full bg-transparent'):
        with ui.tab_panel('General'):
            with ui.card().classes('section-card p-6'):
                with ui.grid(columns=3).classes('w-full gap-6'):
                    for label, value in [('Process', run.process_code), ('Machine', run.machine.machine_name), ('Operator', run.operator.operator_name), ('Work order', run.work_order.work_order_number), ('Shift', run.shift or '—'), ('Output length', f'{run.produced_length:g}')]:
                        with ui.column().classes('gap-1'):
                            ui.label(label).classes('text-xs text-slate-500 uppercase tracking-wide')
                            ui.label(value).classes('font-semibold')
        with ui.tab_panel('Materials'):
            with ui.row().classes('w-full gap-6 items-start'):
                with ui.card().classes('section-card grow p-5'):
                    ui.label('Material consumption').classes('text-base font-bold mb-3')
                    ui.table(columns=[
                        {'name': 'lot', 'label': 'Lot', 'field': 'lot'}, {'name': 'position', 'label': 'Payoff', 'field': 'position'},
                        {'name': 'used', 'label': 'Used length', 'field': 'used'}, {'name': 'remaining', 'label': 'Lot remaining', 'field': 'remaining'},
                    ], rows=[{'lot': u.material_lot.identifier, 'position': u.payoff_position or '—', 'used': f'{u.used_length:g}', 'remaining': f'{u.remaining_length:g}'} for u in run.material_usages], row_key='lot').classes('w-full')
                with ui.card().classes('section-card w-80 p-5'):
                    ui.label('Consume material').classes('text-base font-bold')
                    with SessionLocal() as session:
                        choices = {lot.id: f'{lot.identifier} · {lot.remaining_length:g} {lot.material.unit}' for lot in session.scalars(select(MaterialLot).options(joinedload(MaterialLot.material)).where(MaterialLot.status == 'AVAILABLE', MaterialLot.remaining_length > 0))}
                    lot_id = ui.select(choices, label='Material lot').classes('w-full')
                    position = ui.input('Payoff position').classes('w-full'); used = ui.number('Used length', value=0, min=0).classes('w-full')
                    def consume() -> None:
                        if lot_id.value is None:
                            ui.notify('Select a material lot.', type='negative'); return
                        with SessionLocal() as session:
                            try:
                                lot = MaterialRepository(session).get_lot(int(lot_id.value))
                                if lot is None: raise DomainError('Material lot was not found.')
                                ProductionRunService(ProductionRunRepository(session)).consume_material(run_id, lot, float(used.value or 0), position.value or '')
                                session.commit()
                            except DomainError as error:
                                session.rollback(); ui.notify(str(error), type='negative'); return
                        ui.navigate.to(f'/production/{run_id}')
                    ui.button('Record consumption', icon='inventory', on_click=consume).classes('w-full mt-3')
        with ui.tab_panel('Tools'):
            ui.label('Tool installation and removal records will appear here.').classes('text-slate-500 p-5')
        with ui.tab_panel('Parameters'):
            ui.label('Actual machine parameter values will appear here.').classes('text-slate-500 p-5')
        with ui.tab_panel('Inspection'):
            with ui.row().classes('w-full gap-6 items-start'):
                with ui.card().classes('section-card grow p-5'):
                    ui.label('Inspection history').classes('text-base font-bold mb-3')
                    ui.table(columns=[{'name': 'item', 'label': 'Inspection item', 'field': 'item'}, {'name': 'result', 'label': 'Result', 'field': 'result'}, {'name': 'value', 'label': 'Measured value', 'field': 'value'}, {'name': 'remark', 'label': 'Remark', 'field': 'remark'}], rows=[{'item': i.inspection_item, 'result': i.result, 'value': i.measured_value if i.measured_value is not None else '—', 'remark': i.remark or '—'} for i in run.inspections], row_key='item').classes('w-full')
                with ui.card().classes('section-card w-80 p-5'):
                    ui.label('Record inspection').classes('text-base font-bold')
                    item = ui.input('Inspection item').classes('w-full'); result = ui.select(['PASS', 'FAIL', 'N/A'], value='PASS', label='Result').classes('w-full')
                    value = ui.number('Measured value').classes('w-full'); remark = ui.textarea('Remark').classes('w-full')
                    def record_inspection() -> None:
                        if not (item.value or '').strip(): ui.notify('Inspection item is required.', type='negative'); return
                        with SessionLocal() as session:
                            session.add(Inspection(production_run_id=run_id, inspection_item=item.value.strip(), result=result.value or 'N/A', measured_value=float(value.value) if value.value is not None else None, remark=remark.value or ''))
                            session.commit()
                        ui.navigate.to(f'/production/{run_id}')
                    ui.button('Save inspection', icon='fact_check', on_click=record_inspection).classes('w-full mt-3')
        with ui.tab_panel('Abnormal'):
            ui.label('Abnormal reports will appear here.').classes('text-slate-500 p-5')
        with ui.tab_panel('Attachments'):
            ui.label('Run attachments will appear here.').classes('text-slate-500 p-5')
        with ui.tab_panel('Timeline'):
            with ui.card().classes('section-card p-5'):
                ui.label('Production events').classes('text-base font-bold mb-4')
                for event in sorted(run.events, key=lambda event: event.occurred_at):
                    with ui.row().classes('items-center gap-4 py-2 border-b border-slate-100 w-full'):
                        ui.badge(event.event_type, color='blue')
                        ui.label(event.occurred_at.strftime('%Y-%m-%d %H:%M:%S')).classes('text-sm text-slate-500')
                        ui.label(event.description or 'Recorded by MES').classes('text-sm')
