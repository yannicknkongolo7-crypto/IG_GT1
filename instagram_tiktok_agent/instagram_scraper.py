import os
import time
import json
from typing import List, Dict, Optional
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
from PIL import Image
from .credential_manager import CredentialManager
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InstagramScraper:
    """
    A web scraper for capturing screenshots of Instagram profiles and posts using Playwright.
    """
    
    def __init__(self, headless: bool = True, window_size: tuple = (1080, 1920)):
        """
        Initialize the Instagram scraper.
        
        Args:
            headless: Run browser in headless mode
            window_size: Browser window size (width, height)
        """
        self.headless = headless
        self.window_size = window_size
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.screenshots_dir = "screenshots"
        self.is_logged_in = False
        self.credential_manager = CredentialManager()
        
        # Ensure screenshots directory exists
        os.makedirs(self.screenshots_dir, exist_ok=True)
    
    def setup_browser(self):
        """Set up the Playwright browser with appropriate options."""
        try:
            self.playwright = sync_playwright().start()
            
            # Launch browser with mobile user agent for better Instagram compatibility
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--disable-extensions"
                ]
            )
            
            # Create context with mobile user agent
            self.context = self.browser.new_context(
                viewport={'width': self.window_size[0], 'height': self.window_size[1]},
                user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) "
                          "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Mobile/15E148 Safari/604.1"
            )
            
            # Create page
            self.page = self.context.new_page()
            
            logger.info("Playwright browser initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Playwright browser: {e}")
            raise Exception(f"Could not initialize Playwright browser: {e}")
    
    def close_browser(self):
        """Close the Playwright browser."""
        try:
            if self.page:
                self.page.close()
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            logger.info("Playwright browser closed")
        except Exception as e:
            logger.warning(f"Error closing browser: {e}")
    
    def wait_for_page_load(self, timeout: int = 10):
        """Wait for page to load completely."""
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout * 1000)
            time.sleep(2)  # Additional wait for dynamic content
        except Exception:
            logger.warning("Page load timeout")
    
    def scroll_and_wait(self, pixels: int = 500, wait_time: float = 1.0):
        """Scroll down and wait for content to load."""
        self.page.evaluate(f"window.scrollBy(0, {pixels})")
        time.sleep(wait_time)
    
    def login_manually(self, save_credentials: bool = True) -> bool:
        """
        Open Instagram login page and wait for manual login with enhanced verification.
        
        Args:
            save_credentials: Whether to save credentials after successful login
            
        Returns:
            True if login was successful
        """
        if not self.page:
            self.setup_browser()
        
        try:
            logger.info("Opening Instagram login page...")
            
            # Try different login URLs in case one is blocked
            login_urls = [
                "https://www.instagram.com/accounts/login/",
                "https://www.instagram.com/accounts/login/?source=auth_switcher",
                "https://www.instagram.com/"
            ]
            
            login_loaded = False
            for url in login_urls:
                try:
                    logger.info(f"Trying login URL: {url}")
                    self.page.goto(url, timeout=30000)
                    self.wait_for_page_load()
                    
                    # Check if we're on a login page or already logged in
                    if self._is_on_login_page() or self._check_login_success():
                        login_loaded = True
                        break
                except Exception as e:
                    logger.warning(f"Failed to load {url}: {e}")
                    continue
            
            if not login_loaded:
                logger.error("Could not load Instagram login page")
                return False
            
            # If already logged in, return success
            if self._check_login_success():
                logger.info("Already logged in!")
                self.is_logged_in = True
                return True
            
            logger.info("Login page loaded successfully")
            
            print("\n" + "="*60)
            print("🔐 INSTAGRAM LOGIN")
            print("="*60)
            print("The browser window is now open at Instagram's login page.")
            print("Please:")
            print("1. Enter your Instagram username and password")
            print("2. Complete any 2FA or security challenges")
            print("3. Wait until you see your Instagram feed or main page")
            print("4. Then press ENTER here to continue...")
            print("="*60)
            
            # Wait for user to complete login with periodic checks
            while True:
                try:
                    user_input = input("Press ENTER after you have successfully logged in (or 'q' to quit): ")
                    if user_input.lower() == 'q':
                        return False
                    break
                except KeyboardInterrupt:
                    logger.info("Login cancelled by user")
                    return False
            
            # Give the page a moment to stabilize after user input
            time.sleep(2)
            
            # Enhanced login verification with multiple attempts
            success = False
            for attempt in range(3):
                logger.info(f"Verifying login success (attempt {attempt + 1}/3)...")
                
                if self._check_login_success():
                    success = True
                    break
                
                if attempt < 2:  # Don't wait on the last attempt
                    logger.info("Login verification failed, waiting 2 seconds and trying again...")
                    time.sleep(2)
            
            if success:
                logger.info("Login successful!")
                self.is_logged_in = True
                
                if save_credentials:
                    self._prompt_save_credentials()
                
                return True
            else:
                logger.warning("Login verification failed. You may need to complete additional steps.")
                
                # Give user another chance
                retry = input("\nWould you like to try verification again? The login might have worked but not been detected. (y/N): ")
                if retry.lower() in ['y', 'yes']:
                    time.sleep(3)
                    if self._check_login_success():
                        logger.info("Login successful on retry!")
                        self.is_logged_in = True
                        if save_credentials:
                            self._prompt_save_credentials()
                        return True
                
                return False
                
        except Exception as e:
            logger.error(f"Error during manual login: {e}")
            return False
    
    def _is_on_login_page(self) -> bool:
        """Check if we're currently on Instagram's login page."""
        try:
            current_url = self.page.url
            if 'login' in current_url or 'accounts/login' in current_url:
                return True
            
            # Check for login form elements
            login_indicators = [
                'input[name="username"]',
                'input[aria-label*="username"]',
                'input[placeholder*="username"]',
                'form[method="post"]'
            ]
            
            for selector in login_indicators:
                if self.page.query_selector(selector):
                    return True
            
            return False
        except:
            return False
    
    def login_with_saved_credentials(self, username: str = None) -> bool:
        """
        Login using saved credentials with robust fallback strategies.
        
        Args:
            username: Specific username to use (None for last saved)
            
        Returns:
            True if login was successful
        """
        credentials = self.credential_manager.get_credentials(username)
        if not credentials:
            logger.info("No saved credentials found")
            return False
        
        if not self.page:
            self.setup_browser()
        
        try:
            logger.info(f"Logging in with saved credentials for {credentials['username']}")
            
            # Navigate to login page
            self.page.goto("https://www.instagram.com/accounts/login/")
            self.wait_for_page_load()
            
            # Wait for login form with multiple selectors
            username_selectors = [
                'input[name="username"]',
                'input[aria-label="Phone number, username, or email"]',
                'input[aria-label*="username"]',
                'input[placeholder*="username"]',
                'input[placeholder*="Username"]',
                'input[type="text"]:first-of-type'
            ]
            
            username_input = self._wait_for_any_selector(username_selectors, timeout=15000)
            if not username_input:
                logger.error("Could not find username input field")
                return False
            
            # Clear and enter username
            username_input.click()
            username_input.fill("")  # Clear first
            time.sleep(0.5)
            username_input.type(credentials['username'], delay=50)  # Slow typing to mimic human
            time.sleep(1)
            
            # Find password field with multiple selectors
            password_selectors = [
                'input[name="password"]',
                'input[aria-label="Password"]',
                'input[aria-label*="password"]',
                'input[placeholder*="password"]',
                'input[placeholder*="Password"]',
                'input[type="password"]'
            ]
            
            password_input = self._wait_for_any_selector(password_selectors, timeout=10000)
            if not password_input:
                logger.error("Could not find password input field")
                return False
            
            # Clear and enter password
            password_input.click()
            password_input.fill("")  # Clear first
            time.sleep(0.5)
            password_input.type(credentials['password'], delay=50)  # Slow typing to mimic human
            time.sleep(1)
            
            # Try multiple methods to submit the form
            if not self._submit_login_form():
                logger.error("Could not submit login form")
                return False
            
            # Wait for navigation/response
            logger.info("Waiting for login response...")
            time.sleep(3)
            
            # Check for various post-login scenarios
            login_result = self._handle_login_response()
            
            if login_result == "success":
                logger.info("Automatic login successful!")
                self.is_logged_in = True
                return True
            elif login_result == "challenge":
                print("\n🔐 Additional verification required!")
                print("Please complete any 2FA or security challenges in the browser.")
                input("Press ENTER after completing verification: ")
                
                # Re-check login success after user intervention
                if self._check_login_success():
                    logger.info("Login successful after verification!")
                    self.is_logged_in = True
                    return True
                else:
                    logger.warning("Login still failed after verification")
                    return False
            else:
                logger.warning("Automatic login failed")
                return False
                
        except Exception as e:
            logger.error(f"Error during automatic login: {e}")
            return False
    
    def _wait_for_any_selector(self, selectors: list, timeout: int = 10000):
        """Wait for any of the provided selectors to be available."""
        for selector in selectors:
            try:
                element = self.page.wait_for_selector(selector, timeout=2000)
                if element:
                    logger.info(f"Found element with selector: {selector}")
                    return element
            except:
                continue
        return None
    
    def _submit_login_form(self) -> bool:
        """Try multiple methods to submit the login form."""
        submit_methods = [
            # Method 1: Click submit button by various selectors
            lambda: self._click_submit_button(),
            # Method 2: Press Enter on password field
            lambda: self._submit_with_enter(),
            # Method 3: Submit form programmatically
            lambda: self._submit_form_programmatically()
        ]
        
        for i, method in enumerate(submit_methods, 1):
            try:
                logger.info(f"Trying submit method {i}")
                if method():
                    return True
                time.sleep(1)
            except Exception as e:
                logger.warning(f"Submit method {i} failed: {e}")
                continue
        
        return False
    
    def _click_submit_button(self) -> bool:
        """Try to find and click the submit button with various selectors."""
        submit_selectors = [
            'button[type="submit"]',
            'button:has-text("Log in")',
            'button:has-text("Log In")',
            'button:has-text("Login")',
            'div[role="button"]:has-text("Log in")',
            'div[role="button"]:has-text("Log In")',
            'input[type="submit"]',
            'button[class*="login"]',
            'button[class*="Login"]'
        ]
        
        for selector in submit_selectors:
            try:
                button = self.page.query_selector(selector)
                if button and button.is_visible():
                    button.click()
                    logger.info(f"Clicked submit button: {selector}")
                    return True
            except:
                continue
        return False
    
    def _submit_with_enter(self) -> bool:
        """Submit by pressing Enter on password field."""
        try:
            password_field = self.page.query_selector('input[type="password"]')
            if password_field:
                password_field.press("Enter")
                logger.info("Submitted form with Enter key")
                return True
        except:
            pass
        return False
    
    def _submit_form_programmatically(self) -> bool:
        """Submit form using JavaScript."""
        try:
            # Find form and submit it
            self.page.evaluate("""
                const forms = document.querySelectorAll('form');
                for (let form of forms) {
                    const username = form.querySelector('input[name="username"], input[type="text"]');
                    const password = form.querySelector('input[name="password"], input[type="password"]');
                    if (username && password) {
                        form.submit();
                        return true;
                    }
                }
                return false;
            """)
            logger.info("Submitted form programmatically")
            return True
        except:
            pass
        return False
    
    def _handle_login_response(self) -> str:
        """Handle various responses after login submission."""
        # Wait a bit for any redirects or responses
        time.sleep(2)
        
        # Check for immediate success
        if self._check_login_success():
            return "success"
        
        # Check for challenges/2FA
        if self._check_for_challenges():
            return "challenge"
        
        # Check for errors
        error_messages = self._check_for_login_errors()
        if error_messages:
            logger.warning(f"Login error detected: {error_messages}")
            return "error"
        
        # Wait a bit more and check again
        time.sleep(3)
        if self._check_login_success():
            return "success"
        
        return "failed"
    
    def _check_for_login_errors(self) -> list:
        """Check for login error messages."""
        error_selectors = [
            'text="Sorry, your password was incorrect"',
            'text="The username you entered doesn\'t belong to an account"',
            'text=*"incorrect"',
            'text=*"doesn\'t belong"',
            'text=*"error"',
            '[role="alert"]',
            '.error',
            '[class*="error"]'
        ]
        
        errors = []
        for selector in error_selectors:
            try:
                elements = self.page.query_selector_all(selector)
                for element in elements:
                    if element.is_visible():
                        errors.append(element.text_content())
            except:
                continue
        
        return errors
    
    def _check_login_success(self) -> bool:
        """Check if login was successful by looking for feed elements."""
        try:
            # Look for elements that indicate successful login
            success_selectors = [
                '[data-testid="feed"]',  # Main feed
                'a[href*="/direct/"]',  # Messages link
                'button[aria-label*="New post"]',  # New post button
                'nav[role="navigation"]',  # Navigation bar
                '[data-testid="mobile-nav-bar"]',  # Mobile navigation
                'svg[aria-label="Home"]',  # Home icon
                'svg[aria-label="Search"]',  # Search icon
                'img[alt*="profile picture"]',  # Profile picture
                'button[aria-label*="Profile"]'  # Profile button
            ]
            
            for selector in success_selectors:
                try:
                    element = self.page.query_selector(selector)
                    if element and element.is_visible():
                        logger.info(f"Login success detected with selector: {selector}")
                        return True
                except:
                    continue
            
            # Check current URL
            current_url = self.page.url
            success_urls = ['/feed/', '/accounts/onetap/', 'instagram.com/', '/reels/', '/explore/']
            
            if any(path in current_url for path in success_urls):
                if 'login' not in current_url and 'challenge' not in current_url:
                    logger.info(f"Login success detected from URL: {current_url}")
                    return True
            
            return False
            
        except Exception as e:
            logger.warning(f"Could not verify login status: {e}")
            return False
    
    def _check_for_challenges(self) -> bool:
        """Check if there are any 2FA or security challenges."""
        try:
            challenge_selectors = [
                'input[name="verificationCode"]',  # 2FA code
                'input[placeholder*="security code"]',  # Security code input
                'input[placeholder*="confirmation code"]',  # Confirmation code
                'text="Send Security Code"',  # Security code button
                'text="Send SMS"',  # SMS option
                'text=*"two-factor"',  # 2FA text
                'text=*"verification"',  # Verification text
                'text=*"security code"',  # Security code text
                'text=*"confirmation code"',  # Confirmation code text
                'text=*"authenticate"',  # Authentication text
                '[data-testid="challenge_form"]',  # Challenge form
                'form[method="POST"]:has(input[name="verificationCode"])'  # Verification form
            ]
            
            challenge_urls = ['challenge', 'two_factor', 'verify', 'security']
            current_url = self.page.url
            
            # Check URL for challenge indicators
            if any(indicator in current_url for indicator in challenge_urls):
                logger.info(f"Challenge detected in URL: {current_url}")
                return True
            
            # Check for challenge elements
            for selector in challenge_selectors:
                try:
                    element = self.page.query_selector(selector)
                    if element and element.is_visible():
                        logger.info(f"Challenge detected with selector: {selector}")
                        return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.warning(f"Error checking for challenges: {e}")
            return False
    
    def _prompt_save_credentials(self):
        """Prompt user to save login credentials."""
        try:
            save = input("\n💾 Would you like to save your login credentials for next time? (y/N): ").lower()
            
            if save in ['y', 'yes']:
                username = input("Enter your Instagram username: ").strip()
                password = input("Enter your Instagram password: ").strip()
                
                if username and password:
                    if self.credential_manager.save_credentials(username, password):
                        print("✅ Credentials saved securely!")
                    else:
                        print("❌ Failed to save credentials")
                else:
                    print("❌ Username and password cannot be empty")
            
        except Exception as e:
            logger.warning(f"Could not save credentials: {e}")
    
    def ensure_logged_in(self, username: str = None, force_manual: bool = False, retry_count: int = 2) -> bool:
        """
        Ensure user is logged in with robust retry mechanisms.
        
        Args:
            username: Specific username to use for saved credentials
            force_manual: Skip saved credentials and force manual login
            retry_count: Number of retry attempts for automatic login
            
        Returns:
            True if logged in successfully
        """
        if self.is_logged_in:
            logger.info("Already logged in")
            return True
        
        # Try saved credentials first unless forced manual
        if not force_manual:
            for attempt in range(retry_count):
                logger.info(f"Attempting automatic login (attempt {attempt + 1}/{retry_count})")
                
                if self.login_with_saved_credentials(username):
                    return True
                
                if attempt < retry_count - 1:
                    logger.info("Automatic login failed, waiting before retry...")
                    time.sleep(2)
                    
                    # Close and restart browser for fresh session
                    try:
                        self.close_browser()
                        time.sleep(1)
                        self.setup_browser()
                    except Exception as e:
                        logger.warning(f"Error restarting browser: {e}")
        
        # Fall back to manual login
        logger.info("Attempting manual login...")
        return self.login_manually()
    
    def capture_profile_screenshot(self, username: str, login_username: str = None) -> Optional[str]:
        """
        Capture a screenshot of an Instagram profile.
        
        Args:
            username: Instagram username to capture
            login_username: Username to login with (if different from target)
            
        Returns:
            Path to the saved screenshot or None if failed
        """
        if not self.page:
            self.setup_browser()
        
        try:
            # Ensure logged in for better access
            if not self.ensure_logged_in(login_username):
                logger.warning("Proceeding without login - some content may not be accessible")
            
            # Navigate to Instagram profile
            profile_url = f"https://www.instagram.com/{username}/"
            logger.info(f"Navigating to {profile_url}")
            self.page.goto(profile_url)
            
            # Wait for page to load
            self.wait_for_page_load()
            
            # Check if profile is private and we're not logged in
            if self._is_private_profile() and not self.is_logged_in:
                logger.error(f"Profile @{username} is private. Please login to access.")
                return None
            
            # Wait for profile content to load
            try:
                self.page.wait_for_selector("article", timeout=10000)
            except Exception:
                logger.warning("Profile content not found, continuing anyway")
            
            # Hide cookie banner and other overlays if present
            self._hide_overlays()
            
            # Take screenshot
            screenshot_path = os.path.join(self.screenshots_dir, f"{username}_profile.png")
            self.page.screenshot(path=screenshot_path, full_page=True)
            
            logger.info(f"Profile screenshot saved: {screenshot_path}")
            return screenshot_path
            
        except Exception as e:
            logger.error(f"Error capturing profile screenshot: {e}")
            return None
    
    def capture_post_screenshots(self, username: str, num_posts: int = 3, login_username: str = None) -> List[str]:
        """
        Capture screenshots of recent posts from an Instagram profile.
        
        Args:
            username: Instagram username
            num_posts: Number of recent posts to capture
            login_username: Username to login with (if different from target)
            
        Returns:
            List of paths to saved screenshots
        """
        if not self.page:
            self.setup_browser()
        
        screenshots = []
        
        try:
            # Navigate to Instagram profile if not already there
            current_url = self.page.url
            if username not in current_url:
                profile_url = f"https://www.instagram.com/{username}/"
                logger.info(f"Navigating to {profile_url}")
                self.page.goto(profile_url)
                self.wait_for_page_load()
            
            # Check if profile is private and we're not logged in
            if self._is_private_profile() and not self.is_logged_in:
                logger.error(f"Profile @{username} is private. Cannot capture posts without login.")
                return []
            
            # Find post links
            post_links = self._get_post_links(num_posts)
            
            for i, post_url in enumerate(post_links):
                try:
                    # Navigate to individual post
                    logger.info(f"Capturing post {i+1}/{len(post_links)}")
                    self.page.goto(post_url)
                    self.wait_for_page_load()
                    
                    # Hide overlays
                    self._hide_overlays()
                    
                    # Take screenshot
                    screenshot_path = os.path.join(
                        self.screenshots_dir, 
                        f"{username}_post_{i+1}.png"
                    )
                    self.page.screenshot(path=screenshot_path, full_page=True)
                    screenshots.append(screenshot_path)
                    
                    logger.info(f"Post screenshot saved: {screenshot_path}")
                    
                except Exception as e:
                    logger.error(f"Error capturing post {i+1}: {e}")
                    continue
            
            return screenshots
            
        except Exception as e:
            logger.error(f"Error capturing post screenshots: {e}")
            return screenshots
    
    def _get_post_links(self, num_posts: int) -> List[str]:
        """Get links to recent posts from the profile page."""
        post_links = []
        
        try:
            # Find all post links on the profile page
            links = self.page.query_selector_all("article a")
            
            # Filter for actual post links (contain /p/ in URL)
            for link in links:
                href = link.get_attribute("href")
                if href and "/p/" in href:
                    post_links.append(href)
                    if len(post_links) >= num_posts:
                        break
            
            logger.info(f"Found {len(post_links)} post links")
            return post_links
            
        except Exception as e:
            logger.error(f"Error getting post links: {e}")
            return []
    
    def _hide_overlays(self):
        """Hide common overlays that might interfere with screenshots."""
        overlays_to_hide = [
            # Cookie banners
            '[role="dialog"]',
            '[data-testid="cookie-banner"]',
            # Login prompts
            '[role="presentation"]',
            # Navigation bars (for cleaner mobile view)
            'nav',
            # Bottom navigation on mobile
            '[data-testid="mobile-nav-bar"]'
        ]
        
        for selector in overlays_to_hide:
            try:
                elements = self.page.query_selector_all(selector)
                for element in elements:
                    self.page.evaluate("element => element.style.display = 'none'", element)
            except:
                pass
    
    def _is_private_profile(self) -> bool:
        """Check if the current profile is private."""
        try:
            # Look for private account indicators
            private_selectors = [
                'text="This Account is Private"',
                'text=*"account is private"',
                'button[disabled]:has-text("Follow")',
                '[class*="private"]'
            ]
            
            for selector in private_selectors:
                try:
                    if self.page.query_selector(selector):
                        return True
                except:
                    continue
            
            return False
            
        except:
            return False
    
    def capture_all_content(self, username: str, num_posts: int = 3, login_username: str = None) -> Dict[str, List[str]]:
        """
        Capture both profile and post screenshots.
        
        Args:
            username: Instagram username
            num_posts: Number of posts to capture
            login_username: Username to login with (if different from target)
            
        Returns:
            Dictionary with 'profile' and 'posts' keys containing screenshot paths
        """
        results = {
            'profile': [],
            'posts': []
        }
        
        try:
            # Capture profile screenshot
            profile_screenshot = self.capture_profile_screenshot(username, login_username)
            if profile_screenshot:
                results['profile'].append(profile_screenshot)
            
            # Capture post screenshots
            post_screenshots = self.capture_post_screenshots(username, num_posts, login_username)
            results['posts'] = post_screenshots
            
            logger.info(f"Captured {len(results['profile'])} profile and {len(results['posts'])} post screenshots")
            
        except Exception as e:
            logger.error(f"Error in capture_all_content: {e}")
        
        finally:
            self.close_browser()
        
        return results


if __name__ == "__main__":
    # Example usage
    scraper = InstagramScraper(headless=False)  # Set to True for headless mode
    
    # Test with a public Instagram account
    username = "instagram"  # You can change this to any public account
    results = scraper.capture_all_content(username, num_posts=2)
    
    print(f"Results: {results}")