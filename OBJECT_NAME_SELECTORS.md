# ObjectName Selectors for Testing

This document lists all the objectName selectors that have been added to the GUI widgets for testing purposes. These selectors allow tests to reliably find and interact with specific widgets.

## Authentication Dialog (`ui/authentication_dialog.py`)

### Input Fields
- `emailInput` - Email input field
- `passwordInput` - Password input field
- `dataPathInput` - Data storage path input field

### Buttons
- `loginButton` - Sign in button
- `cancelButton` - Cancel button
- `demoLinkButton` - Demo mode link button
- `showPasswordButton` - Show/hide password toggle button
- `changeDataPathButton` - Change data location button

### Tabs
- `tabWidget` - Main tab widget container
- `tabLogin` - Login tab widget
- `tabSecurity` - Security tab widget
- `tabData` - Data location tab widget

### Other Widgets
- `passwordRulesText` - Password requirements text display
- `autoSignoutCheckbox` - Auto sign-out checkbox
- `storageInfoText` - Storage information text

## Main Window (`ui/main_window.py`)

### Main Container
- `mainTabWidget` - Main tab widget container

### Toolbar Buttons
- `recordButton` - Record button
- `stopButton` - Stop recording button
- `playButton` - Play button
- `pauseButton` - Pause button
- `analyzeButton` - Analyze button
- `sessionWizardButton` - Session wizard button
- `securityButton` - Security button
- `researchModeButton` - Research mode toggle button

### Settings Tab Input Fields
- `patientNameInput` - Patient name input field
- `patientIdInput` - Patient ID input field
- `defaultPathInput` - Default file path input field

### Settings Tab Buttons
- `newSessionButton` - New session button
- `saveSessionButton` - Save session button
- `loadSessionButton` - Load session button
- `exportCsvButton` - Export CSV button
- `exportPdfButton` - Export PDF button
- `exportJsonButton` - Export JSON button
- `browsePathButton` - Browse path button
- `refreshStatsButton` - Refresh stats button
- `clearCacheButton` - Clear cache button
- `exportPerformanceButton` - Export performance button

### Clinical Visualization Tab
- `generateClinicalSummaryButton` - Generate clinical summary button
- `generateProgressReportButton` - Generate progress report button
- `exportClinicalDataButton` - Export clinical data button
- `clinicalPatientIdInput` - Clinical patient ID input field
- `loadPatientButton` - Load patient button
- `startClinicalSessionButton` - Start clinical session button
- `endClinicalSessionButton` - End clinical session button

## Research Mode Widget (`ui/research_mode_widget.py`)

### Buttons
- `researchAnalyzeButton` - Research analyze button
- `researchClearButton` - Research clear results button

## Realtime Audio Widget (`ui/realtime_audio_widget.py`)

### Buttons
- `realtimeRecordButton` - Realtime recording button
- `realtimeStopButton` - Realtime stop button

## Therapeutic Interface (`ui/therapeutic_interface.py`)

### Buttons
- `therapeuticRecordButton` - Therapeutic recording button
- `therapeuticStopButton` - Therapeutic stop button
- `therapeuticPauseButton` - Therapeutic pause button

## Usage in Tests

These objectName selectors can be used in pytest-qt tests to find and interact with widgets:

```python
def test_login_dialog(qtbot):
    dialog = AuthenticationDialog()
    qtbot.addWidget(dialog)
    
    # Find widgets by objectName
    email_input = dialog.findChild(QLineEdit, "emailInput")
    password_input = dialog.findChild(QLineEdit, "passwordInput")
    login_button = dialog.findChild(QPushButton, "loginButton")
    
    # Interact with widgets
    qtbot.keyClicks(email_input, "test@example.com")
    qtbot.keyClicks(password_input, "password123")
    qtbot.mouseClick(login_button, Qt.LeftButton)
```

## Notes

- All objectName values are unique across the application
- ObjectName selectors are set immediately after widget construction
- The naming convention follows camelCase for consistency
- Widgets are grouped by functionality (e.g., `therapeutic*`, `realtime*`, `research*`)
- Input fields are suffixed with `Input`
- Buttons are suffixed with `Button`
- Tabs are prefixed with `tab`
