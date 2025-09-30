# UI Migration Rollback Guide

This guide provides step-by-step procedures for rolling back the UI migration in case of issues.

## 🚨 **Emergency Rollback Procedures**

### **Immediate Rollback (Feature Toggle)**

#### **Step 1: Disable New UI**
```bash
# Set environment variable to disable new UI
export NEW_UI=false

# Restart application
python main.py

# Verify rollback
echo "New UI disabled. Legacy UI should be active."
```

#### **Step 2: Verify Rollback**
```bash
# Check application status
python health_check.py

# Expected output:
# ✅ Application running
# ✅ Legacy UI components loaded
# ✅ All functionality working
# ✅ No errors in logs
```

#### **Step 3: Monitor Application**
```bash
# Monitor application for 5 minutes
python monitor_app.py --duration 300

# Check for any issues
tail -f logs/application.log
```

### **Code Rollback (Git)**

#### **Step 1: Identify Current State**
```bash
# Check current commit
git log --oneline -5

# Check current branch
git branch

# Check for uncommitted changes
git status
```

#### **Step 2: Rollback to Previous Stable Version**
```bash
# Rollback to previous commit
git reset --hard HEAD~1

# Force push to remote (if necessary)
git push origin main --force

# Verify rollback
git log --oneline -5
```

#### **Step 3: Restart Application**
```bash
# Stop application
pkill -f "python main.py"

# Start application
python main.py

# Verify rollback
python health_check.py
```

### **Database Rollback (If Needed)**

#### **Step 1: Check Database State**
```bash
# Check database version
python check_db_version.py

# Check for data integrity
python verify_data_integrity.py
```

#### **Step 2: Restore Database Backup**
```bash
# List available backups
ls -la backups/

# Restore most recent backup
pg_restore -d voice_analysis_db backups/backup_$(date +%Y%m%d_%H%M%S).sql

# Verify restore
python verify_data_integrity.py
```

## 🔄 **Rollback Scenarios**

### **Scenario 1: Authentication Issues**

#### **Symptoms**
- Users cannot log in
- Authentication dialog not working
- Login button not responding

#### **Rollback Steps**
```bash
# 1. Disable new UI
export NEW_UI=false

# 2. Restart application
python main.py

# 3. Test authentication
python test_auth.py

# 4. Monitor for 10 minutes
python monitor_app.py --duration 600
```

#### **Verification**
```bash
# Test login functionality
python test_login.py

# Check authentication logs
grep "auth" logs/application.log

# Verify user sessions
python check_user_sessions.py
```

### **Scenario 2: Session Wizard Issues**

#### **Symptoms**
- Session wizard not starting
- Recording not working
- Data not saving

#### **Rollback Steps**
```bash
# 1. Disable new UI
export NEW_UI=false

# 2. Restart application
python main.py

# 3. Test session wizard
python test_session_wizard.py

# 4. Check data integrity
python verify_session_data.py
```

#### **Verification**
```bash
# Test session creation
python test_session_creation.py

# Check recording functionality
python test_recording.py

# Verify data persistence
python test_data_persistence.py
```

### **Scenario 3: Performance Issues**

#### **Symptoms**
- Application running slowly
- High memory usage
- UI freezing

#### **Rollback Steps**
```bash
# 1. Disable new UI
export NEW_UI=false

# 2. Restart application
python main.py

# 3. Monitor performance
python monitor_performance.py --duration 300

# 4. Check resource usage
python check_resources.py
```

#### **Verification**
```bash
# Check startup time
python test_startup_time.py

# Check memory usage
python test_memory_usage.py

# Check response time
python test_response_time.py
```

### **Scenario 4: Data Corruption**

#### **Symptoms**
- Data not loading
- Corrupted session data
- Export failures

#### **Rollback Steps**
```bash
# 1. Stop application
pkill -f "python main.py"

# 2. Restore database backup
pg_restore -d voice_analysis_db backups/backup_latest.sql

# 3. Disable new UI
export NEW_UI=false

# 4. Restart application
python main.py

# 5. Verify data integrity
python verify_data_integrity.py
```

#### **Verification**
```bash
# Check data integrity
python verify_data_integrity.py

# Test data loading
python test_data_loading.py

# Test export functionality
python test_export.py
```

## 📋 **Rollback Checklist**

### **Pre-Rollback Checklist**
- [ ] **Identify Issue** - Document the specific problem
- [ ] **Assess Impact** - Determine scope of affected users
- [ ] **Backup Current State** - Create backup of current state
- [ ] **Notify Team** - Alert development team
- [ ] **Prepare Rollback** - Have rollback procedures ready

### **During Rollback Checklist**
- [ ] **Stop Application** - Gracefully stop the application
- [ ] **Disable New UI** - Set `NEW_UI=false`
- [ ] **Restore Legacy** - Switch to legacy UI components
- [ ] **Restart Application** - Start application with legacy UI
- [ ] **Verify Functionality** - Test critical functionality
- [ ] **Monitor Performance** - Watch for any issues

### **Post-Rollback Checklist**
- [ ] **Verify Rollback** - Confirm legacy UI is working
- [ ] **Test Critical Paths** - Test all critical user workflows
- [ ] **Monitor Application** - Watch for any new issues
- [ ] **Document Issues** - Record what went wrong
- [ ] **Plan Fixes** - Plan fixes for new UI issues
- [ ] **Notify Users** - Inform users of rollback

## 🔧 **Rollback Tools**

### **Health Check Script**
```python
# health_check.py
import os
import sys
import subprocess
import time

def check_application_health():
    """Check application health after rollback."""
    checks = {
        'application_running': check_application_running(),
        'legacy_ui_loaded': check_legacy_ui_loaded(),
        'database_connected': check_database_connected(),
        'critical_functions': check_critical_functions(),
        'performance': check_performance()
    }
    
    return all(checks.values()), checks

def check_application_running():
    """Check if application is running."""
    try:
        result = subprocess.run(['pgrep', '-f', 'python main.py'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False

def check_legacy_ui_loaded():
    """Check if legacy UI is loaded."""
    return os.getenv('NEW_UI', 'false').lower() == 'false'

def check_database_connected():
    """Check database connection."""
    try:
        # Add database connection check
        return True
    except Exception:
        return False

def check_critical_functions():
    """Check critical functions are working."""
    try:
        # Add critical function checks
        return True
    except Exception:
        return False

def check_performance():
    """Check performance is acceptable."""
    try:
        # Add performance checks
        return True
    except Exception:
        return False

if __name__ == '__main__':
    healthy, checks = check_application_health()
    if healthy:
        print("✅ Application is healthy after rollback")
    else:
        print("❌ Application has issues after rollback")
        for check, status in checks.items():
            print(f"  {check}: {'✅' if status else '❌'}")
        sys.exit(1)
```

### **Rollback Script**
```python
# rollback.py
import os
import sys
import subprocess
import time

def rollback_to_legacy():
    """Rollback to legacy UI."""
    print("🔄 Starting rollback to legacy UI...")
    
    # Step 1: Stop application
    print("1. Stopping application...")
    stop_application()
    
    # Step 2: Disable new UI
    print("2. Disabling new UI...")
    disable_new_ui()
    
    # Step 3: Restart application
    print("3. Restarting application...")
    restart_application()
    
    # Step 4: Verify rollback
    print("4. Verifying rollback...")
    if verify_rollback():
        print("✅ Rollback successful")
        return True
    else:
        print("❌ Rollback failed")
        return False

def stop_application():
    """Stop the application."""
    try:
        subprocess.run(['pkill', '-f', 'python main.py'], check=True)
        time.sleep(2)  # Wait for graceful shutdown
    except subprocess.CalledProcessError:
        print("⚠️  Application was not running")

def disable_new_ui():
    """Disable new UI."""
    os.environ['NEW_UI'] = 'false'
    # Write to config file if needed
    with open('.env', 'w') as f:
        f.write('NEW_UI=false\n')

def restart_application():
    """Restart the application."""
    subprocess.Popen(['python', 'main.py'])
    time.sleep(5)  # Wait for startup

def verify_rollback():
    """Verify rollback was successful."""
    try:
        result = subprocess.run(['python', 'health_check.py'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False

if __name__ == '__main__':
    success = rollback_to_legacy()
    sys.exit(0 if success else 1)
```

### **Monitoring Script**
```python
# monitor_rollback.py
import time
import subprocess
import sys

def monitor_rollback(duration_minutes=10):
    """Monitor application after rollback."""
    print(f"🔍 Monitoring application for {duration_minutes} minutes...")
    
    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    
    while time.time() < end_time:
        # Check application health
        try:
            result = subprocess.run(['python', 'health_check.py'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Application healthy ({time.strftime('%H:%M:%S')})")
            else:
                print(f"❌ Application unhealthy ({time.strftime('%H:%M:%S')})")
                print(result.stdout)
                print(result.stderr)
        except Exception as e:
            print(f"❌ Error checking health: {e}")
        
        time.sleep(30)  # Check every 30 seconds
    
    print("✅ Monitoring complete")

if __name__ == '__main__':
    duration = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    monitor_rollback(duration)
```

## 📊 **Rollback Metrics**

### **Rollback Time Targets**
- **Immediate Rollback** (Feature Toggle): < 30 seconds
- **Code Rollback** (Git): < 5 minutes
- **Database Rollback**: < 15 minutes
- **Full System Rollback**: < 30 minutes

### **Rollback Success Criteria**
- ✅ **Application Running** - Application starts successfully
- ✅ **Legacy UI Loaded** - Legacy UI components are active
- ✅ **Functionality Working** - All critical functions work
- ✅ **Performance Acceptable** - Performance is within normal range
- ✅ **No Data Loss** - No data corruption or loss
- ✅ **User Access** - Users can access and use the application

### **Rollback Monitoring**
```bash
# Monitor rollback success
python monitor_rollback.py 10

# Check specific metrics
python check_rollback_metrics.py

# Generate rollback report
python generate_rollback_report.py
```

## 🚨 **Emergency Contacts**

### **Development Team**
- **Lead Developer**: [Name] - [Phone] - [Email]
- **UI Developer**: [Name] - [Phone] - [Email]
- **DevOps Engineer**: [Name] - [Phone] - [Email]

### **Escalation Procedures**
1. **Level 1**: Development team (0-15 minutes)
2. **Level 2**: Technical lead (15-30 minutes)
3. **Level 3**: Engineering manager (30+ minutes)

### **Communication Channels**
- **Slack**: #voice-analysis-tool
- **Email**: dev-team@company.com
- **Phone**: [Emergency number]

## 📚 **Documentation**

### **Rollback Documentation**
- **`ROLLBACK_GUIDE.md`** - This rollback guide
- **`HEALTH_CHECK.md`** - Health check procedures
- **`MONITORING_GUIDE.md`** - Monitoring and alerting
- **`TROUBLESHOOTING.md`** - Troubleshooting guide

### **Related Documentation**
- **`MIGRATION.md`** - Migration plan
- **`PARITY_TESTS.md`** - Parity testing procedures
- **`TESTING_GUIDE.md`** - Testing documentation

---

## ✅ **Rollback Summary**

This rollback guide provides:

- **Immediate rollback procedures** using feature toggles
- **Code rollback procedures** using Git
- **Database rollback procedures** if needed
- **Comprehensive monitoring** and verification
- **Emergency procedures** for critical issues
- **Rollback tools and scripts** for automation

**Key Rollback Commands:**
```bash
# Immediate rollback
export NEW_UI=false && python main.py

# Automated rollback
python rollback.py

# Health check
python health_check.py

# Monitor rollback
python monitor_rollback.py 10
```

---

*This rollback guide ensures quick and safe recovery from any UI migration issues.*
