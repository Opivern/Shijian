"""Advanced search dialog shared by PySide2 and PySide6 builds."""

from __future__ import annotations

from typing import Optional

import config
from ui.qt_compat import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

YEAR_MIN, YEAR_MAX = config.YEAR_MIN, config.YEAR_MAX


class AdvancedSearchDialog(QDialog):
    """Combined-condition search dialog."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("高级搜索")
        self.setModal(True)

        form = QFormLayout()

        self.year_from = QSpinBox()
        self.year_from.setRange(YEAR_MIN, YEAR_MAX)
        self.year_from.setSpecialValueText("不限")
        self.year_from.setValue(self.year_from.minimum())

        self.year_to = QSpinBox()
        self.year_to.setRange(YEAR_MIN, YEAR_MAX)
        self.year_to.setSpecialValueText("不限")
        self.year_to.setValue(self.year_to.minimum())

        year_layout = QHBoxLayout()
        year_layout.addWidget(self.year_from)
        year_layout.addWidget(QLabel(" - "))
        year_layout.addWidget(self.year_to)
        form.addRow("公元区间：", year_layout)

        self.ganzhi = QLineEdit()
        self.period = QLineEdit()
        self.regime = QLineEdit()
        self.emperor_title = QLineEdit()
        self.emperor_name = QLineEdit()
        self.reign_title = QLineEdit()

        form.addRow("干支：", self.ganzhi)
        form.addRow("时期：", self.period)
        form.addRow("政权：", self.regime)
        form.addRow("帝号：", self.emperor_title)
        form.addRow("帝名：", self.emperor_name)
        form.addRow("年号：", self.reign_title)

        button_layout = QHBoxLayout()
        ok_btn = QPushButton("搜索")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addStretch(1)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)

        root = QVBoxLayout(self)
        root.addLayout(form)
        root.addLayout(button_layout)

    def get_params(self) -> dict:
        def spin_val(spin: QSpinBox) -> Optional[int]:
            return None if spin.value() == spin.minimum() else spin.value()

        def text_or_none(edit: QLineEdit) -> Optional[str]:
            text = edit.text().strip()
            return text or None

        return {
            "year_from": spin_val(self.year_from),
            "year_to": spin_val(self.year_to),
            "ganzhi": text_or_none(self.ganzhi),
            "period": text_or_none(self.period),
            "regime": text_or_none(self.regime),
            "emperor_title": text_or_none(self.emperor_title),
            "emperor_name": text_or_none(self.emperor_name),
            "reign_title": text_or_none(self.reign_title),
        }
