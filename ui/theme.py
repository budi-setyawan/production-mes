"""Shared visual language for the MES web interface."""

from nicegui import ui


def apply_theme() -> None:
    ui.colors(primary='#2563eb', secondary='#0f766e', accent='#f59e0b', positive='#16a34a', negative='#dc2626')
    ui.add_head_html('''
    <style>
      :root { --ink: #172033; --muted: #64748b; --surface: #ffffff; --canvas: #f5f7fb; }
      body { background: var(--canvas); color: var(--ink); }
      .mes-page { max-width: 1440px; margin: 0 auto; padding: 28px 32px 48px; }
      .mes-kicker { color: #2563eb; font-size: .72rem; font-weight: 800; letter-spacing: .13em; text-transform: uppercase; }
      .mes-title { font-size: 2rem; font-weight: 750; letter-spacing: -.03em; margin: 4px 0; }
      .mes-subtitle { color: var(--muted); max-width: 660px; }
      .metric-card { border: 1px solid #e7ebf2; border-radius: 16px; box-shadow: 0 8px 24px rgba(15, 23, 42, .045); }
      .metric-value { font-size: 1.75rem; font-weight: 750; letter-spacing: -.04em; }
      .section-card { border: 1px solid #e7ebf2; border-radius: 16px; box-shadow: 0 8px 24px rgba(15, 23, 42, .04); }
      .nav-link { border-radius: 9px; padding: 9px 12px; color: #cbd5e1; text-decoration: none; width: 100%; }
      .nav-link:hover { background: rgba(255,255,255,.09); color: white; }
      .table-card .q-table th { color: #64748b; font-size: .72rem; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; }
    </style>''')
