"""PyFlame List Widget Module.

Script Version: 3.1.0
URL: http://www.github.com/khanrahan/
Creation Date: 11.02.26
Update Date: 12.14.26

Description:
    This module provides the PyFlameListWidget widget class for creating
    Flame-themed list widgets.

Credits:
    All the credit goes to Mike Vaglienty and his incredible PyFlame Library
    that he has very generously shared with us. You can find more information
    about the library and its usage at http://logik-portal.com/#pyflame/
"""

from typing import Any

from PySide6 import QtCore, QtWidgets

from find_folder_pyflame_colors import PyFlameColors


class PyFlameListWidget(QtWidgets.QListWidget):
    """Custom PyFlame List Widget.

    A custom list widget with Flame-style theming. Supports alternating row
    colors and selection highlighting. The widget is non-focusable.

    Examples:
        Basic usage:
            >>> list_widget = PyFlameListWidget(window)
            >>> list_widget.addItems(['Item 1', 'Item 2', 'Item 3'])
    """

    def __init__(
        self,
        parent_window: QtWidgets.QWidget,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize the PyFlameListWidget instance.

        Args:
            parent_window: Parent window widget.
            *args: Additional positional arguments passed to QListWidget.
            **kwargs: Additional keyword arguments passed to QListWidget.
        """
        super().__init__(*args, **kwargs)

        self.setMinimumSize(500, 250)
        self.setParent(parent_window)
        self.setFocusPolicy(QtCore.Qt.NoFocus)
        self.setSpacing(3)
        self.setAlternatingRowColors(True)
        self.setUniformItemSizes(True)
        self.setStyleSheet(f"""
            QListWidget {{
                color: {PyFlameColors.TEXT_PRIMARY};
                background-color: {PyFlameColors.BG_LIST};
                alternate-background-color: {PyFlameColors.BG_LIST_ALTERNATE};
                outline: none;
                font: 14px 'Discreet'}}
            QListWidget::item:selected {{
                color: {PyFlameColors.TEXT_SELECTED};
                background-color: {PyFlameColors.BG_MEDIUM}}}""")
