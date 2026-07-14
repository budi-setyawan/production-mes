from nicegui import ui
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from core.exceptions import DomainError
from database import SessionLocal
from modules.production.entity import Inspection, ProductionRun
from modules.quality.repository import QualityRepository
from modules.quality.service import QualityService
from ui.layouts.main_layout import page_heading


def page() -> None:
    page_heading('Quality', 'Inspection control', 'Maintain reusable inspection criteria and review pass, fail, and N/A records captured against production runs.')
    definitions = ui.table(columns=[
        {'name': 'code', 'label': 'Code', 'field': 'code'}, {'name': 'name', 'label': 'Inspection', 'field': 'name'},
        {'name': 'range', 'label': 'Acceptance range', 'field': 'range'}, {'name': 'unit', 'label': 'Unit', 'field': 'unit'},
        {'name': 'required', 'label': 'Required', 'field': 'required'}, {'name': 'status', 'label': 'Status', 'field': 'status'},
    ], rows=[], row_key='id').classes('w-full')

    def refresh_definitions() -> None:
        with SessionLocal() as session:
            rows = QualityService(QualityRepository(session)).repo.list_definitions()
            definitions.rows = [{'id': d.id, 'code': d.inspection_code, 'name': d.inspection_name, 'range': f'{d.minimum if d.minimum is not None else "—"} – {d.maximum if d.maximum is not None else "—"}', 'unit': d.unit or '—', 'required': 'Yes' if d.required else 'No', 'status': d.status} for d in rows]
        definitions.update()

    with SessionLocal() as session:
        counts = {result: session.scalar(select(func.count()).select_from(Inspection).where(Inspection.result == result)) or 0 for result in ('PASS', 'FAIL', 'N/A')}
        inspections = session.scalars(select(Inspection).options(joinedload(Inspection.production_run).joinedload(ProductionRun.work_order)).order_by(Inspection.created_at.desc())).all()
        inspection_rows = [{'id': item.id, 'run': f'#{item.production_run_id}', 'work_order': item.production_run.work_order.work_order_number, 'item': item.inspection_item, 'result': item.result, 'value': item.measured_value if item.measured_value is not None else '—', 'remark': item.remark or '—'} for item in inspections]
    with ui.row().classes('w-full gap-4 mt-7'):
        for label, result, color in [('Pass', 'PASS', 'text-emerald-600'), ('Fail', 'FAIL', 'text-red-600'), ('Not applicable', 'N/A', 'text-slate-600')]:
            with ui.card().classes('metric-card flex-1 p-5'):
                ui.label(label).classes('text-sm text-slate-500'); ui.label(str(counts[result])).classes(f'metric-value {color} mt-2')
    with ui.row().classes('w-full gap-6 mt-6 items-start'):
        with ui.card().classes('section-card w-96 shrink-0 p-5'):
            ui.label('Inspection definition').classes('text-base font-bold')
            code = ui.input('Inspection code').classes('w-full'); name = ui.input('Inspection name').classes('w-full')
            category = ui.input('Category').classes('w-full'); unit = ui.input('Unit').classes('w-full')
            minimum = ui.number('Minimum').classes('w-full'); maximum = ui.number('Maximum').classes('w-full')
            required = ui.checkbox('Required', value=True)
            def save_definition() -> None:
                with SessionLocal() as session:
                    try:
                        QualityService(QualityRepository(session)).create_definition(inspection_code=code.value or '', inspection_name=name.value or '', category=category.value or '', unit=unit.value or '', minimum=float(minimum.value) if minimum.value is not None else None, maximum=float(maximum.value) if maximum.value is not None else None, required=bool(required.value))
                        session.commit()
                    except DomainError as error:
                        session.rollback(); ui.notify(str(error), type='negative'); return
                refresh_definitions(); ui.notify('Inspection definition saved', type='positive')
            ui.button('Save definition', icon='save', on_click=save_definition).classes('w-full mt-3')
        with ui.card().classes('section-card table-card grow p-5'):
            with ui.row().classes('w-full justify-between items-center mb-3'):
                ui.label('Inspection definitions').classes('text-base font-bold')
                ui.button('Refresh', icon='refresh', on_click=refresh_definitions).props('flat dense')
            definitions
    with ui.card().classes('section-card table-card w-full p-5 mt-6'):
        ui.label('Recorded inspection history').classes('text-base font-bold mb-3')
        ui.table(columns=[
            {'name': 'run', 'label': 'Run', 'field': 'run'}, {'name': 'work_order', 'label': 'Work order', 'field': 'work_order'}, {'name': 'item', 'label': 'Inspection item', 'field': 'item'}, {'name': 'result', 'label': 'Result', 'field': 'result'}, {'name': 'value', 'label': 'Measured value', 'field': 'value'}, {'name': 'remark', 'label': 'Remark', 'field': 'remark'},
        ], rows=inspection_rows, row_key='id').classes('w-full')
    refresh_definitions()
