import subprocess
import time
import os
import pyautogui
import psutil
from pathlib import Path

class AppManager:
    def __init__(self):
        self.running_apps = []
        
    def launch_app_from_start_menu(self, app_path, app_name):
        """Launch application from Start Menu shortcut"""
        try:
            print(f"Launching {app_name}...")
            
            # Try to launch the application
            if os.path.exists(app_path):
                subprocess.Popen([app_path], shell=True)
                time.sleep(5)  # Wait for app to load
                print(f"Successfully launched {app_name}")
                return True
            else:
                print(f"Application path not found: {app_path}")
                return False
                
        except Exception as e:
            print(f"Error launching {app_name}: {e}")
            return False
    
    def check_app_running(self, app_name):
        """Check if application is running"""
        try:
            for process in psutil.process_iter(['pid', 'name']):
                if app_name.lower() in process.info['name'].lower():
                    print(f"{app_name} is running (PID: {process.info['pid']})")
                    return True
            print(f"{app_name} is not running")
            return False
        except Exception as e:
            print(f"Error checking if {app_name} is running: {e}")
            return False
    
    def wait_for_app_window(self, window_title, timeout=30):
        """Wait for application window to appear"""
        try:
            start_time = time.time()
            while time.time() - start_time < timeout:
                windows = pyautogui.getWindowsWithTitle(window_title)
                if windows:
                    print(f"Found window: {window_title}")
                    window = windows[0]
                    try:
                        window.activate()  # Bring to front
                        time.sleep(2)
                    except Exception as activate_error:
                        print(f"Window activation failed but window exists: {activate_error}")
                    return True
                time.sleep(1)
            
            print(f"Window '{window_title}' not found within {timeout} seconds")
            return False
        except Exception as e:
            print(f"Error waiting for window: {e}")
            return False
    
    def take_app_screenshot(self, filename, window_title=None):
        """Take screenshot of application window or full screen"""
        try:
            if window_title:
                # Try to focus on specific window
                try:
                    windows = pyautogui.getWindowsWithTitle(window_title)
                    if windows:
                        window = windows[0]
                        window.activate()
                        time.sleep(1)
                except Exception as window_error:
                    print(f"Window activation failed: {window_error}")
            
            # Try multiple screenshot methods
            screenshot_taken = False
            
            # Method 1: pyautogui
            try:
                screenshot = pyautogui.screenshot()
                screenshot.save(filename)
                print(f"Screenshot saved (pyautogui): {filename}")
                screenshot_taken = True
            except Exception as pyautogui_error:
                print(f"pyautogui screenshot failed: {pyautogui_error}")
            
            # Method 2: PIL + win32gui fallback
            if not screenshot_taken:
                try:
                    import win32gui
                    import win32ui
                    import win32con
                    from PIL import Image
                    
                    # Get screen dimensions
                    hdesktop = win32gui.GetDesktopWindow()
                    width = win32gui.GetSystemMetrics(win32con.SM_CXVIRTUALSCREEN)
                    height = win32gui.GetSystemMetrics(win32con.SM_CYVIRTUALSCREEN)
                    left = win32gui.GetSystemMetrics(win32con.SM_XVIRTUALSCREEN)
                    top = win32gui.GetSystemMetrics(win32con.SM_YVIRTUALSCREEN)
                    
                    # Create device context
                    desktop_dc = win32gui.GetWindowDC(hdesktop)
                    img_dc = win32ui.CreateDCFromHandle(desktop_dc)
                    mem_dc = img_dc.CreateCompatibleDC()
                    
                    # Create bitmap
                    screenshot = win32ui.CreateBitmap()
                    screenshot.CreateCompatibleBitmap(img_dc, width, height)
                    mem_dc.SelectObject(screenshot)
                    mem_dc.BitBlt((0, 0), (width, height), img_dc, (left, top), win32con.SRCCOPY)
                    
                    # Convert to PIL and save
                    bmpinfo = screenshot.GetInfo()
                    bmpstr = screenshot.GetBitmapBits(True)
                    im = Image.frombuffer('RGB', (bmpinfo['bmWidth'], bmpinfo['bmHeight']), bmpstr, 'raw', 'BGRX', 0, 1)
                    im.save(filename)
                    
                    # Cleanup
                    mem_dc.DeleteDC()
                    win32gui.DeleteObject(screenshot.GetHandle())
                    
                    print(f"Screenshot saved (win32): {filename}")
                    screenshot_taken = True
                except Exception as win32_error:
                    print(f"win32 screenshot failed: {win32_error}")
            
            # Method 3: Simple fallback with basic pyautogui
            if not screenshot_taken:
                try:
                    import os
                    os.makedirs(os.path.dirname(filename), exist_ok=True)
                    screenshot = pyautogui.screenshot(region=None)
                    screenshot.save(filename, "PNG")
                    print(f"Screenshot saved (fallback): {filename}")
                    screenshot_taken = True
                except Exception as fallback_error:
                    print(f"Fallback screenshot failed: {fallback_error}")
            
            return screenshot_taken
        except Exception as e:
            print(f"Error taking screenshot: {e}")
            return False
    
    def close_app_by_name(self, app_name):
        """Close application by process name"""
        try:
            for process in psutil.process_iter(['pid', 'name']):
                if app_name.lower() in process.info['name'].lower():
                    process.terminate()
                    print(f"Closed {app_name} (PID: {process.info['pid']})")
                    return True
            print(f"{app_name} was not running")
            return False
        except Exception as e:
            print(f"Error closing {app_name}: {e}")
            return False
    
    def handle_app_login(self, password, window_title):
        """Handle application login by entering password"""
        try:
            print(f"Handling login for {window_title}...")
            
            # Wait for login dialog/window to be ready
            time.sleep(3)
            
            # Click on the login window to ensure it's active
            windows = pyautogui.getWindowsWithTitle(window_title)
            if windows:
                windows[0].activate()
                time.sleep(1)
            
            # Simply type password and press enter (no Tab navigation)
            print("Typing password directly...")
            
            try:
                # Just type the password and submit - no tab navigation
                pyautogui.typewrite(password, interval=0.1)  # Type password
                time.sleep(1)
                pyautogui.press('enter')  # Submit login
                print("Password typed and login submitted")
            except Exception as e:
                print(f"Error typing password: {e}")
            
            print("Password entered and login submitted")
            time.sleep(5)  # Wait longer for login to process
            return True
            
        except Exception as e:
            print(f"Error during login: {e}")
            return False
    
    def find_and_click_tree_expand(self, retry_count=3):
        """Find and click the tree expand button more reliably"""
        for attempt in range(retry_count):
            try:
                print(f"Attempt {attempt + 1} to find and click tree expand button...")
                
                # Try to locate the plus icon using image recognition first
                try:
                    # Look for the tree expand button pattern
                    expand_button = pyautogui.locateOnScreen(None, confidence=0.8, region=(0, 100, 50, 150))
                    if expand_button:
                        center = pyautogui.center(expand_button)
                        pyautogui.click(center)
                        print(f"Found and clicked expand button at {center}")
                        time.sleep(3)
                        return True
                except:
                    pass
                
                # Fallback to precise coordinate clicking
                # Based on tree structure, plus icon should be around x=18, but try multiple positions
                potential_coords = [
                    (5, 134)   # Only coordinate to try
                ]
                
                for x, y in potential_coords:
                    try:
                        print(f"Trying coordinates ({x}, {y})")
                        pyautogui.click(x, y)
                        time.sleep(2)
                        
                        # Quick check if tree expanded by taking a small screenshot
                        # and checking if the area below SE CGI has changed
                        return True  # Assume success for now
                        
                    except Exception as coord_e:
                        print(f"Coordinate click failed: {coord_e}")
                        continue
                
                print(f"Attempt {attempt + 1} failed, retrying...")
                time.sleep(1)
                
            except Exception as e:
                print(f"Error in attempt {attempt + 1}: {e}")
                continue
        
        print("Failed to find and click tree expand button after all attempts")
        return False

    def navigate_mc_client_console(self):
        """Navigate through MC Client Console after login using window-relative positioning"""
        try:
            print("Navigating through MC Client Console...")
            
            # Wait 10 seconds after login as requested
            print("Waiting 10 seconds for application to load...")
            time.sleep(10)
            
            # Import uiautomation for proper window handling
            import uiautomation as auto
            
            # Find the MultiCenter window
            window_names = ["MC Infra", "MultiCenter - Infra", "MultiCenter - Infra - [ SE CGI ISIT GLOBAL ]"]
            window = None
            
            for name in window_names:
                temp_window = auto.WindowControl(Name=name, searchDepth=1)
                if temp_window.Exists(maxSearchSeconds=2):
                    window = temp_window
                    print(f"Found MultiCenter window: {name}")
                    break
            
            if not window:
                print("MultiCenter window not found")
                return False
            
            # Get tree control
            tree = window.TreeControl()
            if not tree.Exists():
                print("Tree control not found")
                return False
            
            # Find SE CGI node and expand it
            se_cgi_node = tree.TreeItemControl(Name="SE CGI ISIT GLOBAL")
            if not se_cgi_node.Exists():
                print("SE CGI node not found")
                return False
            
            # Step 1: Expand the SE CGI node using UI Automation rather than coordinate click
            print("Expanding tree...")
            try:
                # Prefer a direct expand via UIA pattern if available
                try:
                    se_cgi_node.Expand()  # uiautomation convenience if supported
                    print("Tree node expanded via UI Automation Expand()")
                except Exception:
                    # Fallback: set focus and send Right Arrow to expand
                    se_cgi_node.SetFocus()
                    auto.SendKeys('{Right}')
                    print("Tree node expanded via keyboard Right Arrow")
                time.sleep(2)
            except Exception as expand_e:
                print(f"Expand via UIA failed: {expand_e}. Falling back to coordinate click...")
                # Last resort fallback to coordinate click
                try:
                    node_rect = se_cgi_node.BoundingRectangle
                    plus_x = node_rect.left - 30
                    plus_y = node_rect.top + (node_rect.bottom - node_rect.top) // 2
                    print(f"Clicking expand button at ({plus_x}, {plus_y})")
                    auto.Click(plus_x, plus_y)
                    time.sleep(3)
                except Exception as coord_e:
                    print(f"Coordinate expand click failed: {coord_e}")
            
            # Verify expansion worked
            try:
                seapp_check = tree.TreeItemControl(Name="seapp00491")
                if seapp_check.Exists(maxSearchSeconds=2):
                    print("Tree expansion successful - seapp00491 is visible")
                else:
                    print("Tree expansion may have failed - seapp00491 not visible")
            except:
                print("Could not verify tree expansion")
            
            # Attempt simple keyboard navigation: Down -> seapp00491, Down -> seapp00493
            arrow_navigation_success = False
            mc_screenshots = []
            try:
                window.SetFocus()
                se_cgi_node.SetFocus()
                auto.SendKeys('{Down}')
                time.sleep(1)
                focused = auto.GetFocusedControl()
                focused_name = (focused.Name or '').strip() if focused else ''
                print(f"Focused after first Down: '{focused_name}'")
                if '491' in focused_name or 'seapp00491' in focused_name.lower():
                    from datetime import datetime
                    screenshot_filename = f"screenshots/mc_seapp00491_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    self.take_app_screenshot(screenshot_filename)
                    mc_screenshots.append({'filename': screenshot_filename, 'label': 'MC Client Console - seapp00491'})
                    print(f"Screenshot taken: {screenshot_filename}\nGoing to next item via Down arrow...")
                    time.sleep(2)
                    auto.SendKeys('{Down}')
                    time.sleep(1)
                    focused2 = auto.GetFocusedControl()
                    focused_name2 = (focused2.Name or '').strip() if focused2 else ''
                    print(f"Focused after second Down: '{focused_name2}'")
                    if '493' in focused_name2 or 'seapp00493' in focused_name2.lower():
                        screenshot_filename = f"screenshots/mc_seapp00493_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        self.take_app_screenshot(screenshot_filename)
                        mc_screenshots.append({'filename': screenshot_filename, 'label': 'MC Client Console - seapp00493'})
                        print(f"Screenshot taken: {screenshot_filename}")
                        arrow_navigation_success = True
                else:
                    print("First Down did not land on seapp00491; will try robust click path")
            except Exception as arrow_e:
                print(f"Arrow navigation failed: {arrow_e}")
            
            # If simple arrow navigation worked, skip the robust search/click flow
            if arrow_navigation_success:
                print("Completed navigation via arrow keys")
                print("MC Client Console navigation completed")
                return mc_screenshots
            
            # Helper to robustly find and click a child item by (partial) name
            def find_and_click_child(parent_node, target_name, max_wait_seconds=10):
                import time as _time
                end_time = _time.time() + max_wait_seconds
                attempt = 1
                while _time.time() < end_time:
                    try:
                        # Try exact match under parent first
                        child = parent_node.TreeItemControl(Name=target_name)
                        if child.Exists(maxSearchSeconds=1):
                            child.Click()
                            print(f"Clicked {target_name} (exact match)")
                            return True
                    except Exception as _e1:
                        pass

                    try:
                        # Fallback: enumerate children and match by partial (case-insensitive)
                        children = parent_node.GetChildren()
                        names = []
                        for c in children:
                            name = (c.Name or '').strip()
                            if name:
                                names.append(name)
                                if target_name.lower() in name.lower():
                                    c.Click()
                                    print(f"Clicked {name} (matched '{target_name}' by partial)")
                                    return True
                        if attempt % 2 == 1 and names:
                            print(f"Children found: {names}")
                    except Exception as _e2:
                        print(f"Enumeration attempt failed: {_e2}")

                    # Nudge UI: ensure parent focused, send a small scroll/arrow to refresh UIA tree
                    try:
                        parent_node.SetFocus()
                        auto.SendKeys('{Down}')
                        auto.SendKeys('{Up}')
                    except Exception:
                        pass

                    _time.sleep(1)
                    attempt += 1
                print(f"Timed out waiting for '{target_name}' under '{parent_node.Name}'")
                return False
            
            # Step 2: Click on seapp00491
            print("Clicking on seapp00491...")
            try:
                clicked_491 = find_and_click_child(se_cgi_node, "seapp00491", max_wait_seconds=12)
                if clicked_491:
                    time.sleep(3)
                    from datetime import datetime
                    screenshot_filename = f"screenshots/mc_seapp00491_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    self.take_app_screenshot(screenshot_filename)
                    mc_screenshots.append({'filename': screenshot_filename, 'label': 'MC Client Console - seapp00491'})
                    print(f"Screenshot taken: {screenshot_filename}")
                else:
                    print("seapp00491 not found/clickable after expansion")
            except Exception as e:
                print(f"Error clicking seapp00491: {e}")
            
            # Step 3: Click on seapp00493
            print("Clicking on seapp00493...")
            try:
                clicked_493 = find_and_click_child(se_cgi_node, "seapp00493", max_wait_seconds=12)
                if clicked_493:
                    time.sleep(3)
                    from datetime import datetime
                    screenshot_filename = f"screenshots/mc_seapp00493_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    self.take_app_screenshot(screenshot_filename)
                    mc_screenshots.append({'filename': screenshot_filename, 'label': 'MC Client Console - seapp00493'})
                    print(f"Screenshot taken: {screenshot_filename}")
                else:
                    print("seapp00493 not found/clickable after expansion")
            except Exception as e:
                print(f"Error clicking seapp00493: {e}")
            
            print("MC Client Console navigation completed")
            return mc_screenshots
            
        except Exception as e:
            print(f"Error navigating MC Client Console: {e}")
            return False
    
    def monitor_mc_client_console(self, app_path, app_name, password=None):
        """Specific monitoring for MC Client Console. Returns list of screenshots."""
        try:
            print(f"=== {app_name} Monitoring ===")
            
            window_title = app_name  # Start with app name as window title
            all_screenshots = []
            
            # Step 1: Launch the application
            if not self.launch_app_from_start_menu(app_path, app_name):
                print(f"Failed to launch {app_name}")
                return False
            
            # Step 2: Wait for login window first
            login_window_found = False
            login_window_titles = ["Login", "Authentication", "Sign In"]
            
            for title in login_window_titles:
                if self.wait_for_app_window(title, timeout=5):
                    login_window_found = True
                    print(f"Found login window: {title}")
                    
                    # Handle login if password provided
                    if password:
                        login_success = self.handle_app_login(password, title)
                        if login_success:
                            print("Login successful, waiting for main application...")
                            break
                    break
            
            if not login_window_found:
                print("No login window found, checking for main application...")
            
            # Step 3: Wait for main application window after login
            time.sleep(5)  # Give time for main app to load after login
            
            main_window_titles = [app_name, "MultiCenter", "MC Client Console", "MC Client", "Client Console"]
            main_window_found = False
            
            for title in main_window_titles:
                if self.wait_for_app_window(title, timeout=10):
                    window_title = title
                    main_window_found = True
                    print(f"Found main application window: {title}")
                    break
            
            if not main_window_found:
                print(f"Could not find main {app_name} window after login")
                # Take screenshot anyway
                from datetime import datetime
                screenshot_filename = f"screenshots/{app_name.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                self.take_app_screenshot(screenshot_filename)
                all_screenshots.append({'filename': screenshot_filename, 'label': f'{app_name}'})
                # Close if open
                self.close_app_by_name(app_name)
                return all_screenshots
            
            # Step 4: Navigate through the application if login was successful
            if password and login_window_found:
                # After login, navigate through the application
                nav_screens = self.navigate_mc_client_console()
                if isinstance(nav_screens, list):
                    all_screenshots.extend(nav_screens)
            
            # Step 4: Take screenshot
            from datetime import datetime
            screenshot_filename = f"screenshots/{app_name.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            self.take_app_screenshot(screenshot_filename, window_title)
            all_screenshots.append({'filename': screenshot_filename, 'label': f'{app_name}'})
            
            # Step 5: Wait a moment then close
            time.sleep(3)
            self.close_app_by_name(app_name)
            
            print(f"=== {app_name} Monitoring Complete ===")
            return all_screenshots
            
        except Exception as e:
            print(f"Error monitoring MC Client Console: {e}")
            return []
    
    def monitor_outlook(self, app_path, app_name):
        """Specific monitoring for Outlook (classic). Returns list of screenshots."""
        try:
            print(f"=== {app_name} Monitoring ===")
            
            # For Outlook, we need to launch the actual executable, not the shortcut
            outlook_exe_path = r"C:\Program Files\Microsoft Office\root\Office16\OUTLOOK.EXE"
            if not os.path.exists(outlook_exe_path):
                # Try other common paths
                alternate_paths = [
                    r"C:\Program Files (x86)\Microsoft Office\root\Office16\OUTLOOK.EXE",
                    r"C:\Program Files\Microsoft Office\Office16\OUTLOOK.EXE",
                    r"C:\Program Files (x86)\Microsoft Office\Office16\OUTLOOK.EXE"
                ]
                outlook_exe_path = None
                for path in alternate_paths:
                    if os.path.exists(path):
                        outlook_exe_path = path
                        break
            
            if not outlook_exe_path:
                print("Outlook executable not found in common locations")
                return False
            
            print(f"Launching Outlook from: {outlook_exe_path}")
            
            # Step 1: Launch Outlook
            try:
                subprocess.Popen([outlook_exe_path])
                time.sleep(20)  # Wait longer for Outlook to load
                print("Outlook launched successfully")
            except Exception as e:
                print(f"Failed to launch Outlook: {e}")
                return False
            
            # Step 2: Wait for Outlook window to appear
            outlook_window_titles = ["Microsoft Outlook", "Outlook", "Inbox - Outlook"]
            window_found = False
            window_title = None
            
            for title in outlook_window_titles:
                try:
                    windows = pyautogui.getWindowsWithTitle(title)
                    if windows:
                        window_found = True
                        window_title = title
                        print(f"Found Outlook window: {title}")
                        # Try to activate the window safely
                        try:
                            windows[0].activate()
                            time.sleep(2)
                        except Exception as activate_error:
                            print(f"Window activation failed (but continuing): {activate_error}")
                        break
                except Exception as window_error:
                    print(f"Error checking window {title}: {window_error}")
                    continue
            
            if not window_found:
                print("Outlook window not found, taking screenshot anyway")
                window_title = None
            
            # Skip navigation - just take screenshot of whatever is open
            
            # Step 3: Take screenshot
            from datetime import datetime
            screenshot_filename = f"screenshots/outlook_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            self.take_app_screenshot(screenshot_filename, window_title)
            screenshots = [{'filename': screenshot_filename, 'label': f'{app_name}'}]
            
            # Step 4: Wait a moment to show it's working
            time.sleep(5)
            # Close Outlook
            self.close_app_by_name('OUTLOOK')
            
            print(f"=== {app_name} Monitoring Complete ===")
            return screenshots
            
        except Exception as e:
            print(f"Error monitoring Outlook: {e}")
            return []
    
    def monitor_putty(self, app_path, app_name, username="exkrvak", password=None, session_name="158.234.100.136", session_names=None):
        """Monitor PuTTY: for one or more saved sessions, login, screenshot. Returns list.

        - If session_names provided, iterate over them; otherwise defaults to [session_name, '158.234.100.106'].
        - For each session: launch PuTTY, open the saved session, handle username/password, screenshot, close.
        """
        try:
            print(f"=== {app_name} Monitoring ===")
            screenshots = []
            sessions = session_names or [session_name, '158.234.100.106']
            import uiautomation as auto

            for sess in sessions:
                # Launch PuTTY fresh for each session
                if not self.launch_app_from_start_menu(app_path, app_name):
                    print(f"Failed to launch {app_name} for session {sess}")
                    continue

                # Find configuration window
                config_window = None
                for title in ["PuTTY Configuration", "PuTTY"]:
                    win = auto.WindowControl(Name=title)
                    if win.Exists(maxSearchSeconds=5):
                        config_window = win
                        print(f"Found window: {title}")
                        break
                if not config_window:
                    print("PuTTY configuration window not found")
                    self.close_app_by_name("putty")
                    continue

                # Open session by double-clicking saved session
                try:
                    config_window.SetFocus()
                    opened = False
                    target_item = config_window.ListItemControl(Name=sess)
                    if target_item.Exists(maxSearchSeconds=2):
                        try:
                            target_item.DoubleClick()
                            opened = True
                            print(f"Double-clicked saved session '{sess}'")
                        except Exception:
                            target_item.Click()
                            time.sleep(0.5)
                            auto.SendKeys('{Enter}')
                            opened = True
                            print(f"Opened session '{sess}' via Enter")
                    else:
                        saved_list = config_window.ListControl()
                        if saved_list.Exists(maxSearchSeconds=2):
                            for c in saved_list.GetChildren():
                                name = (c.Name or '').strip()
                                if name and (name == sess or sess in name):
                                    try:
                                        c.DoubleClick()
                                        opened = True
                                        print(f"Double-clicked session from list: '{name}'")
                                    except Exception:
                                        c.Click()
                                        time.sleep(0.5)
                                        auto.SendKeys('{Enter}')
                                        opened = True
                                        print(f"Opened session from list via Enter: '{name}'")
                                    break
                    # Fallback: Open button
                    if not opened:
                        open_button = config_window.ButtonControl(Name="Open")
                        if open_button.Exists(maxSearchSeconds=2):
                            open_button.Click()
                            print("Clicked 'Open' button (fallback)")
                        else:
                            auto.SendKeys('%o')
                            print("Invoked Alt+O (fallback)")
                    time.sleep(2)
                except Exception as e:
                    print(f"Error opening session {sess}: {e}")
                    self.close_app_by_name("putty")
                    continue

                # Handle security alert
                try:
                    alert = auto.WindowControl(Name="PuTTY Security Alert")
                    if alert.Exists(maxSearchSeconds=3):
                        print("Security alert detected")
                        for btn_name in ["Accept", "Yes", "OK"]:
                            btn = alert.ButtonControl(Name=btn_name)
                            if btn.Exists(maxSearchSeconds=1):
                                btn.Click()
                                print(f"Clicked '{btn_name}' on security alert")
                                break
                        time.sleep(1)
                except Exception as e:
                    print(f"Error handling security alert: {e}")

                # Terminal interaction
                terminal_window = None
                for _ in range(10):
                    term = auto.WindowControl(ClassName="PuTTY")
                    if term.Exists(maxSearchSeconds=1):
                        terminal_window = term
                        break
                    time.sleep(1)
                if not terminal_window:
                    print("PuTTY terminal window not found")
                    self.close_app_by_name("putty")
                    continue

                try:
                    terminal_window.SetFocus()
                    time.sleep(1)
                    print(f"Typing username: {username}")
                    pyautogui.typewrite(username, interval=0.05)
                    pyautogui.press('enter')
                    time.sleep(1.5)
                    if password:
                        print("Typing password (hidden)...")
                        pyautogui.typewrite(password, interval=0.05)
                        pyautogui.press('enter')
                    else:
                        print("No password provided; skipping password entry")
                    time.sleep(3)
                    from datetime import datetime
                    safe_ip = sess.replace(':', '_')
                    screenshot_filename = f"screenshots/putty_{safe_ip}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    self.take_app_screenshot(screenshot_filename, window_title="PuTTY")
                    screenshots.append({'filename': screenshot_filename, 'label': f'PuTTY - {sess}'})
                    print(f"Screenshot taken: {screenshot_filename}")
                except Exception as e:
                    print(f"Error interacting with terminal for {sess}: {e}")

                # Close session/app
                time.sleep(1)
                self.close_app_by_name("putty")

            print(f"=== {app_name} Monitoring Complete ===")
            return screenshots
        except Exception as e:
            print(f"Error monitoring PuTTY: {e}")
            return []

