"""
应用样式表
"""

MAIN_STYLE = """
/* 全局样式 */
QWidget {
    font-size: 14px;
}

/* 主窗口 */
QMainWindow {
    background-color: #f5f5f5;
}

/* 标签 */
QLabel {
    color: #333;
}

/* 按钮样式 */
QPushButton {
    background-color: #4CAF50;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 14px;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #45a049;
}

QPushButton:pressed {
    background-color: #3d8b40;
}

QPushButton:disabled {
    background-color: #cccccc;
    color: #666666;
}

/* 输入框 */
QLineEdit, QTextEdit, QPlainTextEdit {
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 8px;
    background-color: white;
    font-size: 14px;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #4CAF50;
    outline: none;
}

/* 下拉框 */
QComboBox {
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 8px;
    background-color: white;
    min-width: 120px;
}

QComboBox:focus {
    border-color: #4CAF50;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

/* 日期选择器 */
QDateEdit {
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 8px;
    background-color: white;
}

QDateEdit:focus {
    border-color: #4CAF50;
}

/* 表格 */
QTableWidget {
    background-color: white;
    border: 1px solid #ddd;
    border-radius: 4px;
    gridline-color: #eee;
}

QTableWidget::item {
    padding: 8px;
}

QTableWidget::item:selected {
    background-color: #e3f2fd;
    color: #333;
}

QHeaderView::section {
    background-color: #f5f5f5;
    padding: 10px;
    border: none;
    border-bottom: 2px solid #4CAF50;
    font-weight: bold;
}

/* 分组框 */
QGroupBox {
    border: 1px solid #ddd;
    border-radius: 4px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: #4CAF50;
}

/* 标签页 */
QTabWidget::pane {
    border: 1px solid #ddd;
    border-radius: 4px;
    background-color: white;
}

QTabBar::tab {
    background-color: #f5f5f5;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: white;
    border-bottom: 2px solid #4CAF50;
}

QTabBar::tab:hover:!selected {
    background-color: #e8e8e8;
}

/* 滚动条 */
QScrollBar:vertical {
    border: none;
    background-color: #f5f5f5;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #ccc;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #999;
}

/* 状态栏 */
QStatusBar {
    background-color: #f5f5f5;
    border-top: 1px solid #ddd;
}

/* 进度条 */
QProgressBar {
    border: none;
    border-radius: 4px;
    background-color: #e0e0e0;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #4CAF50;
    border-radius: 4px;
}

/* 复选框 */
QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #ddd;
    border-radius: 3px;
}

QCheckBox::indicator:checked {
    background-color: #4CAF50;
    border-color: #4CAF50;
}

/* 单选按钮 */
QRadioButton {
    spacing: 8px;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #ddd;
    border-radius: 9px;
}

QRadioButton::indicator:checked {
    background-color: #4CAF50;
    border-color: #4CAF50;
}

/* SpinBox */
QSpinBox, QDoubleSpinBox {
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 8px;
    background-color: white;
}

QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #4CAF50;
}

/* 列表 */
QListWidget {
    background-color: white;
    border: 1px solid #ddd;
    border-radius: 4px;
}

QListWidget::item {
    padding: 10px;
    border-bottom: 1px solid #eee;
}

QListWidget::item:selected {
    background-color: #e3f2fd;
    color: #333;
}

QListWidget::item:hover:!selected {
    background-color: #f5f5f5;
}
"""

LOGIN_STYLE = """
QWidget#loginWidget {
    background-color: #f0f4f8;
}

QFrame#loginFrame {
    background-color: white;
    border-radius: 10px;
    border: 1px solid #e0e0e0;
}

QLabel#titleLabel {
    font-size: 28px;
    font-weight: bold;
    color: #4CAF50;
}

QLabel#subtitleLabel {
    font-size: 14px;
    color: #666;
}

QLineEdit {
    padding: 12px;
    font-size: 14px;
    border: 2px solid #e0e0e0;
    border-radius: 6px;
}

QLineEdit:focus {
    border-color: #4CAF50;
}

QPushButton#loginBtn {
    background-color: #4CAF50;
    color: white;
    font-size: 16px;
    font-weight: bold;
    padding: 12px;
    border-radius: 6px;
    border: none;
}

QPushButton#loginBtn:hover {
    background-color: #45a049;
}

QPushButton#registerBtn {
    background-color: transparent;
    color: #4CAF50;
    font-size: 14px;
    border: 2px solid #4CAF50;
    padding: 10px;
    border-radius: 6px;
}

QPushButton#registerBtn:hover {
    background-color: #e8f5e9;
}
"""
