from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

class BrowserManager:
    def __init__(self):
        self.driver = None
        
    def setup_browser(self):
        options = Options()
        options.add_argument("--start-maximized")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        
        # Try with default profile first
        try:
            profile_options = Options()
            profile_options.add_argument("--start-maximized")
            profile_options.add_argument("--no-sandbox")
            profile_options.add_argument("--disable-dev-shm-usage")
            profile_options.add_argument("--disable-blink-features=AutomationControlled")
            # Use a separate profile directory for automation to avoid conflicts
            profile_options.add_argument(f"--user-data-dir=C:\\Users\\{os.environ.get('USERNAME', 'User')}\\AppData\\Local\\Microsoft\\Edge\\User Data\\AutomationProfile")
            profile_options.add_argument("--profile-directory=Default")
            
            self.driver = webdriver.Edge(options=profile_options)
            print("Started Edge browser with automation profile")
            return self.driver
        except Exception as profile_error:
            print(f"Could not start with profile: {profile_error}")
            print("Falling back to default Edge instance...")
            
            try:
                # Fallback to basic Edge without profile
                self.driver = webdriver.Edge(options=options)
                print("Started Edge browser in default mode")
                return self.driver
            except Exception as e:
                print(f"Error setting up Edge driver: {e}")
                print("Please ensure Edge WebDriver is installed or in PATH")
                raise
        
    def navigate_to_url(self, url):
        self.driver.get(url)
        time.sleep(3)
        
        # Handle SSL certificate warnings
        self.handle_ssl_warning()
        
        # Wait for page to fully load
        time.sleep(5)
        
        # Handle Microsoft authentication account selection
        self.handle_microsoft_auth_selection()
        
        # Handle ServiceNow SSO redirect
        self.handle_servicenow_sso()
        
        # Wait a bit more after auth selection
        time.sleep(3)
        
        # Debug: Check login state
        self.check_login_state(url)
    
    def handle_ssl_warning(self):
        try:
            # Check if we're on an SSL certificate warning page
            if self.driver.find_elements(By.ID, "details-button"):
                print("SSL certificate warning detected, bypassing...")
                
                # Click Advanced/Details button
                try:
                    advanced_btn = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.ID, "details-button"))
                    )
                    advanced_btn.click()
                    time.sleep(2)
                    print("Clicked Advanced button")
                except Exception as e:
                    print(f"Could not click Advanced button: {e}")
                    return
                
                # Click on the "Proceed to [URL]" link or similar
                try:
                    proceed_selectors = [
                        (By.ID, "proceed-button"),
                        (By.ID, "proceed-link"),
                        (By.XPATH, "//a[contains(@id, 'proceed')]"),
                        (By.XPATH, "//button[contains(text(), 'Continue')]"),
                        (By.XPATH, "//a[contains(text(), 'Proceed')]"),
                        (By.XPATH, "//a[contains(text(), '158.234.100.136')]")
                    ]
                    
                    proceeded = False
                    for selector_type, selector_value in proceed_selectors:
                        try:
                            proceed_element = WebDriverWait(self.driver, 5).until(
                                EC.element_to_be_clickable((selector_type, selector_value))
                            )
                            proceed_element.click()
                            time.sleep(3)
                            proceeded = True
                            print(f"Clicked proceed with selector: {selector_type}, {selector_value}")
                            break
                        except:
                            continue
                    
                    if not proceeded:
                        print("Could not find proceed button/link")
                        # Try to find any clickable link that contains the URL
                        try:
                            url_link = self.driver.find_element(By.XPATH, "//a[contains(@href, '158.234.100.136') or contains(text(), '158.234.100.136')]")
                            url_link.click()
                            time.sleep(3)
                            print("Clicked on URL link")
                        except:
                            print("Could not find URL link either")
                            
                except Exception as e:
                    print(f"Error finding proceed element: {e}")
                    
        except Exception as e:
            print(f"Error handling SSL warning: {e}")
    
    def handle_microsoft_auth_selection(self):
        try:
            # Check if we're specifically on Microsoft account selection page
            account_selection_indicators = [
                "Choose an account",
                "Pick an account",
                "Select an account"
            ]
            
            current_url = self.driver.current_url
            page_source = self.driver.page_source
            
            # Only proceed if we're on a Microsoft domain AND see account selection text
            is_microsoft_domain = "login.microsoftonline.com" in current_url or "account.microsoft.com" in current_url
            has_account_selection = any(indicator in page_source for indicator in account_selection_indicators)
            
            is_microsoft_auth = is_microsoft_domain and has_account_selection
            
            if is_microsoft_auth:
                print("Microsoft authentication page detected")
                
                # Look for @cgi.com account (specifically divya.eesarla@cgi.com)
                try:
                    account_selectors = [
                        "//div[contains(text(), 'divya.eesarla@cgi.com')]",
                        "//span[contains(text(), 'divya.eesarla@cgi.com')]", 
                        "//button[contains(text(), 'divya.eesarla@cgi.com')]",
                        "//a[contains(text(), 'divya.eesarla@cgi.com')]",
                        "//div[contains(text(), '@cgi.com')]",
                        "//span[contains(text(), '@cgi.com')]", 
                        "//button[contains(text(), '@cgi.com')]",
                        "//a[contains(text(), '@cgi.com')]",
                        "//div[contains(@data-test-id, 'cgi.com')]",
                        "//div[contains(@class, 'tile') and contains(., '@cgi.com')]",
                        "//div[contains(@class, 'ms-Persona-primaryText') and contains(text(), 'divya.eesarla@cgi.com')]"
                    ]
                    
                    account_clicked = False
                    for selector in account_selectors:
                        try:
                            account_element = WebDriverWait(self.driver, 10).until(
                                EC.element_to_be_clickable((By.XPATH, selector))
                            )
                            account_element.click()
                            time.sleep(3)
                            account_clicked = True
                            print(f"Clicked @cgi.com account with selector: {selector}")
                            break
                        except:
                            continue
                    
                    if not account_clicked:
                        print("Could not find @cgi.com account, debugging available accounts...")
                        self.debug_microsoft_accounts()
                        
                except Exception as e:
                    print(f"Error selecting Microsoft account: {e}")
                    self.debug_microsoft_accounts()
            
        except Exception as e:
            print(f"Error handling Microsoft authentication: {e}")
    
    def handle_servicenow_sso(self):
        try:
            current_url = self.driver.current_url
            page_title = self.driver.title.lower()
            
            # Check if we're on ServiceNow login page
            if "service-now.com" in current_url and ("login" in page_title or "navpage.do" in current_url):
                print("ServiceNow login page detected, looking for SSO options...")
                
                # Look for SSO/Microsoft login buttons
                sso_selectors = [
                    "//button[contains(text(), 'SSO')]",
                    "//button[contains(text(), 'Single Sign')]",
                    "//button[contains(text(), 'Microsoft')]",
                    "//a[contains(text(), 'SSO')]",
                    "//a[contains(text(), 'Single Sign')]",
                    "//a[contains(text(), 'Microsoft')]",
                    "//input[@value='SSO']",
                    "//input[contains(@value, 'Single Sign')]",
                    "//button[contains(@class, 'sso')]",
                    "//a[contains(@href, 'sso')]",
                    "//div[contains(text(), 'Sign in with')]",
                    "//button[contains(text(), 'Continue with Microsoft')]"
                ]
                
                sso_clicked = False
                for selector in sso_selectors:
                    try:
                        sso_element = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                        sso_element.click()
                        time.sleep(3)
                        sso_clicked = True
                        print(f"Clicked SSO option with selector: {selector}")
                        
                        # After clicking SSO, handle Microsoft auth if it appears
                        time.sleep(2)
                        self.handle_microsoft_auth_selection()
                        break
                        
                    except:
                        continue
                
                if not sso_clicked:
                    print("No SSO options found, checking for direct login form...")
                    self.debug_servicenow_login_elements()
                    
        except Exception as e:
            print(f"Error handling ServiceNow SSO: {e}")
    
    def open_all_urls_in_tabs(self, urls_data):
        """Open all URLs in separate tabs for efficient processing"""
        try:
            print(f"Opening {len(urls_data)} URLs in separate tabs...")
            
            for i, url_data in enumerate(urls_data):
                print(f"Opening tab {i+1}: {url_data['url']}")
                
                if i == 0:
                    # First URL - navigate normally
                    self.navigate_to_url(url_data['url'])
                else:
                    # Subsequent URLs - open in new tab
                    self.driver.execute_script(f"window.open('{url_data['url']}', '_blank');")
                
                time.sleep(2)  # Brief pause between tabs
            
            print(f"All {len(urls_data)} URLs opened in tabs")
            return True
            
        except Exception as e:
            print(f"Error opening URLs in tabs: {e}")
            return False
    
    def switch_to_tab_and_screenshot(self, tab_index, url_data, screenshot_filename):
        """Switch to specific tab, handle login if needed, and take screenshot"""
        try:
            print(f"Processing tab {tab_index + 1}: {url_data['url']}")
            
            # Switch to the tab
            self.driver.switch_to.window(self.driver.window_handles[tab_index])
            time.sleep(3)  # Wait for tab to be active
            
            # Handle authentication for this tab
            self.handle_microsoft_auth_selection()
            self.handle_servicenow_sso()
            time.sleep(2)
            
            # Handle login if credentials provided
            status = "Page Loaded"
            if url_data['username'] and url_data['password']:
                login_success = self.login(url_data['username'], url_data['password'])
                if login_success:
                    status = "Login Successful"
                    # Special handling for Quality Center admin
                    if "webadmin" in url_data['url'] and "#/users" in url_data['url']:
                        nav_success = self.navigate_quality_center_admin(url_data['url'])
                        status += " - Multi LDAP Settings" if nav_success else " - Navigation Failed"
                    # Special handling for webrunner
                    elif "webrunner" in url_data['url'] or "#/login" in url_data['url']:
                        webrunner_success = self.handle_webrunner_login()
                        status += " - Login Complete + Defects Page" if webrunner_success else " - Login Failed"
                else:
                    status = "Login Failed"
            
            # Take screenshot
            self.take_screenshot(screenshot_filename)
            print(f"Screenshot taken for tab {tab_index + 1}: {screenshot_filename}")
            
            return status
            
        except Exception as e:
            print(f"Error processing tab {tab_index + 1}: {e}")
            return f"Error: {str(e)}"
    
    def debug_servicenow_login_elements(self):
        print("\n=== DEBUG: ServiceNow login elements ===")
        try:
            # Look for all buttons and links on the page
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            links = self.driver.find_elements(By.TAG_NAME, "a")
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            
            print("Buttons found:")
            for i, btn in enumerate(buttons[:10]):  # Limit to first 10
                text = btn.text.strip() or "N/A"
                btn_class = btn.get_attribute("class") or "N/A"
                btn_id = btn.get_attribute("id") or "N/A"
                if text != "N/A":
                    print(f"  Button {i+1}: text='{text}', class='{btn_class}', id='{btn_id}'")
            
            print("\nLinks found:")
            for i, link in enumerate(links[:10]):  # Limit to first 10
                text = link.text.strip() or "N/A"
                href = link.get_attribute("href") or "N/A"
                if text != "N/A" and ("sso" in text.lower() or "sign" in text.lower() or "microsoft" in text.lower()):
                    print(f"  Link {i+1}: text='{text}', href='{href}'")
            
            print("\nInput elements:")
            for i, inp in enumerate(inputs[:10]):  # Limit to first 10
                input_type = inp.get_attribute("type") or "N/A"
                input_value = inp.get_attribute("value") or "N/A"
                input_id = inp.get_attribute("id") or "N/A"
                if input_type in ["button", "submit"] or "sso" in input_value.lower():
                    print(f"  Input {i+1}: type='{input_type}', value='{input_value}', id='{input_id}'")
                    
        except Exception as e:
            print(f"Error debugging ServiceNow elements: {e}")
        print("=== END SERVICENOW DEBUG ===\n")
    
    def debug_microsoft_accounts(self):
        print("\n=== DEBUG: Microsoft account options ===")
        try:
            # Look for account tiles/buttons
            account_elements = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'tile')] | //button[contains(@class, 'account')] | //div[contains(text(), '@')]")
            
            for i, element in enumerate(account_elements):
                element_text = element.text.strip() or "N/A"
                element_class = element.get_attribute("class") or "N/A"
                element_id = element.get_attribute("id") or "N/A"
                if "@" in element_text:
                    print(f"Account option {i+1}: text='{element_text}', class='{element_class}', id='{element_id}'")
                    
        except Exception as e:
            print(f"Error getting Microsoft account options: {e}")
        print("=== END MICROSOFT DEBUG ===\n")
    
    def check_login_state(self, original_url):
        try:
            current_url = self.driver.current_url
            page_title = self.driver.title
            page_source = self.driver.page_source.lower()
            
            print(f"\n=== LOGIN STATE CHECK ===")
            print(f"Original URL: {original_url}")
            print(f"Current URL: {current_url}")
            print(f"Page Title: {page_title}")
            
            # Check for common login indicators
            login_indicators = [
                "sign in", "login", "log in", "authenticate", "username", "password",
                "microsoft", "sso", "choose an account", "pick an account"
            ]
            
            needs_login = any(indicator in page_source for indicator in login_indicators)
            
            if needs_login:
                print("🔴 LOGIN REQUIRED - Page shows login/authentication elements")
                
                # Check what type of login
                if "microsoft" in page_source or "login.microsoftonline.com" in current_url:
                    print("   → Microsoft/SSO authentication detected")
                elif "username" in page_source and "password" in page_source:
                    print("   → Username/password form detected")
                else:
                    print("   → Other authentication method detected")
            else:
                print("🟢 LIKELY LOGGED IN - No obvious login elements found")
                
                # Check for user-specific content
                user_indicators = ["dashboard", "home", "profile", "welcome", "logout", "sign out"]
                has_user_content = any(indicator in page_source for indicator in user_indicators)
                
                if has_user_content:
                    print("   → User content/dashboard elements found")
                else:
                    print("   → Page loaded but unclear if authenticated")
                    
            print("=== END LOGIN STATE CHECK ===\n")
            
        except Exception as e:
            print(f"Error checking login state: {e}")
        
    def login(self, username, password):
        login_attempts = [
            # Quality Center Admin Portal (exact match from debug)
            {"user": (By.ID, "login_username"), "pass": (By.ID, "login_password"), "btn": (By.ID, "login_button")},
            # Quality Center Admin Portal (backup selectors)
            {"user": (By.ID, "login_username"), "pass": (By.ID, "login_password"), "btn": (By.XPATH, "//button[contains(text(),'Authenticate')]")},
            {"user": (By.ID, "login_username"), "pass": (By.ID, "login_password"), "btn": (By.CSS_SELECTOR, "button.ant-btn")},
            # OpenText ALM specific (previous debug output)
            {"user": (By.NAME, "user"), "pass": (By.ID, "mui-2"), "btn": (By.XPATH, "//button[contains(text(),'Authenticate')]")},
            {"user": (By.ID, "mui-1"), "pass": (By.ID, "mui-2"), "btn": (By.XPATH, "//button[contains(text(),'Authenticate')]")},
            # Common username/password field combinations
            {"user": (By.NAME, "username"), "pass": (By.NAME, "password"), "btn": (By.CSS_SELECTOR, "input[type='submit']")},
            {"user": (By.ID, "username"), "pass": (By.ID, "password"), "btn": (By.CSS_SELECTOR, "input[type='submit']")},
            {"user": (By.NAME, "user"), "pass": (By.NAME, "pass"), "btn": (By.CSS_SELECTOR, "input[type='submit']")},
            {"user": (By.NAME, "login"), "pass": (By.NAME, "password"), "btn": (By.CSS_SELECTOR, "input[type='submit']")},
            {"user": (By.ID, "email"), "pass": (By.ID, "password"), "btn": (By.CSS_SELECTOR, "button[type='submit']")},
            # Quality Center specific
            {"user": (By.NAME, "txtUserName"), "pass": (By.NAME, "txtPassword"), "btn": (By.NAME, "btnLogin")},
            {"user": (By.ID, "txtUserName"), "pass": (By.ID, "txtPassword"), "btn": (By.ID, "btnLogin")},
            # More generic attempts
            {"user": (By.CSS_SELECTOR, "input[type='text']"), "pass": (By.CSS_SELECTOR, "input[type='password']"), "btn": (By.CSS_SELECTOR, "input[type='submit']")},
            {"user": (By.XPATH, "//input[@type='text'][1]"), "pass": (By.XPATH, "//input[@type='password'][1]"), "btn": (By.XPATH, "//input[@type='submit'] | //button[@type='submit']")},
        ]
        
        for attempt in login_attempts:
            try:
                username_field = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located(attempt["user"])
                )
                password_field = self.driver.find_element(*attempt["pass"])
                login_button = self.driver.find_element(*attempt["btn"])
                
                username_field.clear()
                username_field.send_keys(username)
                password_field.clear()
                password_field.send_keys(password)
                login_button.click()
                
                time.sleep(5)
                print(f"Login attempted with fields: {attempt}")
                return True
            except Exception as e:
                continue
                
        print("Could not find login elements. Manual inspection needed.")
        self.debug_login_elements()
        return False
    
    def navigate_quality_center_admin(self, url=None):
        """Navigate QC admin and return list of screenshot filenames for report"""
        ldap_screenshots = []
        try:
            # Wait for page to load after login
            time.sleep(5)
            
            # Navigate to Users page first (since login might redirect elsewhere)
            current_url = self.driver.current_url
            print(f"Current URL after login: {current_url}")
            
            base_url = current_url.split('#')[0]
            users_url = f"{base_url}#/users"
            print(f"Navigating to Users page: {users_url}")
            self.driver.get(users_url)
            time.sleep(4)
            
            # Wait for the Users sidebar to expand and show User Management
            time.sleep(3)
            
            # Check if we're already on User Management page by looking for specific buttons
            if self.driver.find_elements(By.ID, "users-management-addbtn"):
                print("Already on User Management page")
            else:
                # Click on User Management in the sidebar
                try:
                    user_mgmt_link = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, "//span[text()='User Management']"))
                    )
                    user_mgmt_link.click()
                    time.sleep(3)
                    print("Successfully clicked on User Management")
                except Exception as e:
                    print(f"User Management link not found: {e}")
                    
                    # Try alternative selector for User Management
                    try:
                        user_mgmt_alt = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, "//li[contains(text(),'User Management')] | //a[contains(text(),'User Management')]"))
                        )
                        user_mgmt_alt.click()
                        time.sleep(3)
                        print("Clicked User Management with alternative selector")
                    except:
                        print("Could not find User Management link")
            
            # Wait for User Management page to load
            time.sleep(3)
            
            # Debug available dropdown elements
            self.debug_dropdown_elements()
            
            # Click on settings/dropdown trigger (Button 12 from debug output)
            try:
                settings_selectors = [
                    (By.ID, "span-icon-setting"),
                    (By.XPATH, "//button[@id='span-icon-setting']"),
                    (By.XPATH, "//button[contains(@class,'tool-dropdown-btn')]"),
                    (By.XPATH, "//button[contains(@class,'ant-dropdown-trigger')]")
                ]
                
                settings_clicked = False
                for selector_type, selector_value in settings_selectors:
                    try:
                        settings_btn = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((selector_type, selector_value))
                        )
                        settings_btn.click()
                        time.sleep(3)
                        settings_clicked = True
                        print(f"Settings clicked with selector: {selector_type}, {selector_value}")
                        break
                    except Exception as e:
                        print(f"Failed with selector {selector_type}, {selector_value}: {e}")
                        continue
                
                if not settings_clicked:
                    print("Could not find settings button")
                    return False
                    
            except Exception as e:
                print(f"Error clicking settings: {e}")
                return False
            
            # Debug available menu items
            self.debug_menu_items()
            
            # Click on Multi LDAP Settings from dropdown
            try:
                multi_ldap_selectors = [
                    "//span[contains(text(),'Multi LDAP Settings')]",
                    "//div[contains(text(),'Multi LDAP Settings')]",
                    "//li[contains(text(),'Multi LDAP Settings')]",
                    "//a[contains(text(),'Multi LDAP Settings')]"
                ]
                
                ldap_clicked = False
                for selector in multi_ldap_selectors:
                    try:
                        multi_ldap_link = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                        multi_ldap_link.click()
                        time.sleep(3)
                        ldap_clicked = True
                        print(f"Multi LDAP Settings clicked with selector: {selector}")
                        break
                    except:
                        continue
                
                if ldap_clicked:
                    print("Successfully navigated to Multi LDAP Settings")
                    
                    # Wait for Multi LDAP Settings dialog to load
                    time.sleep(3)
                    
                    # Determine LDAP servers to test based on URL
                    if url and "158.234.100.136" in url:
                        # For IP-based URL, test External LDAP and Groupinfra LDAP
                        ldap_servers = [
                            {"name": "External LDAP", "selectors": ["//div[text()='External LDAP']", "//span[text()='External LDAP']", "//li[text()='External LDAP']"]},
                            {"name": "Groupinfra LDAP", "selectors": ["//div[text()='Groupinfra LDAP']", "//span[text()='Groupinfra LDAP']", "//li[text()='Groupinfra LDAP']"]}
                        ]
                        print("Testing External LDAP and Groupinfra LDAP for IP-based URL")
                    else:
                        # For domain-based URL, test Internal LDAP and Groupinfra LDAP
                        ldap_servers = [
                            {"name": "Internal LDAP", "selectors": ["//div[text()='Internal LDAP']", "//span[text()='Internal LDAP']", "//li[text()='Internal LDAP']"]},
                            {"name": "Groupinfra LDAP", "selectors": ["//div[text()='Groupinfra LDAP']", "//span[text()='Groupinfra LDAP']", "//li[text()='Groupinfra LDAP']"]}
                        ]
                        print("Testing Internal LDAP and Groupinfra LDAP for domain-based URL")
                    
                    for ldap_server in ldap_servers:
                        try:
                            print(f"\n--- Testing {ldap_server['name']} ---")
                            
                            # Click on the LDAP server
                            server_clicked = False
                            for selector in ldap_server['selectors']:
                                try:
                                    ldap_element = WebDriverWait(self.driver, 5).until(
                                        EC.element_to_be_clickable((By.XPATH, selector))
                                    )
                                    ldap_element.click()
                                    time.sleep(2)
                                    server_clicked = True
                                    print(f"Clicked on {ldap_server['name']}")
                                    break
                                except:
                                    continue
                            
                            if not server_clicked:
                                print(f"Could not click {ldap_server['name']}")
                                continue
                            
                            # Click on Test Connection button
                            try:
                                test_connection_selectors = [
                                    "//button[text()='Test Connection']",
                                    "//button[contains(text(),'Test Connection')]",
                                    "//button[contains(text(),'Test')]",
                                    "//input[@value='Test Connection']",
                                    "//span[text()='Test Connection']/parent::button"
                                ]
                                
                                test_clicked = False
                                for selector in test_connection_selectors:
                                    try:
                                        test_connection_btn = WebDriverWait(self.driver, 5).until(
                                            EC.element_to_be_clickable((By.XPATH, selector))
                                        )
                                        test_connection_btn.click()
                                        time.sleep(3)  # Wait for test result
                                        test_clicked = True
                                        print(f"Clicked Test Connection for {ldap_server['name']}")
                                        
                                        # Take screenshot for this LDAP server
                                        from datetime import datetime
                                        screenshot_filename = f"screenshots/ldap_{ldap_server['name'].replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                                        self.take_screenshot(screenshot_filename)
                                        print(f"Screenshot saved: {screenshot_filename}")
                                        
                                        # Add screenshot to list for report
                                        ldap_screenshots.append({
                                            'filename': screenshot_filename,
                                            'name': ldap_server['name'],
                                            'url': url or 'Quality Center LDAP Test'
                                        })
                                        
                                        break
                                    except:
                                        continue
                                
                                if not test_clicked:
                                    print(f"Could not find Test Connection button for {ldap_server['name']}")
                                    
                            except Exception as e:
                                print(f"Error clicking Test Connection for {ldap_server['name']}: {e}")
                        
                        except Exception as e:
                            print(f"Error testing {ldap_server['name']}: {e}")
                    
                    return ldap_screenshots
                else:
                    print("Could not find Multi LDAP Settings option")
                    return []
                    
            except Exception as e:
                print(f"Error clicking Multi LDAP Settings: {e}")
                return []
                
        except Exception as e:
            print(f"Error in Quality Center navigation: {e}")
            return []
    
    def handle_webrunner_login(self):
        try:
            print("Handling webrunner flexible login process...")
            
            # Wait for initial page load
            time.sleep(5)
            
            # Check current page state to determine login flow
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            print(f"Current URL: {current_url}")
            
            # Scenario 1: Check if we're on an authenticate page first
            if self.is_authenticate_page(page_source):
                print("Detected authenticate page - handling first authentication step")
                if not self.handle_authenticate_step():
                    return False
                # After authenticate step, wait and check again
                time.sleep(5)
                page_source = self.driver.page_source.lower()
            
            # Scenario 2: Check if we're on login/domain selection page
            if self.is_login_page(page_source) or self.is_domain_selection_page(page_source):
                print("Detected login/domain selection page - handling login step")
                return self.handle_login_step()
            
            # If we're already logged in, navigate to defects
            if self.is_already_logged_in(page_source):
                print("Already logged in - navigating to defects page")
                return self.navigate_to_defects_page()
            
            print("Could not determine page state for webrunner login")
            self.debug_webrunner_page()
            return False
                
        except Exception as e:
            print(f"Error in webrunner login process: {e}")
            return False

    def is_authenticate_page(self, page_source):
        """Check if current page is an authentication page"""
        authenticate_indicators = [
            "authenticate", "authentication", "auth", "sign in to continue",
            "enter credentials", "domain\\username", "initial login"
        ]
        return any(indicator in page_source for indicator in authenticate_indicators)

    def is_login_page(self, page_source):
        """Check if current page is a standard login page"""
        login_indicators = [
            "log in", "login", "sign in", "username", "password", 
            "enter your credentials", "please login"
        ]
        return any(indicator in page_source for indicator in login_indicators)

    def is_domain_selection_page(self, page_source):
        """Check if current page is domain/project selection"""
        domain_indicators = [
            "select domain", "choose domain", "domain selection",
            "project selection", "domains/", "/projects/"
        ]
        return any(indicator in page_source for indicator in domain_indicators)

    def is_already_logged_in(self, page_source):
        """Check if user is already logged in"""
        logged_in_indicators = [
            "dashboard", "logout", "sign out", "welcome", 
            "home", "defects", "requirements", "tests"
        ]
        return any(indicator in page_source for indicator in logged_in_indicators)

    def handle_authenticate_step(self):
        """Handle the first authentication step"""
        try:
            print("Handling authenticate step...")
            
            # Look for authenticate button or submit button
            authenticate_selectors = [
                (By.XPATH, "//button[contains(text(),'Authenticate')]"),
                (By.XPATH, "//button[text()='Authenticate']"),
                (By.XPATH, "//input[@type='submit' and contains(@value,'Auth')]"),
                (By.XPATH, "//button[@type='submit']"),
                (By.XPATH, "//input[@type='submit']"),
                (By.XPATH, "//button[contains(text(),'Sign In')]"),
                (By.XPATH, "//button[contains(text(),'Continue')]"),
                (By.ID, "authenticateButton"),
                (By.NAME, "authenticate")
            ]
            
            auth_clicked = False
            for selector_type, selector_value in authenticate_selectors:
                try:
                    auth_btn = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((selector_type, selector_value))
                    )
                    auth_btn.click()
                    time.sleep(5)
                    auth_clicked = True
                    print(f"Clicked authenticate button with selector: {selector_type}, {selector_value}")
                    break
                except:
                    continue
            
            if auth_clicked:
                print("Successfully completed authenticate step")
                return True
            else:
                print("Could not find authenticate button")
                self.debug_webrunner_page()
                return False
                
        except Exception as e:
            print(f"Error in authenticate step: {e}")
            return False

    def handle_login_step(self):
        """Handle the login step (second step or direct login)"""
        try:
            print("Handling login step...")
            
            # Look for login button
            login_selectors = [
                (By.XPATH, "//button[text()='Log In']"),
                (By.CSS_SELECTOR, "button.login-button-login"),
                (By.XPATH, "//button[contains(@class,'login-button-login')]"),
                (By.XPATH, "//button[text()='Login']"),
                (By.XPATH, "//button[contains(text(),'Login')]"),
                (By.XPATH, "//button[contains(text(),'Log In')]"),
                (By.XPATH, "//input[@type='submit' and @value='Login']"),
                (By.XPATH, "//button[@type='submit']"),
                (By.ID, "loginButton"),
                (By.NAME, "login")
            ]
            
            login_clicked = False
            for selector_type, selector_value in login_selectors:
                try:
                    login_btn = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((selector_type, selector_value))
                    )
                    login_btn.click()
                    time.sleep(5)
                    login_clicked = True
                    print(f"Clicked login button with selector: {selector_type}, {selector_value}")
                    break
                except:
                    continue
            
            if login_clicked:
                print("Successfully completed login step")
                # Wait for login to complete and navigate to defects
                time.sleep(3)
                return self.navigate_to_defects_page()
            else:
                print("Could not find login button")
                self.debug_webrunner_page()
                return False
                
        except Exception as e:
            print(f"Error in login step: {e}")
            return False

    def navigate_to_defects_page(self):
        """Navigate to the defects page after successful login"""
        try:
            current_url = self.driver.current_url
            print(f"Current URL after login: {current_url}")
            
            # Build defects URL based on current URL structure
            if "/domains/" in current_url:
                # Extract domain and project from current URL
                url_parts = current_url.split('/domains/')
                if len(url_parts) > 1:
                    domain_project = url_parts[1].split('/')[0:3]  # domain/projects/projectname
                    base_url = url_parts[0]
                    defects_url = f"{base_url}/domains/{'/'.join(domain_project)}/defects"
                else:
                    # Fallback to default structure
                    base_url = current_url.split('#')[0]
                    defects_url = f"{base_url}#/domains/DEFAULT/projects/Project_upload/defects"
            else:
                # Use hash-based navigation
                base_url = current_url.split('#')[0]
                defects_url = f"{base_url}#/domains/DEFAULT/projects/Project_upload/defects"
            
            print(f"Navigating to defects page: {defects_url}")
            self.driver.get(defects_url)
            time.sleep(5)  # Wait for defects page to load
            
            # Check if we're redirected back to login
            final_url = self.driver.current_url
            print(f"Final URL: {final_url}")
            
            if "login" in final_url.lower():
                print("WARNING: Redirected back to login page - authentication may have failed")
                return False
            else:
                print("Successfully navigated to defects page")
                return True
                
        except Exception as e:
            print(f"Error navigating to defects page: {e}")
            return False
    
    def debug_webrunner_page(self):
        print("\n=== DEBUG: Webrunner page elements ===")
        try:
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            
            print("Buttons found:")
            for i, btn in enumerate(buttons):
                element_text = btn.text.strip() or "N/A"
                element_id = btn.get_attribute("id") or "N/A" 
                element_class = btn.get_attribute("class") or "N/A"
                element_type = btn.get_attribute("type") or "N/A"
                print(f"Button {i+1}: id='{element_id}', class='{element_class}', type='{element_type}', text='{element_text}'")
            
            print("\nInput elements found:")
            for i, inp in enumerate(inputs):
                element_type = inp.get_attribute("type") or "N/A"
                element_id = inp.get_attribute("id") or "N/A"
                element_value = inp.get_attribute("value") or "N/A"
                if element_type in ["submit", "button"]:
                    print(f"Input {i+1}: id='{element_id}', type='{element_type}', value='{element_value}'")
                    
        except Exception as e:
            print(f"Error getting webrunner page elements: {e}")
        print("=== END WEBRUNNER DEBUG ===\n")
    
    def debug_dropdown_elements(self):
        print("\n=== DEBUG: All available buttons ===")
        try:
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for i, btn in enumerate(buttons):
                element_class = btn.get_attribute("class") or "N/A"
                element_text = btn.text.strip() or "N/A"
                element_id = btn.get_attribute("id") or "N/A"
                aria_label = btn.get_attribute("aria-label") or "N/A"
                print(f"Button {i+1}: id='{element_id}', class='{element_class}', text='{element_text}', aria='{aria_label}'")
            
            # Also check for spans that might be clickable
            spans = self.driver.find_elements(By.TAG_NAME, "span")
            print("\n=== Available spans (potential icons) ===")
            for i, span in enumerate(spans):
                element_class = span.get_attribute("class") or "N/A"
                element_text = span.text.strip() or "N/A"
                if "icon" in element_class.lower() or "more" in element_text.lower() or "setting" in element_class.lower():
                    print(f"Span {i+1}: class='{element_class}', text='{element_text}'")
                    
        except Exception as e:
            print(f"Error getting dropdown elements: {e}")
        print("=== END DROPDOWN DEBUG ===\n")
    
    def debug_menu_items(self):
        print("\n=== DEBUG: Available menu items ===")
        try:
            # Look for common menu container elements
            menu_containers = self.driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu, .ant-menu, [role='menu']")
            for container in menu_containers:
                items = container.find_elements(By.CSS_SELECTOR, "li, a, span, div")
                for i, item in enumerate(items):
                    text = item.text.strip()
                    if text:
                        print(f"Menu item {i+1}: '{text}'")
        except Exception as e:
            print(f"Error getting menu items: {e}")
        print("=== END MENU DEBUG ===\n")
    
    def debug_dialog_buttons(self):
        print("\n=== DEBUG: Dialog buttons ===")
        try:
            # Look for buttons in the dialog/modal
            buttons = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-modal')] | //div[contains(@class,'dialog')]")
            if buttons:
                for container in buttons:
                    dialog_buttons = container.find_elements(By.TAG_NAME, "button")
                    for i, btn in enumerate(dialog_buttons):
                        element_text = btn.text.strip() or "N/A"
                        element_id = btn.get_attribute("id") or "N/A" 
                        element_class = btn.get_attribute("class") or "N/A"
                        print(f"Dialog Button {i+1}: id='{element_id}', class='{element_class}', text='{element_text}'")
            else:
                # Fallback - check all buttons on page
                all_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                for i, btn in enumerate(all_buttons):
                    element_text = btn.text.strip() or "N/A"
                    if "test" in element_text.lower() or "connection" in element_text.lower():
                        element_id = btn.get_attribute("id") or "N/A"
                        element_class = btn.get_attribute("class") or "N/A"
                        print(f"Possible Button {i+1}: id='{element_id}', class='{element_class}', text='{element_text}'")
        except Exception as e:
            print(f"Error getting dialog buttons: {e}")
        print("=== END DIALOG DEBUG ===\n")
    
    def debug_login_elements(self):
        print("\n=== DEBUG: Available form elements ===")
        try:
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            for i, inp in enumerate(inputs):
                element_type = inp.get_attribute("type") or "text"
                element_name = inp.get_attribute("name") or "N/A"
                element_id = inp.get_attribute("id") or "N/A"
                element_class = inp.get_attribute("class") or "N/A"
                print(f"Input {i+1}: type='{element_type}', name='{element_name}', id='{element_id}', class='{element_class}'")
                
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for i, btn in enumerate(buttons):
                element_type = btn.get_attribute("type") or "N/A"
                element_name = btn.get_attribute("name") or "N/A"
                element_id = btn.get_attribute("id") or "N/A"
                element_class = btn.get_attribute("class") or "N/A"
                element_text = btn.text or "N/A"
                print(f"Button {i+1}: type='{element_type}', name='{element_name}', id='{element_id}', class='{element_class}', text='{element_text}'")
        except Exception as e:
            print(f"Error getting form elements: {e}")
        print("=== END DEBUG ===\n")
                
    def take_screenshot(self, filename):
        self.driver.save_screenshot(filename)
        
    def close_browser(self):
        if self.driver:
            self.driver.quit()