# How to Launch Voice Analysis Tool

## Desktop Shortcuts Created

I've created several ways for you to launch the Voice Analysis Tool:

### 1. macOS Application Bundle (Recommended)
- **Location**: `~/Desktop/Voice Analysis Tool.app`
- **How to use**: Double-click the app icon on your desktop
- **Features**: 
  - Looks like a native macOS app
  - Appears in Applications folder
  - Can be added to Dock
  - Proper app bundle structure

### 2. Simple Launcher Script
- **Location**: `~/Desktop/Start Voice Analysis Tool.sh`
- **How to use**: Double-click the script file
- **Features**:
  - Simple shell script
  - Shows console output
  - Easy to modify

### 3. Command Line Launcher
- **Location**: `dist/VoiceAnalysisTool/Launch Voice Analysis Tool.command`
- **How to use**: Double-click the .command file
- **Features**:
  - macOS recognizes .command files
  - Runs in Terminal

## Troubleshooting

### If the app doesn't start:

1. **Check permissions**:
   ```bash
   chmod +x "dist/VoiceAnalysisTool/VoiceAnalysisTool"
   chmod +x "dist/VoiceAnalysisTool/Start Voice Analysis Tool.sh"
   ```

2. **Run from Terminal** to see error messages:
   ```bash
   cd dist/VoiceAnalysisTool
   ./VoiceAnalysisTool
   ```

3. **Check if all files are present**:
   ```bash
   ls -la dist/VoiceAnalysisTool/
   ```

### Common Issues:

1. **"Permission denied"**: Run `chmod +x` on the executable
2. **"File not found"**: Make sure you're in the right directory
3. **App won't open**: Try running from Terminal first to see errors

## Alternative Launch Methods

### Method 1: Direct Execution
```bash
cd /Users/magnusnorregaardandersen/Desktop/test/dist/VoiceAnalysisTool
./VoiceAnalysisTool
```

### Method 2: Using the launcher script
```bash
cd /Users/magnusnorregaardandersen/Desktop/test/dist/VoiceAnalysisTool
./launch.sh
```

### Method 3: From Finder
1. Open Finder
2. Navigate to `dist/VoiceAnalysisTool/`
3. Double-click `VoiceAnalysisTool`

## File Locations

- **Main executable**: `dist/VoiceAnalysisTool/VoiceAnalysisTool`
- **macOS app bundle**: `~/Desktop/Voice Analysis Tool.app`
- **Launcher script**: `~/Desktop/Start Voice Analysis Tool.sh`
- **Command launcher**: `dist/VoiceAnalysisTool/Launch Voice Analysis Tool.command`

## System Requirements

- **macOS**: 10.14 or later
- **RAM**: At least 4GB
- **Storage**: 500MB free space
- **Audio**: Microphone and speakers/headphones

## First Run

When you first run the application:
1. macOS may ask for microphone permissions - click "Allow"
2. The application window should open
3. You can start recording and analyzing voice samples

## Support

If you're still having trouble:
1. Check the console output for error messages
2. Make sure all files are in the correct locations
3. Verify that the executable has proper permissions
4. Try running from Terminal to see detailed error messages

The application is fully packaged and should work without any additional setup!
