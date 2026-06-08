"""Main application window shared by all Qt backends."""

from __future__ import annotations

from pathlib import Path
from typing import List

import config
from core.data.repository import ChronologyRepository
from core.models.history_entry import HistoryEntry
from core.services.chronology_service import ChronologyService
from ui.dialogs.advanced_search_dialog import AdvancedSearchDialog
from ui.qt_compat import (
    QAction,
    QApplication,
    QAbstractItemView,
    QCursor,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPoint,
    QPushButton,
    QSettings,
    QTableWidgetItem,
    QToolTip,
    QVBoxLayout,
    QWidget,
    Qt,
    enum_value,
    exec_dialog,
    exec_menu,
)
from ui.widgets.copyable_table_widget import CopyableTableWidget

YEAR_MIN, YEAR_MAX = config.YEAR_MIN, config.YEAR_MAX
GITHUB_URL = "https://github.com/Hellohistory/OpenPrepTools"
GITEE_URL = "https://gitee.com/Hellohistory/OpenPrepTools"


class MainWindow(QMainWindow):
    """Main window."""

    def __init__(self, db_path: str, window_title: str = "史鉴", parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(window_title)
        self.settings = QSettings("Hellohistory", "ShiJian")
        self._svc = ChronologyService(ChronologyRepository(db_path))
        self._create_menu()
        self._build_ui()
        theme_path_str = self.settings.value("theme", str(config.LIGHT_STYLE_QSS))
        self._apply_theme(Path(theme_path_str))

    def _create_menu(self) -> None:
        menubar = self.menuBar()
        file_menu = menubar.addMenu("文件")
        exit_act = QAction("退出", self)
        exit_act.setShortcut("Ctrl+Q")
        exit_act.triggered.connect(self.close)
        file_menu.addAction(exit_act)

        view_menu = menubar.addMenu("界面主题")
        themes = [
            ("浅色", config.LIGHT_STYLE_QSS),
            ("黑暗", config.DARK_STYLE_QSS),
            ("蓝色", config.BLUE_STYLE_QSS),
            ("绿色", config.GREEN_STYLE_QSS),
            ("橙色", config.ORANGE_STYLE_QSS),
            ("高对比", config.HIGHCONTRAST_STYLE_QSS),
            ("Solarized", config.SOLARIZED_STYLE_QSS),
        ]
        for name, qss_path in themes:
            action = QAction(name, self)
            action.triggered.connect(lambda checked=False, p=qss_path: self._apply_theme(p))
            view_menu.addAction(action)

        help_menu = menubar.addMenu("帮助")
        about_act = QAction("关于", self)
        about_act.triggered.connect(self._show_about)
        help_menu.addAction(about_act)
        thanks_act = QAction("感谢", self)
        thanks_act.triggered.connect(self._show_thanks)
        help_menu.addAction(thanks_act)

    def _apply_theme(self, qss_path: Path) -> None:
        app = QApplication.instance()
        app.setStyle("Fusion")
        if qss_path.exists():
            app.setStyleSheet(qss_path.read_text(encoding="utf-8"))
            self.settings.setValue("theme", str(qss_path))
        else:
            print(f"警告：未找到主题文件 {qss_path}")

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "关于",
            f"<p><b>作者：</b>Hellohistory</p><p><b>版本号：</b>v2.0</p>"
            f"<p><b>GitHub：</b><a href='{GITHUB_URL}'>{GITHUB_URL}</a></p>"
            f"<p><b>Gitee：</b><a href='{GITEE_URL}'>{GITEE_URL}</a></p>",
        )

    def _show_thanks(self) -> None:
        QMessageBox.information(
            self,
            "感谢",
            "<h2>特别感谢</h2><p>感谢 <b>经世国学馆 耕田四哥</b>！</p>"
            "<p>如果没有四哥所制作的 <i>中华甲子历史年表</i>，本项目不可能诞生。</p>"
            "<p><b>特别声明：</b>本人与经世国学馆无任何关联，仅怀揣学习之心编写此项目。</p>",
        )

    def _build_ui(self) -> None:
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        form = QHBoxLayout()
        form.setSpacing(8)
        self.year_edit = QLineEdit()
        self.year_edit.setPlaceholderText("公元年份，如 618 或 -841")
        form.addWidget(QLabel("年份："))
        form.addWidget(self.year_edit)

        year_btn = QPushButton("查询年份")
        year_btn.clicked.connect(self._on_search_year)
        form.addWidget(year_btn)

        self.key_edit = QLineEdit()
        self.key_edit.setPlaceholderText("关键字，如 李世民 / 贞观")
        form.addWidget(QLabel("关键字："))
        form.addWidget(self.key_edit)

        key_btn = QPushButton("关键字搜索")
        key_btn.clicked.connect(self._on_search_keyword)
        form.addWidget(key_btn)

        adv_btn = QPushButton("高级搜索...")
        adv_btn.clicked.connect(self._on_advanced_search)
        form.addWidget(adv_btn)

        layout.addLayout(form)
        self.table = self._create_table()
        layout.addWidget(self.table)
        self.setCentralWidget(root)

    def _create_table(self) -> CopyableTableWidget:
        table = CopyableTableWidget(columnCount=8)
        table.setEditTriggers(enum_value(QAbstractItemView, "EditTrigger.NoEditTriggers", QAbstractItemView.NoEditTriggers))
        table.setHorizontalHeaderLabels(["公元", "干支", "时期", "政权", "帝号", "帝名", "年号", "在位年"])
        table.horizontalHeader().setStretchLastSection(True)
        table.horizontalHeader().sectionClicked.connect(self._on_header_clicked)
        table.setContextMenuPolicy(enum_value(Qt, "ContextMenuPolicy.CustomContextMenu", Qt.CustomContextMenu))
        table.customContextMenuRequested.connect(self._on_table_context_menu)
        return table

    def _on_header_clicked(self, section: int) -> None:
        help_map = {
            0: "公元：公元年份",
            1: "干支：甲子历纪年",
            2: "时期：朝代",
            3: "政权：并立时代划分",
            4: "帝号",
            5: "帝名",
            6: "年号",
            7: "在位年：年号下的序号",
        }
        if section in help_map:
            QToolTip.showText(QCursor.pos(), help_map[section], self)

    def _on_search_year(self) -> None:
        text = self.year_edit.text().strip()
        if not self._is_int(text):
            self._msg("请输入整数年份")
            return
        year = int(text)
        if not (YEAR_MIN <= year <= YEAR_MAX):
            self._msg(f"仅支持 {YEAR_MIN} ~ {YEAR_MAX} 年")
            return
        self._render(self._svc.get_chronology_by_year(year))

    def _on_search_keyword(self) -> None:
        keyword = self.key_edit.text().strip()
        if not keyword:
            self._msg("关键字不能为空")
            return
        self._render(self._svc.find_entries(keyword))

    def _on_advanced_search(self) -> None:
        dialog = AdvancedSearchDialog(self)
        if exec_dialog(dialog) == QDialog.Accepted:
            self._render(self._svc.advanced_search(**dialog.get_params()))

    def _on_table_context_menu(self, pos: QPoint) -> None:
        table = self.table
        menu = QMenu(self)
        copy_sel = QAction("复制所选", self)
        copy_sel.triggered.connect(table.copy_selection)
        menu.addAction(copy_sel)

        copy_row = QAction("复制整行", self)

        def _copy_row() -> None:
            row = table.selectedRanges()[0].topRow()
            texts = [table.item(row, col).text() if table.item(row, col) else "" for col in range(table.columnCount())]
            QApplication.clipboard().setText("\t".join(texts))

        if table.selectedRanges():
            copy_row.triggered.connect(_copy_row)
            menu.addAction(copy_row)

        item = table.itemAt(pos)
        if item:
            search_val = QAction(f"搜索“{item.text()}”", self)
            search_val.triggered.connect(lambda: self._render(self._svc.find_entries(item.text())))
            menu.addAction(search_val)

        exec_menu(menu, table.mapToGlobal(pos))

    def _render(self, entries: List[HistoryEntry]) -> None:
        if not entries:
            self._msg("未找到任何匹配记录")
            return

        table = self.table
        table.setRowCount(len(entries))
        for row_index, entry in enumerate(entries):
            regnal_year = str(int(entry.regnal_year)) if entry.regnal_year is not None else ""
            row = [
                str(entry.year_ad),
                entry.ganzhi or "",
                entry.period or "",
                entry.regime or "",
                entry.emperor_title or "",
                entry.emperor_name or "",
                entry.reign_title or "",
                regnal_year,
            ]
            for col_index, value in enumerate(row):
                table.setItem(row_index, col_index, QTableWidgetItem(value))
        table.resizeColumnsToContents()

    @staticmethod
    def _is_int(value: str) -> bool:
        return value.lstrip("-").isdigit()

    @staticmethod
    def _msg(text: str) -> None:
        QMessageBox.information(None, "提示", text)
