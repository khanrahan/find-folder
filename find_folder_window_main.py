"""Main Window Module.

This module provides the WindowMain widget class for the main application
interface.
"""

from PySide6 import QtCore, QtWidgets

from find_folder_pyflame_button import PyFlameButton
from find_folder_pyflame_label import PyFlameLabel
from find_folder_pyflame_line_edit import PyFlameLineEdit
from find_folder_pyflame_list_widget import PyFlameListWidget
from find_folder_pyflame_window_mixin import WindowMixin


class WindowMain(WindowMixin, QtWidgets.QWidget):
    """Main application window for Find Folder.

    This class provides the primary interface for the application, including:
    - Find field
    - List of the subfolder names
    - OK/Cancel action buttons

    The window uses Qt signals to communicate user interactions to the
    controller class (FindFolder), following a view-controller pattern.

    Attributes:
        list_scroll: PyFlameListWidget instance with the folder names.
        signal_find: Emitted when the find text changes.
        signal_ok: Emitted when OK is clicked or a name is double-clicked.
        signal_cancel: Emitted when Cancel is clicked.
    """

    signal_find = QtCore.Signal()
    signal_ok = QtCore.Signal()
    signal_cancel = QtCore.Signal()

    _WINDOW_X = 600
    _WINDOW_Y = 600

    def __init__(
            self,
            title_version: str,
            parent_widget: QtWidgets.QWidget | None = None
    ) -> None:
        """Initialize the main window instance.

        Args:
            title_version: Window title string to display.
            parent_widget: Optional parent Qt widget.

        Note:
            PySide can behave unexpectedly when a parent widget is not
            provided. For example, the WindowMain could get lost behind the
            Flame app window.
        """
        super().__init__(parent=parent_widget)
        self.title_version = title_version
        self._labels = {}
        self._line_edits = {}
        self._buttons = {}
        self.list_scroll: PyFlameListWidget
        self._layouts = {}
        self._init_window()

    def _on_ok_clicked(self) -> None:
        """Emit signal_ok, dropping the checked state clicked passes."""
        self.signal_ok.emit()

    def _on_cancel_clicked(self) -> None:
        """Emit signal_cancel, dropping the checked state clicked passes."""
        self.signal_cancel.emit()

    def _init_labels(self) -> None:
        """Initialize all label widgets used in the window."""
        self._labels['find'] = PyFlameLabel('Find')

    def _init_line_edits(self) -> None:
        """Initialize all line edit widgets used in the window."""
        self._line_edits['find'] = PyFlameLineEdit('')
        self._line_edits['find'].textChanged.connect(
            lambda _text: self.signal_find.emit())

    def _init_list(self) -> None:
        """Initialize the name list widget."""
        self.list_scroll = PyFlameListWidget(self)
        self.list_scroll.itemDoubleClicked.connect(
            lambda _item: self.signal_ok.emit())

    def _init_buttons(self) -> None:
        """Initialize all button widgets used in the window."""
        self._buttons['ok'] = PyFlameButton('Ok', button_color='blue')
        self._buttons['ok'].clicked.connect(self._on_ok_clicked)
        self._buttons['cancel'] = PyFlameButton('Cancel')
        self._buttons['cancel'].clicked.connect(self._on_cancel_clicked)

    def _init_layouts(self) -> None:
        """Initialize and configure all layout managers for the window."""
        self._layouts['grid'] = QtWidgets.QGridLayout()
        self._layouts['grid'].setHorizontalSpacing(10)
        self._layouts['grid'].setVerticalSpacing(10)
        self._layouts['grid'].addWidget(self._labels['find'], 0, 0)
        self._layouts['grid'].addWidget(self._line_edits['find'], 0, 1)

        self._layouts['hbox'] = QtWidgets.QHBoxLayout()
        self._layouts['hbox'].addStretch(1)
        self._layouts['hbox'].addWidget(self.list_scroll)
        self._layouts['hbox'].addStretch(1)

        self._layouts['hbox2'] = QtWidgets.QHBoxLayout()
        self._layouts['hbox2'].addStretch(1)
        self._layouts['hbox2'].addWidget(self._buttons['cancel'])
        self._layouts['hbox2'].addWidget(self._buttons['ok'])

        self._layouts['vbox'] = QtWidgets.QVBoxLayout()
        self._layouts['vbox'].setContentsMargins(20, 20, 20, 20)
        self._layouts['vbox'].addLayout(self._layouts['grid'])
        self._layouts['vbox'].addSpacing(20)
        self._layouts['vbox'].addLayout(self._layouts['hbox'])
        self._layouts['vbox'].addSpacing(20)
        self._layouts['vbox'].addLayout(self._layouts['hbox2'])

    def _init_window(self) -> None:
        """Build and configure the complete window interface.

        Sets window properties (size, style, title, flags), initializes all
        widgets, arranges them in layouts, sets the main layout, and centers
        the window on screen.
        """
        self.setMinimumSize(self._WINDOW_X, self._WINDOW_Y)
        self.setStyleSheet('background-color: #272727')
        self.setWindowTitle(self.title_version)

        # Mac needs this to close the window
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        # Keeps on top of Flame but not other windows
        self.setWindowFlags(QtCore.Qt.Tool)

        # Widgets
        self._init_labels()
        self._init_line_edits()
        self._init_list()
        self._init_buttons()

        # Layouts
        self._init_layouts()
        self.setLayout(self._layouts['vbox'])
        self._center_window()

        # Initial focus
        self._line_edits['find'].setFocus()

    @property
    def find(self) -> str:
        """Get or set the text in the find field."""
        return self._line_edits['find'].text()

    @find.setter
    def find(self, string: str) -> None:
        self._line_edits['find'].setText(string)

    def _items(self) -> list[QtWidgets.QListWidgetItem]:
        """Return every row of the name list, hidden or not."""
        return [
            self.list_scroll.item(index)
            for index in range(self.list_scroll.count())
        ]

    @property
    def names(self) -> list[str]:
        """Get or set the names in the list, hidden or not.

        The setter replaces the list contents and sorts them.  The getter
        returns the names in the sorted order shown on screen, which is the
        order rows_hidden expects.
        """
        return [item.text() for item in self._items()]

    @names.setter
    def names(self, names: list[str]) -> None:
        self.list_scroll.clear()
        self.list_scroll.addItems(names)
        self.list_scroll.sortItems()

    @property
    def rows_hidden(self) -> list[bool]:
        """Get or set which rows of the list are hidden.

        One bool per row, aligned with names.  True hides the row.
        """
        return [item.isHidden() for item in self._items()]

    @rows_hidden.setter
    def rows_hidden(self, hidden: list[bool]) -> None:
        for item, value in zip(self._items(), hidden, strict=True):
            item.setHidden(value)

    @property
    def name_selected(self) -> str | None:
        """Get the text of the first selected row that is not hidden.

        Returns None when no visible row is selected.
        """
        for item in self.list_scroll.selectedItems():
            if not item.isHidden():
                return item.text()
        return None
