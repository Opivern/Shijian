"""Small compatibility layer for PySide2 and PySide6."""

from __future__ import annotations

import os
from typing import Any

BACKEND = os.environ.get("SHIJIAN_QT_BACKEND", "pyside6").lower()

if BACKEND == "pyside2":
    from PySide2.QtCore import QPoint, QPointF, QRectF, QSettings, Qt
    from PySide2.QtGui import QColor, QCursor, QIcon, QKeySequence, QPainter, QPen
    from PySide2.QtWidgets import (
        QAction,
        QApplication,
        QAbstractItemView,
        QDialog,
        QFormLayout,
        QGraphicsItem,
        QGraphicsScene,
        QGraphicsView,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QMainWindow,
        QMenu,
        QMessageBox,
        QPushButton,
        QShortcut,
        QSpinBox,
        QTableWidget,
        QTableWidgetItem,
        QToolTip,
        QVBoxLayout,
        QWidget,
    )

    IS_PYSIDE6 = False
elif BACKEND == "pyside6":
    from PySide6.QtCore import QPoint, QPointF, QRectF, QSettings, Qt
    from PySide6.QtGui import QAction, QColor, QCursor, QIcon, QKeySequence, QPainter, QPen, QShortcut
    from PySide6.QtWidgets import (
        QApplication,
        QAbstractItemView,
        QDialog,
        QFormLayout,
        QGraphicsItem,
        QGraphicsScene,
        QGraphicsView,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QMainWindow,
        QMenu,
        QMessageBox,
        QPushButton,
        QSpinBox,
        QTableWidget,
        QTableWidgetItem,
        QToolTip,
        QVBoxLayout,
        QWidget,
    )

    IS_PYSIDE6 = True
else:
    raise RuntimeError(f"Unsupported SHIJIAN_QT_BACKEND={BACKEND!r}")


def enum_value(owner: Any, path: str, fallback: Any) -> Any:
    """Return a Qt6 scoped enum value or the Qt5 fallback."""
    value = owner
    try:
        for part in path.split("."):
            value = getattr(value, part)
        return value
    except AttributeError:
        return fallback


def exec_app(app: QApplication) -> int:
    return app.exec() if IS_PYSIDE6 else app.exec_()


def exec_dialog(dialog: QDialog) -> int:
    return dialog.exec() if IS_PYSIDE6 else dialog.exec_()


def exec_menu(menu: QMenu, pos: QPoint) -> Any:
    return menu.exec(pos) if IS_PYSIDE6 else menu.exec_(pos)
