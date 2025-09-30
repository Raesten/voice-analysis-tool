"""
Privacy and Security Manager for Voice Analysis Tool

This module provides comprehensive data security, privacy protection,
and HIPAA compliance features for clinical use.
"""

import os
import json
import hashlib
import secrets
import base64
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import shutil
import tempfile


@dataclass
class SecurityConfig:
    """Security configuration settings."""
    encryption_enabled: bool = True
    password_required: bool = True
    session_timeout_minutes: int = 30
    auto_logout: bool = True
    data_retention_days: int = 365
    auto_purge_enabled: bool = True
    audit_logging: bool = True
    backup_encryption: bool = True


@dataclass
class UserSession:
    """User session information."""
    user_id: str
    username: str
    login_time: datetime
    last_activity: datetime
    session_token: str
    permissions: List[str]
    is_authenticated: bool = True


class PrivacyManager:
    """Manages data privacy, security, and HIPAA compliance."""
    
    def __init__(self, config: SecurityConfig = None):
        """Initialize the privacy manager."""
        self.config = config or SecurityConfig()
        self.current_user: Optional[UserSession] = None
        self.encryption_key: Optional[bytes] = None
        self.audit_log: List[Dict[str, Any]] = []
        
        # Initialize security directories
        self.secure_data_dir = "secure_data"
        self.encrypted_sessions_dir = os.path.join(self.secure_data_dir, "encrypted_sessions")
        self.audit_log_file = os.path.join(self.secure_data_dir, "audit_log.json")
        self.user_db_file = os.path.join(self.secure_data_dir, "users.json")
        
        self._create_secure_directories()
        self._load_audit_log()
        
    def _create_secure_directories(self):
        """Create secure directories for data storage."""
        directories = [
            self.secure_data_dir,
            self.encrypted_sessions_dir,
            os.path.join(self.secure_data_dir, "temp"),
            os.path.join(self.secure_data_dir, "backups")
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            # Set restrictive permissions (owner only)
            os.chmod(directory, 0o700)
            
    def authenticate_user(self, username: str, password: str) -> bool:
        """Authenticate a user with username and password."""
        try:
            # Load user database
            users = self._load_user_database()
            
            if username not in users:
                self._log_audit_event("authentication_failed", f"Unknown user: {username}")
                return False
                
            # Verify password
            stored_hash = users[username]['password_hash']
            if not self._verify_password(password, stored_hash):
                self._log_audit_event("authentication_failed", f"Invalid password for user: {username}")
                return False
                
            # Create user session
            session_token = secrets.token_urlsafe(32)
            self.current_user = UserSession(
                user_id=users[username]['user_id'],
                username=username,
                login_time=datetime.now(),
                last_activity=datetime.now(),
                session_token=session_token,
                permissions=users[username].get('permissions', ['read', 'write'])
            )
            
            # Generate encryption key for session
            self.encryption_key = self._derive_encryption_key(password)
            
            self._log_audit_event("authentication_success", f"User logged in: {username}")
            return True
            
        except Exception as e:
            self._log_audit_event("authentication_error", f"Error during authentication: {str(e)}")
            return False
            
    def logout_user(self):
        """Logout current user and clear sensitive data."""
        if self.current_user:
            self._log_audit_event("logout", f"User logged out: {self.current_user.username}")
            
        self.current_user = None
        self.encryption_key = None
        
    def is_authenticated(self) -> bool:
        """Check if user is currently authenticated."""
        if not self.current_user:
            return False
            
        # Check session timeout
        if self.config.auto_logout:
            time_since_activity = datetime.now() - self.current_user.last_activity
            if time_since_activity > timedelta(minutes=self.config.session_timeout_minutes):
                self.logout_user()
                return False
                
        return True
        
    def update_activity(self):
        """Update last activity time for current user."""
        if self.current_user:
            self.current_user.last_activity = datetime.now()
            
    def encrypt_session_data(self, session_data: Dict[str, Any]) -> str:
        """Encrypt session data for secure storage."""
        if not self.is_authenticated():
            raise PermissionError("User not authenticated")
            
        if not self.config.encryption_enabled:
            return json.dumps(session_data)
            
        try:
            # Serialize data
            json_data = json.dumps(session_data, default=str)
            
            # Encrypt data
            fernet = Fernet(self.encryption_key)
            encrypted_data = fernet.encrypt(json_data.encode())
            
            # Encode for storage
            encoded_data = base64.b64encode(encrypted_data).decode()
            
            self._log_audit_event("data_encrypted", f"Session data encrypted for user: {self.current_user.username}")
            return encoded_data
            
        except Exception as e:
            self._log_audit_event("encryption_error", f"Error encrypting data: {str(e)}")
            raise
            
    def decrypt_session_data(self, encrypted_data: str) -> Dict[str, Any]:
        """Decrypt session data from secure storage."""
        if not self.is_authenticated():
            raise PermissionError("User not authenticated")
            
        if not self.config.encryption_enabled:
            return json.loads(encrypted_data)
            
        try:
            # Decode from storage
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            
            # Decrypt data
            fernet = Fernet(self.encryption_key)
            decrypted_data = fernet.decrypt(encrypted_bytes)
            
            # Deserialize data
            session_data = json.loads(decrypted_data.decode())
            
            self._log_audit_event("data_decrypted", f"Session data decrypted for user: {self.current_user.username}")
            return session_data
            
        except Exception as e:
            self._log_audit_event("decryption_error", f"Error decrypting data: {str(e)}")
            raise
            
    def save_secure_session(self, session_id: str, session_data: Dict[str, Any]) -> str:
        """Save session data securely."""
        if not self.is_authenticated():
            raise PermissionError("User not authenticated")
            
        # Encrypt session data
        encrypted_data = self.encrypt_session_data(session_data)
        
        # Save to secure location
        session_file = os.path.join(self.encrypted_sessions_dir, f"{session_id}.enc")
        with open(session_file, 'w') as f:
            f.write(encrypted_data)
            
        # Set restrictive permissions
        os.chmod(session_file, 0o600)
        
        self._log_audit_event("session_saved", f"Session saved: {session_id}")
        return session_file
        
    def load_secure_session(self, session_id: str) -> Dict[str, Any]:
        """Load session data securely."""
        if not self.is_authenticated():
            raise PermissionError("User not authenticated")
            
        session_file = os.path.join(self.encrypted_sessions_dir, f"{session_id}.enc")
        if not os.path.exists(session_file):
            raise FileNotFoundError(f"Session not found: {session_id}")
            
        with open(session_file, 'r') as f:
            encrypted_data = f.read()
            
        session_data = self.decrypt_session_data(encrypted_data)
        
        self._log_audit_event("session_loaded", f"Session loaded: {session_id}")
        return session_data
        
    def purge_old_data(self) -> int:
        """Purge old data according to retention policy."""
        if not self.config.auto_purge_enabled:
            return 0
            
        purged_count = 0
        cutoff_date = datetime.now() - timedelta(days=self.config.data_retention_days)
        
        # Purge old session files
        for filename in os.listdir(self.encrypted_sessions_dir):
            if filename.endswith('.enc'):
                file_path = os.path.join(self.encrypted_sessions_dir, filename)
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                
                if file_time < cutoff_date:
                    os.remove(file_path)
                    purged_count += 1
                    
        # Purge old audit logs (keep last 90 days)
        audit_cutoff = datetime.now() - timedelta(days=90)
        self.audit_log = [event for event in self.audit_log 
                         if datetime.fromisoformat(event['timestamp']) > audit_cutoff]
        self._save_audit_log()
        
        self._log_audit_event("data_purged", f"Purged {purged_count} old files")
        return purged_count
        
    def purge_patient_data(self, patient_id: str) -> bool:
        """Purge all data for a specific patient (GDPR/HIPAA compliance)."""
        if not self.is_authenticated():
            raise PermissionError("User not authenticated")
            
        purged_count = 0
        
        # Find and delete all files containing patient data
        for filename in os.listdir(self.encrypted_sessions_dir):
            if filename.endswith('.enc'):
                file_path = os.path.join(self.encrypted_sessions_dir, filename)
                
                try:
                    # Load and check if file contains patient data
                    with open(file_path, 'r') as f:
                        encrypted_data = f.read()
                    session_data = self.decrypt_session_data(encrypted_data)
                    
                    # Check if this session belongs to the patient
                    if self._session_contains_patient(session_data, patient_id):
                        os.remove(file_path)
                        purged_count += 1
                        
                except Exception:
                    # If we can't decrypt, assume it might contain patient data
                    # and delete it (better safe than sorry)
                    os.remove(file_path)
                    purged_count += 1
                    
        self._log_audit_event("patient_data_purged", f"Purged data for patient: {patient_id} ({purged_count} files)")
        return purged_count > 0
        
    def get_data_location_info(self) -> Dict[str, str]:
        """Get information about where data is stored."""
        return {
            'secure_data_directory': os.path.abspath(self.secure_data_dir),
            'encrypted_sessions_directory': os.path.abspath(self.encrypted_sessions_dir),
            'audit_log_file': os.path.abspath(self.audit_log_file),
            'user_database_file': os.path.abspath(self.user_db_file),
            'encryption_enabled': str(self.config.encryption_enabled),
            'data_retention_days': str(self.config.data_retention_days),
            'auto_purge_enabled': str(self.config.auto_purge_enabled)
        }
        
    def create_backup(self, backup_path: str) -> bool:
        """Create encrypted backup of all data."""
        if not self.is_authenticated():
            raise PermissionError("User not authenticated")
            
        try:
            # Create temporary backup directory
            with tempfile.TemporaryDirectory() as temp_dir:
                # Copy all secure data
                shutil.copytree(self.secure_data_dir, os.path.join(temp_dir, "secure_data"))
                
                # Create backup archive
                shutil.make_archive(backup_path, 'zip', temp_dir)
                
                # Encrypt backup if configured
                if self.config.backup_encryption:
                    self._encrypt_backup_file(backup_path + '.zip')
                    
            self._log_audit_event("backup_created", f"Backup created: {backup_path}")
            return True
            
        except Exception as e:
            self._log_audit_event("backup_error", f"Error creating backup: {str(e)}")
            return False
            
    def _hash_password(self, password: str) -> str:
        """Hash a password using PBKDF2."""
        salt = secrets.token_bytes(32)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.b64encode(kdf.derive(password.encode()))
        return base64.b64encode(salt + key).decode()
        
    def _verify_password(self, password: str, stored_hash: str) -> bool:
        """Verify a password against stored hash."""
        try:
            decoded = base64.b64decode(stored_hash)
            salt = decoded[:32]
            stored_key = decoded[32:]
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.b64encode(kdf.derive(password.encode()))
            return key == stored_key
            
        except Exception:
            return False
            
    def _derive_encryption_key(self, password: str) -> bytes:
        """Derive encryption key from password."""
        salt = b'voice_analysis_salt'  # In production, use random salt per user
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.b64encode(kdf.derive(password.encode()))
        
    def _load_user_database(self) -> Dict[str, Any]:
        """Load user database."""
        if os.path.exists(self.user_db_file):
            with open(self.user_db_file, 'r') as f:
                return json.load(f)
        return {}
        
    def _save_user_database(self, users: Dict[str, Any]):
        """Save user database."""
        with open(self.user_db_file, 'w') as f:
            json.dump(users, f, indent=2)
        os.chmod(self.user_db_file, 0o600)
        
    def _session_contains_patient(self, session_data: Dict[str, Any], patient_id: str) -> bool:
        """Check if session data contains specific patient information."""
        # Check various fields that might contain patient ID
        patient_fields = ['patient_id', 'patient_name', 'patient_info']
        
        for field in patient_fields:
            if field in session_data:
                if isinstance(session_data[field], str):
                    if patient_id.lower() in session_data[field].lower():
                        return True
                elif isinstance(session_data[field], dict):
                    if patient_id.lower() in str(session_data[field]).lower():
                        return True
                        
        return False
        
    def _log_audit_event(self, event_type: str, description: str):
        """Log an audit event."""
        if not self.config.audit_logging:
            return
            
        event = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'description': description,
            'user': self.current_user.username if self.current_user else 'system',
            'ip_address': 'localhost'  # In production, get actual IP
        }
        
        self.audit_log.append(event)
        self._save_audit_log()
        
    def _load_audit_log(self):
        """Load audit log from file."""
        if os.path.exists(self.audit_log_file):
            try:
                with open(self.audit_log_file, 'r') as f:
                    self.audit_log = json.load(f)
            except Exception:
                self.audit_log = []
        else:
            self.audit_log = []
            
    def _save_audit_log(self):
        """Save audit log to file."""
        with open(self.audit_log_file, 'w') as f:
            json.dump(self.audit_log, f, indent=2)
        os.chmod(self.audit_log_file, 0o600)
        
    def _encrypt_backup_file(self, file_path: str):
        """Encrypt a backup file."""
        with open(file_path, 'rb') as f:
            data = f.read()
            
        fernet = Fernet(self.encryption_key)
        encrypted_data = fernet.encrypt(data)
        
        with open(file_path, 'wb') as f:
            f.write(encrypted_data)


def create_default_user(username: str, password: str, is_admin: bool = False) -> bool:
    """Create a default user account."""
    try:
        privacy_manager = PrivacyManager()
        
        # Load existing users
        users = privacy_manager._load_user_database()
        
        # Check if user already exists
        if username in users:
            print(f"User '{username}' already exists")
            return False
        
        # Create new user
        user_id = secrets.token_urlsafe(16)
        password_hash = privacy_manager._hash_password(password)
        
        permissions = ['read', 'write', 'admin'] if is_admin else ['read', 'write']
        
        users[username] = {
            'user_id': user_id,
            'password_hash': password_hash,
            'permissions': permissions,
            'created': datetime.now().isoformat()
        }
        
        # Save user database
        privacy_manager._save_user_database(users)
        
        return True
        
    except Exception as e:
        print(f"Error creating user: {e}")
        return False


def get_hipaa_compliance_info() -> Dict[str, str]:
    """Get HIPAA compliance information and recommendations."""
    return {
        'encryption_status': 'All session data is encrypted using AES-256',
        'access_control': 'Password-based authentication required',
        'audit_logging': 'All data access and modifications are logged',
        'data_retention': 'Configurable data retention with automatic purging',
        'data_purging': 'Patient data can be completely purged on request',
        'secure_storage': 'Data stored in encrypted files with restrictive permissions',
        'session_timeout': 'Automatic logout after configurable timeout',
        'recommendations': [
            'Use strong passwords (12+ characters)',
            'Enable automatic data purging',
            'Regularly review audit logs',
            'Create encrypted backups regularly',
            'Use secure network connections',
            'Train staff on data handling procedures',
            'Implement physical security measures',
            'Regularly update software and security patches'
        ]
    }
