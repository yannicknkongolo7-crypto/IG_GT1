import os
import json
import keyring
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)

class CredentialManager:
    """
    Manages Instagram login credentials securely using keyring.
    """
    
    def __init__(self, service_name: str = "instagram_tiktok_agent"):
        self.service_name = service_name
        self.credentials_file = "config/credentials.json"
        
    def save_credentials(self, username: str, password: str) -> bool:
        """
        Save credentials securely using keyring.
        
        Args:
            username: Instagram username
            password: Instagram password
            
        Returns:
            True if saved successfully
        """
        try:
            # Save to keyring (secure system credential storage)
            keyring.set_password(self.service_name, username, password)
            
            # Save username to config file (not password for security)
            self._save_username_config(username)
            
            logger.info(f"Credentials saved securely for {username}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save credentials: {e}")
            return False
    
    def get_credentials(self, username: str = None) -> Optional[Dict[str, str]]:
        """
        Get saved credentials.
        
        Args:
            username: Specific username to get credentials for
            
        Returns:
            Dictionary with username and password or None
        """
        try:
            # If no username provided, try to get the last saved one
            if not username:
                username = self._get_saved_username()
                if not username:
                    return None
            
            # Get password from keyring
            password = keyring.get_password(self.service_name, username)
            if password:
                return {"username": username, "password": password}
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get credentials: {e}")
            return None
    
    def delete_credentials(self, username: str) -> bool:
        """
        Delete saved credentials.
        
        Args:
            username: Username to delete credentials for
            
        Returns:
            True if deleted successfully
        """
        try:
            keyring.delete_password(self.service_name, username)
            self._remove_username_config(username)
            logger.info(f"Credentials deleted for {username}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete credentials: {e}")
            return False
    
    def list_saved_usernames(self) -> list:
        """
        Get list of usernames that have saved credentials.
        
        Returns:
            List of usernames
        """
        try:
            config = self._load_config()
            return config.get("saved_usernames", [])
        except:
            return []
    
    def _save_username_config(self, username: str):
        """Save username to config file."""
        try:
            os.makedirs("config", exist_ok=True)
            config = self._load_config()
            
            if "saved_usernames" not in config:
                config["saved_usernames"] = []
            
            if username not in config["saved_usernames"]:
                config["saved_usernames"].append(username)
            
            # Save the last used username
            config["last_username"] = username
            
            with open(self.credentials_file, 'w') as f:
                json.dump(config, f, indent=2)
                
        except Exception as e:
            logger.warning(f"Could not save username config: {e}")
    
    def _get_saved_username(self) -> Optional[str]:
        """Get the last saved username."""
        try:
            config = self._load_config()
            return config.get("last_username")
        except:
            return None
    
    def _remove_username_config(self, username: str):
        """Remove username from config."""
        try:
            config = self._load_config()
            if "saved_usernames" in config and username in config["saved_usernames"]:
                config["saved_usernames"].remove(username)
            
            if config.get("last_username") == username:
                config["last_username"] = None
            
            with open(self.credentials_file, 'w') as f:
                json.dump(config, f, indent=2)
                
        except Exception as e:
            logger.warning(f"Could not remove username config: {e}")
    
    def _load_config(self) -> Dict:
        """Load credentials config file."""
        try:
            if os.path.exists(self.credentials_file):
                with open(self.credentials_file, 'r') as f:
                    return json.load(f)
            return {}
        except:
            return {}