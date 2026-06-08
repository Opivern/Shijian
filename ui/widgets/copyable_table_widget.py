"""QTableWidget extension with TSV copy support."""

from __future__ import annotations

from typing import List

from ui.qt_compat import QApplication, QAbstractItemView, QKeySequence, QShortcut, QTableWidget, QTableWidgetItem, enum_value


class CopyableTableWidget(QTableWidget):
    """Copy selected cells as tab-separated text via Ctrl+C."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.setSelectionMode(enum_value(QAbstractItemView, "SelectionMode.ExtendedSelection", QAbstractItemView.ExtendedSelection))
        self.setSelectionBehavior(enum_value(QAbstractItemView, "SelectionBehavior.SelectItems", QAbstractItemView.SelectItems))
        QShortcut(QKeySequence.Copy, self, activated=self.copy_selection)

    def copy_selection(self) -> None:
        selected_ranges = self.selectedRanges()
        if not selected_ranges:
            return

        selected_range = selected_ranges[0]
        rows = range(selected_range.topRow(), selected_range.bottomRow() + 1)
        cols = range(selected_range.leftColumn(), selected_range.rightColumn() + 1)

        lines: List[str] = []
        for row in rows:
            cells: List[str] = []
            for col in cols:
                item = self.item(row, col)
                cells.append(item.text() if item else "")
            lines.append("\t".join(cells))

        QApplication.clipboard().setText("\n".join(lines))

    @staticmethod
    def createItem(text: str) -> QTableWidgetItem:
        return QTableWidgetItem(text)
