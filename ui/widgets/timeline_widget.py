"""Timeline widget shared by PySide2 and PySide6 builds."""

from __future__ import annotations

from typing import List

from core.models.history_entry import HistoryEntry
from ui.qt_compat import QColor, QGraphicsItem, QGraphicsScene, QGraphicsView, QPointF, QPainter, QPen, QRectF, Qt, enum_value


class TimelineWidget(QGraphicsView):
    """Display chronology entries as selectable timeline nodes."""

    _year_span = 10

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setRenderHint(enum_value(QPainter, "RenderHint.Antialiasing", QPainter.Antialiasing))
        self.setHorizontalScrollBarPolicy(enum_value(Qt, "ScrollBarPolicy.ScrollBarAlwaysOn", Qt.ScrollBarAlwaysOn))
        self.setVerticalScrollBarPolicy(enum_value(Qt, "ScrollBarPolicy.ScrollBarAlwaysOff", Qt.ScrollBarAlwaysOff))
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self._entries: List[HistoryEntry] = []

    def set_entries(self, entries: List[HistoryEntry]) -> None:
        self._entries = entries
        self._rebuild_scene()

    def _rebuild_scene(self) -> None:
        self._scene.clear()
        if not self._entries:
            self._scene.setSceneRect(QRectF(0, 0, 1, 1))
            return

        min_year = min(entry.year_ad for entry in self._entries)
        max_year = max(entry.year_ad for entry in self._entries)
        width = (max_year - min_year + 1) * self._year_span
        self._scene.setSceneRect(0, 0, width, 120)
        self._scene.addLine(0, 60, width, 60, QPen(QColor("#888"), 2))

        for entry in self._entries:
            x = (entry.year_ad - min_year) * self._year_span
            self._create_node(x, entry)

    def _create_node(self, x: float, entry: HistoryEntry) -> None:
        radius = 4
        no_pen = enum_value(Qt, "PenStyle.NoPen", Qt.NoPen)
        dot = self._scene.addEllipse(
            QRectF(x - radius, 60 - radius, radius * 2, radius * 2),
            QPen(no_pen),
            QColor("#1e88e5"),
        )
        dot.setToolTip(self._tooltip(entry))
        dot.setZValue(1)

        text = self._scene.addText(f"{entry.reign_title}{int(entry.regnal_year)}")
        text.setDefaultTextColor(QColor("#333"))
        text.setPos(QPointF(x - text.boundingRect().width() / 2, 30))
        text.setToolTip(self._tooltip(entry))
        text.setFlag(enum_value(QGraphicsItem, "GraphicsItemFlag.ItemIsSelectable", QGraphicsItem.ItemIsSelectable))

    @staticmethod
    def _tooltip(entry: HistoryEntry) -> str:
        return (
            f"{entry.year_ad}（{entry.ganzhi}）\n"
            f"{entry.period}·{entry.regime}\n"
            f"{entry.emperor_title}·{entry.emperor_name}\n"
            f"{entry.reign_title} 第 {int(entry.regnal_year)} 年"
        )
