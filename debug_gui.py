#!/usr/bin/env python3
"""
Debug script to test GUI startup step by step
"""

import sys
import os
from PyQt5.QtWidgets import QApplication

print("Step 1: Creating QApplication...")
app = QApplication(sys.argv)
print("Step 2: QApplication created")

print("Step 3: Importing core.api...")
from core.api import VoiceAnalysisAPI
print("Step 4: core.api imported successfully")

print("Step 5: Importing newui.app...")
from newui.app import NewUIMainWindow
print("Step 6: newui.app imported successfully")

print("Step 7: Creating NewUIMainWindow...")
window = NewUIMainWindow()
print("Step 8: NewUIMainWindow created")

print("Step 9: Showing window...")
window.show()
print("Step 10: Window shown - GUI should be visible")

print("Step 11: Starting event loop...")
sys.exit(app.exec_())
