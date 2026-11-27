"""Сборка презентации: python3 docs/build_presentation.py  (нужен python-pptx).
Статусы на слайде 5 меняются в списке RESULTS ниже."""
import os
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")
OUT = os.path.join(HERE, "Умное_помещение_LAB-01.pptx")

BG, CARD, LINE = RGBColor(0x10,0x1B,0x2A), RGBColor(0x19,0x28,0x3A), RGBColor(0x35,0x46,0x5B)
WHITE, MUTED, MINT = RGBColor(0xF3,0xF7,0xFA), RGBColor(0xA9,0xB7,0xC6), RGBColor(0x38,0xD6,0xB0)
ORANGE = RGBColor(0xFF,0xB4,0x54)

# (опыт, статус, True если выполнен)
RESULTS = [
    ("Штатный режим: TEMP, HUM, FAN в SQLite", "выполнено", True),
    ("Порог FAN: 29 OFF, 30 ON, 31 ON, возврат OFF", "выполнено", True),
    ("Изменение значения до Grafana", "выполнено", True),
    ("Потеря TEMP: Alerting, HUM работает", "выполнено", True),
    ("Возврат правила в Normal", "выполнено", True),
    ("Сохранность после пересоздания контейнеров", "выполнено", True),
]

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 13.333 x 7.5 in
IN = 914400

def I(x): return int(x * IN)

def new_slide(kicker, title, num):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, I(0.55), I(0.45), I(0.07), I(0.45))
    bar.fill.solid(); bar.fill.fore_color.rgb = MINT; bar.line.fill.background()
    text(s, kicker.upper(), 0.75, 0.42, 9, 0.3, 10, MINT, True)
    text(s, title, 0.75, 0.75, 11.8, 0.7, 26, WHITE, True)
    text(s, "LAB-01  /  УМНОЕ ПОМЕЩЕНИЕ", 0.6, 7.05, 8, 0.3, 9, MUTED, True)
    text(s, f"{num:02d}", 12.2, 7.05, 0.6, 0.3, 10, MUTED, True, PP_ALIGN.RIGHT)
    return s

def text(s, t, x, y, w, h, size, color=WHITE, bold=False, align=PP_ALIGN.LEFT):
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h)); tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for k, line in enumerate(t.split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = "Calibri"
        p.space_after = Pt(4)
    return tb

def box(s, x, y, w, h, title, body, accent=MINT):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, I(x), I(y), I(w), I(h))
    sh.adjustments[0] = 0.06
    sh.fill.solid(); sh.fill.fore_color.rgb = CARD; sh.line.color.rgb = LINE
    text(s, title, x + 0.2, y + 0.12, w - 0.4, 0.35, 14, accent, True)
    text(s, body, x + 0.2, y + 0.52, w - 0.4, h - 0.6, 12, WHITE)

def pic(s, name, x, y, w, caption):
    p = s.shapes.add_picture(os.path.join(SHOTS, name), I(x), I(y), width=I(w))
    p.line.color.rgb = LINE
    text(s, caption, x, y + p.height / IN + 0.05, w, 0.3, 10, MUTED)

# 1. Задача и схема
s = new_slide("Задача и схема", "Умное помещение на одной ВМ LAB-01", 1)
text(s, "Два виртуальных датчика, автоматический вентилятор,\nистория в SQLite, мониторинг и оповещение.\nВсё на одной ВМ РЕД ОС 8.", 0.75, 1.7, 4.6, 1.8, 16, MUTED)
box(s, 0.75, 3.7, 4.6, 2.9, "Как устроено", "Контейнеры Compose: nodered, ctrl, storage.\nСлужбы ВМ: Prometheus, Grafana.\nВнутри контейнеров соседи — ctrl и storage (127.0.0.1 — сам контейнер).")
nodes = [("Node-RED\nTEMP-01, HUM-01,\nFAN-01", 5.9, 1.7), ("CTRL :8080\n/metrics", 9.9, 1.7),
         ("storage :8081\n→ SQLite", 5.9, 3.9), ("Prometheus :9090", 9.9, 3.9), ("Grafana :3000", 9.9, 5.6)]
for t, x, y in nodes:
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, I(x), I(y), I(2.9), I(1.2))
    sh.fill.solid(); sh.fill.fore_color.rgb = CARD; sh.line.color.rgb = MINT
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for k, line in enumerate(t.split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = line; r.font.size = Pt(13); r.font.color.rgb = WHITE; r.font.bold = (k == 0); r.font.name = "Calibri"
def arrow(x1, y1, x2, y2, label=""):
    c = s.shapes.add_connector(1, I(x1), I(y1), I(x2), I(y2))
    c.line.color.rgb = MINT; c.line.width = Pt(2)
    ln = c.line._get_or_add_ln()
    from lxml import etree
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd"); tail.set("type", "triangle")
    if label: text(s, label, min(x1, x2) + 0.05, min(y1, y2) - 0.3, 3, 0.3, 10, MUTED)
arrow(8.8, 2.3, 9.9, 2.3, "POST")
arrow(7.35, 2.9, 7.35, 3.9, "POST")
arrow(11.35, 2.9, 11.35, 3.9, "/metrics")
arrow(11.35, 5.6, 11.35, 5.1, "запросы")

# 2. Потоки и FAN
s = new_slide("Потоки и FAN", "Node-RED: датчики каждые 5 с и автоматика вентилятора", 2)
pic(s, "02-nodered-first-posts.png", 0.75, 1.7, 6.6, "Debug: ответы CTRL и storage на первые POST")
box(s, 7.7, 1.7, 4.9, 2.2, "Датчики", "Inject (5 с) → Change: sensor_id, zone, timestamp (мс), value, unit → два POST /api/readings: ctrl и storage.")
box(s, 7.7, 4.1, 4.9, 2.5, "FAN-01 (auto)", "Switch по температуре:\n< 30 °C → OFF\n≥ 30 °C → ON\ntimestamp берётся от TEMP; состояние уходит обоим приёмникам (/api/actuators).", ORANGE)

# 3. SQLite
s = new_slide("SQLite", "База создана вручную, история в браузере", 3)
pic(s, "03-history-live-33-records.png", 0.75, 1.7, 5.9, "История: 33 записи за ~50 с")
pic(s, "04-sql-counts-quick-check.png", 6.9, 1.7, 5.9, "COUNT по device_id и PRAGMA quick_check = ok")
text(s, "Таблицы measurements и actuator_events созданы командами CREATE TABLE (db/schema.sql). Проверки — db/checks.sql.", 0.75, 6.1, 11.8, 0.7, 14, MUTED)

# 4. Мониторинг
s = new_slide("Мониторинг", "Prometheus собирает CTRL, Grafana показывает и сигнализирует", 4)
pic(s, "16-prometheus-target-up.png", 0.75, 1.7, 5.9, "Цель office-controller: UP, интервал 5 с")
pic(s, "18-grafana-dashboard-live.png", 6.9, 1.7, 5.9, "Панель: TEMP, HUM, FAN, возраст TEMP, up")
text(s, "Правило: office_sensor_age_seconds{sensor_id=\"TEMP-01\"} > 20, оценка каждые 10 с, Pending 0 с.", 0.75, 6.1, 11.8, 0.7, 14, MUTED)

# 5. Результаты
s = new_slide("Результаты испытаний", "Что проверено на стенде", 5)
y = 1.7
for name, status, ok in RESULTS:
    row = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, I(0.75), I(y), I(7.2), I(0.6))
    row.fill.solid(); row.fill.fore_color.rgb = CARD; row.line.color.rgb = LINE
    text(s, name, 0.95, y + 0.14, 5.3, 0.4, 13, WHITE)
    text(s, ("✓ " if ok else "• ") + status, 6.1, y + 0.14, 1.8, 0.4, 13, MINT if ok else ORANGE, True)
    y += 0.75
pic(s, "19-alert-firing-temp-missing.png", 8.3, 1.7, 4.5, "Правило Alerting при отключённом TEMP")
text(s, "Письмо Grafana по правилу получено (Firing); состояние правила после восстановления — Normal.", 8.3, 5.3, 4.5, 1.2, 12, MUTED)

prs.save(OUT)
print("saved", OUT, len(prs.slides._sldIdLst), "slides")
