# AuthenticationDialog QA Checklist

## Overview
This checklist ensures the AuthenticationDialog meets accessibility, usability, and platform standards. Run through each section systematically to verify all features work correctly.

---

## 🔍 **Accessibility & Navigation**

### Tab Order & Keyboard Navigation
- [ ] **Tab through all interactive elements** in logical order:
  - [ ] Email input field
  - [ ] Password input field  
  - [ ] Show/Hide password button
  - [ ] "Keep me signed in" checkbox
  - [ ] "Try demo mode" link
  - [ ] More… button
  - [ ] Cancel button
  - [ ] Sign In button

### Keyboard Shortcuts
- [ ] **Enter key** in email field moves focus to password field
- [ ] **Enter key** in password field triggers login attempt
- [ ] **Tab/Shift+Tab** navigates between fields correctly
- [ ] **Escape key** closes dialog (Cancel behavior)
- [ ] **Space/Enter** activates buttons when focused

### Screen Reader Support
- [ ] **Accessible names** are announced correctly:
  - [ ] "Email input field" for email field
  - [ ] "Password input field" for password field
  - [ ] "Keep me signed in checkbox" for checkbox
  - [ ] "Try demo mode button" for demo link
  - [ ] "Sign in button" for primary action
  - [ ] "Cancel button" for cancel action
- [ ] **Accessible descriptions** provide context:
  - [ ] "Enter your work email to sign in"
  - [ ] "Enter your password (minimum 8 characters)"
  - [ ] "Try the application without creating an account"
- [ ] **Error messages** are announced when they appear
- [ ] **Form validation state** is communicated to screen readers

---

## 🖥️ **Platform Conventions**

### Button Order by OS
- [ ] **macOS**: Cancel | Sign In (primary on right)
- [ ] **Windows/Linux**: Sign In | Cancel (primary on left)
- [ ] **Button spacing** is appropriate for platform
- [ ] **Button styling** matches platform conventions

### Dialog Style
- [ ] **macOS**: Sheet-style dialog (Qt::Sheet)
- [ ] **Windows/Linux**: Standard dialog (Qt::Dialog)
- [ ] **Window flags** are set correctly for platform

### Font & Spacing
- [ ] **macOS**: 13pt base font, generous spacing (20px margins)
- [ ] **Windows/Linux**: 10pt base font, compact spacing (16px margins)
- [ ] **Font family** uses platform-appropriate system fonts
- [ ] **Border radius** matches platform conventions

---

## 🎨 **Visual Design & Theming**

### Light Mode Appearance
- [ ] **Background**: Clean white (#FFFFFF)
- [ ] **Text**: Dark gray (#1D1D1F)
- [ ] **Borders**: Light gray (#D1D5DB)
- [ ] **Accent color**: Blue (#007AFF)
- [ ] **Error color**: Red (#DC2626)
- [ ] **Icons**: Standard QStyle icons visible and clear

### Dark Mode Appearance
- [ ] **Background**: Dark gray (#1C1C1E)
- [ ] **Text**: White (#FFFFFF)
- [ ] **Borders**: Medium gray (#3A3A3C)
- [ ] **Accent color**: Blue (#007AFF)
- [ ] **Error color**: Red (#FF453A)
- [ ] **Icons**: Visible and properly contrasted

### Theme Switching
- [ ] **Automatic detection** of system dark/light mode
- [ ] **Smooth transition** when switching themes
- [ ] **All elements** update color scheme correctly
- [ ] **No visual artifacts** during theme changes

---

## ✅ **Form Validation & Error States**

### Email Validation
- [ ] **Invalid formats** show error helper:
  - [ ] "test" → "Enter a valid email address"
  - [ ] "test@" → "Enter a valid email address"
  - [ ] "test@.com" → "Enter a valid email address"
- [ ] **Valid email** clears error helper
- [ ] **Real-time validation** as user types
- [ ] **2px red border** on invalid email field
- [ ] **Red background tint** on invalid field

### Password Validation
- [ ] **Short passwords** show error helper:
  - [ ] "123" → "Password must be at least 8 characters"
  - [ ] "abc" → "Password must be at least 8 characters"
- [ ] **8+ character passwords** clear error helper
- [ ] **Real-time validation** as user types
- [ ] **2px red border** on invalid password field
- [ ] **Red background tint** on invalid field

### Form State Management
- [ ] **Login button disabled** when form invalid
- [ ] **Login button enabled** when both fields valid
- [ ] **Error helpers clear** when fields become valid
- [ ] **General error message** shows for login failures
- [ ] **All errors clear** when form becomes valid

---

## 🎭 **Demo Mode & Interactions**

### Demo Mode Link
- [ ] **Text**: "Try demo mode (no account required)"
- [ ] **Styling**: Ghost button style (flat appearance)
- [ ] **Position**: Below password field
- [ ] **Accessibility**: Proper accessible name and description

### Demo Mode Behavior
- [ ] **Click triggers** non-modal information note
- [ ] **Note content**: "Demo mode stores data locally and may disable some features."
- [ ] **Auto-close**: Note disappears after 3 seconds
- [ ] **Non-modal**: Note doesn't block other interactions
- [ ] **Authentication success**: Emits "demo_user" signal
- [ ] **Dialog closes** after demo mode activation

### More Menu
- [ ] **"More…" button** is visible in footer
- [ ] **Click shows** context menu or additional options
- [ ] **Positioning**: Left side of footer
- [ ] **Styling**: Subtle appearance

---

## 📏 **Responsive Design & Scaling**

### Window Resizing
- [ ] **Minimum size**: 480x400 (Windows/Linux) or 520x420 (macOS)
- [ ] **Maximum size**: 800x600
- [ ] **Content alignment** maintained during resize
- [ ] **No text clipping** at any size
- [ ] **Form layout** adapts to width changes

### High DPI Scaling (125%)
- [ ] **Text remains readable** at 125% scaling
- [ ] **Icons scale** appropriately
- [ ] **Spacing proportions** maintained
- [ ] **No UI elements** become too small or large
- [ ] **Form fields** remain usable

### Content Overflow
- [ ] **Long email addresses** don't break layout
- [ ] **Error messages** wrap properly
- [ ] **Tab content** fits within dialog bounds
- [ ] **Scrollbars** appear if needed (though not expected)

---

## 📝 **Copy & Content Quality**

### Tone & Consistency
- [ ] **Professional tone** throughout
- [ ] **No emojis** in interface text
- [ ] **Consistent terminology** (e.g., "Sign In" vs "Login")
- [ ] **Clear, actionable** error messages
- [ ] **Concise labels** and descriptions

### Specific Copy Checks
- [ ] **Title**: "Secure sign-in"
- [ ] **Subtitle**: "Authenticate to use Voice Analysis Tool"
- [ ] **Email label**: "Email:"
- [ ] **Email tooltip**: "Use your work email"
- [ ] **Password tooltip**: "Minimum 8 characters"
- [ ] **Demo button**: "Try demo mode (no account required)"
- [ ] **Error messages**: Short and actionable

### Localization Readiness
- [ ] **No hardcoded strings** in layout code
- [ ] **All text** uses proper labels/QLabel
- [ ] **Tooltips** are properly set
- [ ] **Accessible names** are descriptive

---

## 🎬 **Animations & Interactions**

### Shake Animation
- [ ] **Triggers** on authentication failure
- [ ] **Duration**: 150ms (light shake)
- [ ] **Smooth motion** with proper easing
- [ ] **Returns to original position**
- [ ] **Focus returns** to password field
- [ ] **Password text selected** after animation

### Visual Feedback
- [ ] **Button hover states** work correctly
- [ ] **Focus indicators** are visible
- [ ] **Field focus** shows proper styling
- [ ] **Error state transitions** are smooth
- [ ] **Loading states** (if any) are clear

---

## 🔧 **Technical Verification**

### Performance
- [ ] **Dialog opens** quickly (< 200ms)
- [ ] **Validation** responds immediately
- [ ] **Animations** are smooth (60fps)
- [ ] **No memory leaks** during repeated use
- [ ] **Theme loading** doesn't cause delays

### Error Handling
- [ ] **Invalid input** handled gracefully
- [ ] **Network errors** (if applicable) show proper messages
- [ ] **Theme file missing** falls back to basic styling
- [ ] **Platform detection** works correctly
- [ ] **No crashes** during normal use

### Integration
- [ ] **Signals emit** correctly (authentication_successful, authentication_failed)
- [ ] **Dialog result** returns properly (Accepted/Rejected)
- [ ] **Parent window** interaction works
- [ ] **Modal behavior** functions correctly

---

## 📋 **Final Sign-off**

### Complete Feature Set
- [ ] **All validation** features working
- [ ] **All animations** functioning
- [ ] **All accessibility** features implemented
- [ ] **All platform conventions** followed
- [ ] **All error states** handled

### User Experience
- [ ] **Intuitive** for new users
- [ ] **Efficient** for returning users
- [ ] **Accessible** for users with disabilities
- [ ] **Consistent** across platforms
- [ ] **Professional** appearance and behavior

### Quality Assurance
- [ ] **No visual bugs** or glitches
- [ ] **No functional issues** or crashes
- [ ] **Performance** meets requirements
- [ ] **Code quality** is maintainable
- [ ] **Documentation** is complete

---

## 🚀 **Quick Test Commands**

```bash
# Test the dialog
python3 ui/authentication_dialog.py

# Test with main application
python3 main.py

# Test platform detection
python3 -c "from ui.platform import get_platform_info; print(get_platform_info())"
```

---

**Last Updated**: $(date)  
**Version**: 1.0  
**Platforms**: macOS, Windows, Linux  
**Tested By**: [Name]  
**Status**: [ ] Passed [ ] Failed [ ] Needs Review
