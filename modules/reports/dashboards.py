from datetime import datetime

from nicegui import ui
from sqlalchemy import func, select

from database import SessionLocal
from modules.machine.entity import Machine
from modules.production.entity import AbnormalReport, ProductionRun
from modules.work_order.entity import WorkOrder


def _metrics() -> dict[str, int]:
    with SessionLocal() as session:
        today = datetime.now().date()
        return {
            'today': session.scalar(select(func.count()).select_from(ProductionRun).where(func.date(ProductionRun.start_time) == today)) or 0,
            'running': session.scalar(select(func.count()).select_from(ProductionRun).where(ProductionRun.status == 'RUNNING')) or 0,
            'orders': session.scalar(select(func.count()).select_from(WorkOrder).where(WorkOrder.status == 'COMPLETED')) or 0,
            'alerts': session.scalar(select(func.count()).select_from(AbnormalReport)) or 0,
            'machines': session.scalar(select(func.count()).select_from(Machine).where(Machine.status == 'ACTIVE')) or 0,
        }


def build_dashboard() -> None:
    data = _metrics()
    with ui.row().classes('w-full gap-4 mt-7'):
        for label, value, icon, tone in [
            ('Today’s production', data['today'], 'factory', 'text-blue-600'),
            ('Running machines', data['running'], 'play_circle', 'text-emerald-600'),
            ('Completed orders', data['orders'], 'task_alt', 'text-violet-600'),
            ('Open abnormal reports', data['alerts'], 'warning_amber', 'text-amber-600'),
        ]:
            with ui.card().classes('metric-card flex-1 min-w-48 p-5'):
                with ui.row().classes('w-full justify-between items-start'):
                    ui.label(label).classes('text-sm text-slate-500')
                    ui.icon(icon).classes(tone)
                ui.label(str(value)).classes('metric-value mt-3')
                ui.label('Current shift').classes('text-xs text-slate-400 mt-1')
    with ui.row().classes('w-full gap-5 mt-6 items-stretch'):
        with ui.card().classes('section-card grow p-6'):
            ui.label('Production overview').classes('text-base font-bold')
            ui.label('Live output is captured as production runs are started and finished.').classes('text-sm text-slate-500 mt-1')
            with ui.row().classes('w-full gap-3 mt-6'):
                for label, value in [('Active machines', data['machines']), ('Material traceability', 'Ready'), ('Quality records', 'Ready')]:
                    with ui.column().classes('bg-slate-50 rounded-xl p-4 grow gap-1'):
                        ui.label(str(value)).classes('text-lg font-bold')
                        ui.label(label).classes('text-xs text-slate-500')
        with ui.card().classes('section-card w-80 p-6'):
            ui.label('Shift status').classes('text-base font-bold')
            ui.label('All operational data is centralized and traceable.').classes('text-sm text-slate-500 mt-2')
            ui.separator().classes('my-4')
            ui.label('No critical system notices').classes('text-sm text-emerald-700 font-medium')
