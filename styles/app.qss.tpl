/* Rose Solarized Theme - Voice Analysis Application Stylesheet */

/* =============================================================================
   CORE LAYOUT & CONTAINERS
   ============================================================================= */

/* Main application window */
QMainWindow {
    background-color: @{background};
    color: @{foreground};
    font-family: @{font_sans};
}

/* Panels */
QGroupBox.panel {
    background-color: @{background};
    border: 1px solid @{border};
    border-radius: @{radius_lg}px;
    padding: 12px;
    margin: 4px;
    font-weight: 500;
}

QGroupBox.panel::title {
    subcontrol-origin: margin;
    left: 8px;
    padding: 0 4px 0 4px;
    color: @{foreground};
    font-weight: 600;
}

/* Scroll areas */
QScrollArea {
    background-color: @{card};
    border: 1px solid @{border};
    border-radius: @{radius_md}px;
}

QScrollArea > QWidget > QWidget {
    background-color: @{card};
}

/* =============================================================================
   TYPOGRAPHY
   ============================================================================= */

/* Titles */
QLabel.title {
    font-weight: 600;
    font-size: 16pt;
    color: @{foreground};
    padding: 4px 0;
}

QLabel.subtitle {
    color: @{muted_fg};
    font-size: 12pt;
    padding: 2px 0;
}

QLabel.caption {
    color: @{muted_fg};
    font-size: 10pt;
    font-style: italic;
}

/* Body text */
QLabel {
    color: @{foreground};
    font-size: 11pt;
}

/* =============================================================================
   BUTTONS
   ============================================================================= */

/* Primary buttons */
QPushButton.primary {
    background-color: @{primary};
    color: @{primary_fg};
    border: none;
    border-radius: @{radius_md}px;
    padding: 6px 14px;
    font-weight: 500;
    font-size: 11pt;
    min-height: 20px;
}

QPushButton.primary:hover {
    background-color: @{primary};
}

QPushButton.primary:pressed {
    background-color: @{secondary};
    color: @{secondary_fg};
}

QPushButton.primary:disabled {
    background-color: @{muted};
    color: @{muted_fg};
}

/* Ghost buttons */
QPushButton.ghost {
    background-color: transparent;
    border: 1px solid @{border};
    color: @{foreground};
    border-radius: @{radius_md}px;
    padding: 6px 14px;
    font-weight: 500;
    font-size: 11pt;
    min-height: 20px;
}

QPushButton.ghost:hover {
    background-color: @{muted};
    border-color: @{accent};
}

QPushButton.ghost:pressed {
    background-color: @{accent};
    color: @{accent_fg};
}

QPushButton.ghost:disabled {
    background-color: transparent;
    color: @{muted_fg};
    border-color: @{muted};
}

/* Destructive buttons */
QPushButton.destructive {
    background-color: @{destructive};
    color: @{destructive_fg};
    border: none;
    border-radius: @{radius_md}px;
    padding: 6px 14px;
    font-weight: 500;
    font-size: 11pt;
    min-height: 20px;
}

QPushButton.destructive:hover {
    background-color: @{destructive};
}

QPushButton.destructive:pressed {
    background-color: @{destructive};
}

/* Default button styling */
QPushButton {
    background-color: @{muted};
    color: @{foreground};
    border: 1px solid @{border};
    border-radius: @{radius_sm}px;
    padding: 6px 12px;
    font-size: 11pt;
    min-height: 18px;
}

QPushButton:hover {
    background-color: @{accent};
    color: @{accent_fg};
}

QPushButton:pressed {
    background-color: @{secondary};
    color: @{secondary_fg};
}

QPushButton:disabled {
    background-color: @{muted};
    color: @{muted_fg};
    border-color: @{muted};
}

/* =============================================================================
   FORM CONTROLS
   ============================================================================= */

/* Inputs */
QLineEdit, QComboBox, QPlainTextEdit {
    background-color: @{card};
    color: @{foreground};
    border: 1px solid @{input};
    border-radius: @{radius_sm}px;
    padding: 6px 8px;
    font-size: 11pt;
    selection-background-color: @{accent};
    selection-color: @{accent_fg};
}

QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus {
    border: 2px solid @{ring};
    background-color: @{card};
}

QLineEdit:disabled, QComboBox:disabled, QPlainTextEdit:disabled {
    background-color: @{muted};
    color: @{muted_fg};
    border-color: @{muted};
}

/* Combo boxes */
QComboBox {
    background-color: @{card};
    color: @{foreground};
    border: 1px solid @{input};
    border-radius: @{radius_sm}px;
    padding: 6px 8px;
    font-size: 11pt;
    min-width: 80px;
}

QComboBox:focus {
    border: 2px solid @{ring};
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid @{border};
    border-top-right-radius: @{radius_sm}px;
    border-bottom-right-radius: @{radius_sm}px;
    background-color: @{muted};
}

QComboBox::down-arrow {
    image: none;
    border: 2px solid @{foreground};
    width: 4px;
    height: 4px;
    border-top: none;
    border-right: none;
}

QComboBox QAbstractItemView {
    background-color: @{card};
    color: @{foreground};
    border: 1px solid @{border};
    border-radius: @{radius_sm}px;
    selection-background-color: @{accent};
    selection-color: @{accent_fg};
}

/* Spin boxes */
QSpinBox, QDoubleSpinBox {
    background-color: @{card};
    color: @{foreground};
    border: 1px solid @{input};
    border-radius: @{radius_sm}px;
    padding: 6px 8px;
    font-size: 11pt;
}

QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid @{ring};
}

/* =============================================================================
   PROGRESS & STATUS
   ============================================================================= */

/* Progress bar */
QProgressBar {
    background-color: @{muted};
    color: @{foreground};
    border: 1px solid @{border};
    border-radius: @{radius_sm}px;
    text-align: center;
    font-size: 10pt;
    height: 20px;
}

QProgressBar::chunk {
    background-color: @{secondary};
    border-radius: @{radius_sm}px;
}

/* Status bars */
QStatusBar {
    background-color: @{muted};
    color: @{muted_fg};
    border-top: 1px solid @{border};
    font-size: 10pt;
}

/* =============================================================================
   LAYOUT ELEMENTS
   ============================================================================= */

/* Splitter */
QSplitter::handle {
    background-color: transparent;
    width: 6px;
    height: 6px;
}

QSplitter::handle:horizontal {
    background-color: @{border};
    height: 1px;
    margin: 2px 0;
}

QSplitter::handle:vertical {
    background-color: @{border};
    width: 1px;
    margin: 0 2px;
}

QSplitter::handle:hover {
    background-color: @{accent};
}

/* Tabs */
QTabWidget::pane {
    background-color: @{card};
    border: 1px solid @{border};
    border-radius: @{radius_md}px;
    margin-top: -1px;
}

QTabBar::tab {
    background-color: @{muted};
    color: @{muted_fg};
    border: 1px solid @{border};
    border-bottom: none;
    border-top-left-radius: @{radius_sm}px;
    border-top-right-radius: @{radius_sm}px;
    padding: 8px 16px;
    margin-right: 2px;
    font-size: 11pt;
}

QTabBar::tab:selected {
    background-color: @{card};
    color: @{foreground};
    border-bottom: 1px solid @{card};
}

QTabBar::tab:hover:!selected {
    background-color: @{accent};
    color: @{accent_fg};
}

/* =============================================================================
   SCROLLBARS
   ============================================================================= */

/* Scrollbar (vertical) */
QScrollBar:vertical {
    background-color: transparent;
    width: 12px;
    margin: 4px;
}

QScrollBar::handle:vertical {
    min-height: 32px;
    border-radius: 6px;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 @{chart1}, stop:0.5 @{chart3}, stop:1 @{chart2});
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
    width: 0;
}

/* Horizontal scrollbar */
QScrollBar:horizontal {
    background-color: transparent;
    height: 12px;
    margin: 4px;
}

QScrollBar::handle:horizontal {
    min-width: 32px;
    border-radius: 6px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 @{chart1}, stop:0.5 @{chart3}, stop:1 @{chart2});
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    height: 0;
    width: 0;
}

/* =============================================================================
   FOCUS & ACCESSIBILITY
   ============================================================================= */

/* Focus ring */
*:focus {
    outline: none;
    border: 2px solid @{ring};
}

/* Disabled state */
*:disabled {
    color: @{muted_fg};
    background-color: @{muted};
}

/* =============================================================================
   SIDEBAR & NAVIGATION
   ============================================================================= */

/* Sidebar panels */
QWidget.sidebar {
    background-color: @{sidebar};
    color: @{sidebar_fg};
    border-right: 1px solid @{sidebar_border};
}

QPushButton.sidebar-primary {
    background-color: @{sidebar_primary};
    color: @{sidebar_primary_fg};
    border: none;
    border-radius: @{radius_md}px;
    padding: 8px 16px;
    font-weight: 500;
    margin: 2px;
}

QPushButton.sidebar-primary:hover {
    background-color: @{sidebar_accent};
    color: @{sidebar_accent_fg};
}

QPushButton.sidebar-accent {
    background-color: @{sidebar_accent};
    color: @{sidebar_accent_fg};
    border: none;
    border-radius: @{radius_md}px;
    padding: 6px 12px;
    margin: 2px;
}

QPushButton.sidebar-accent:hover {
    background-color: @{sidebar_primary};
    color: @{sidebar_primary_fg};
}

/* =============================================================================
   CHARTS & VISUALIZATIONS
   ============================================================================= */

/* Chart containers */
QWidget.chart-container {
    background-color: @{card};
    border: 1px solid @{border};
    border-radius: @{radius_md}px;
    padding: 8px;
}

/* Chart legend items */
QLabel.chart-legend {
    color: @{foreground};
    font-size: 10pt;
    padding: 2px 4px;
}

/* =============================================================================
   UTILITY CLASSES
   ============================================================================= */

/* Spacing utilities */
.spacing-small { margin: 4px; }
.spacing-medium { margin: 8px; }
.spacing-large { margin: 16px; }

.padding-small { padding: 4px; }
.padding-medium { padding: 8px; }
.padding-large { padding: 16px; }

/* Text utilities */
.text-center { text-align: center; }
.text-left { text-align: left; }
.text-right { text-align: right; }

.text-muted { color: @{muted_fg}; }
.text-primary { color: @{primary}; }
.text-accent { color: @{accent}; }
.text-destructive { color: @{destructive}; }

/* Border utilities */
.border { border: 1px solid @{border}; }
.border-primary { border: 1px solid @{primary}; }
.border-accent { border: 1px solid @{accent}; }
.border-destructive { border: 1px solid @{destructive}; }

/* Background utilities */
.bg-card { background-color: @{card}; }
.bg-muted { background-color: @{muted}; }
.bg-primary { background-color: @{primary}; }
.bg-accent { background-color: @{accent}; }
