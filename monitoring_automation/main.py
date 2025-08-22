import os
from datetime import datetime
from browser_manager import BrowserManager
from report_generator import ReportGenerator
from app_manager import AppManager

def load_urls(config_file):
    urls = []
    with open(config_file, 'r') as file:
        for line in file:
            line = line.strip()
            if line:
                parts = line.split(',')
                if len(parts) == 1:
                    urls.append({'url': parts[0], 'username': None, 'password': None})
                elif len(parts) == 3:
                    urls.append({'url': parts[0], 'username': parts[1], 'password': parts[2]})
    return urls

def load_apps(config_file):
    apps = []
    try:
        with open(config_file, 'r') as file:
            for line in file:
                line = line.strip()
                if line:
                    parts = line.split(',')
                    if len(parts) >= 2:
                        app_info = {
                            'path': parts[0],
                            'name': parts[1],
                            'password': parts[2] if len(parts) > 2 else None
                        }
                        apps.append(app_info)
    except FileNotFoundError:
        print("Apps config file not found, skipping application monitoring")
    return apps

def main():
    print("=== Application Monitoring Started ===")
    print("Please ensure VPN is connected before proceeding.")
    input("Press Enter to continue after connecting to VPN...")
    
    config_file = "config/urls.txt"
    screenshot_dir = "screenshots"
    report_dir = "reports"
    
    os.makedirs(screenshot_dir, exist_ok=True)
    os.makedirs(report_dir, exist_ok=True)
    
    urls = load_urls(config_file)
    browser = BrowserManager()
    report = ReportGenerator()
    
    try:
        browser.setup_browser()
        
        print("=== Starting URL Monitoring ===")
        for i, url_data in enumerate(urls):
            print(f"Processing URL {i+1}: {url_data['url']}")
            
            try:
                browser.navigate_to_url(url_data['url'])
                
                if url_data['username'] and url_data['password']:
                    login_success = browser.login(url_data['username'], url_data['password'])
                    if login_success:
                        status = "Login Successful"
                        # Special handling for Quality Center admin (LDAP testing)
                        if "webadmin" in url_data['url'] and "#/users" in url_data['url']:
                            ldap_screenshots = browser.navigate_quality_center_admin(url_data['url'])
                            if ldap_screenshots:
                                status += f" - Multi LDAP Settings ({len(ldap_screenshots)} LDAP tests)"
                                # Add each LDAP screenshot to report
                                for ldap_shot in ldap_screenshots:
                                    report.add_screenshot(
                                        f"{url_data['url']} - {ldap_shot['name']}", 
                                        ldap_shot['filename'], 
                                        f"LDAP Test: {ldap_shot['name']}"
                                    )
                                    print(f"Added LDAP screenshot to report: {ldap_shot['name']}")
                            else:
                                status += " - Navigation Failed"
                        # Special handling for Quality Center webrunner OR webadmin login pages
                        elif "webrunner" in url_data['url'] or "#/login" in url_data['url']:
                            webrunner_success = browser.handle_webrunner_login()
                            status += " - Login Complete + Defects Page" if webrunner_success else " - Login Failed"
                    else:
                        status = "Login Failed"
                else:
                    status = "Page Loaded"
                
                screenshot_filename = f"{screenshot_dir}/screenshot_{i+1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                browser.take_screenshot(screenshot_filename)
                
                report.add_screenshot(url_data['url'], screenshot_filename, status)
                print(f"Screenshot saved: {screenshot_filename}")
                
            except Exception as e:
                print(f"Error processing {url_data['url']}: {str(e)}")
                report.add_screenshot(url_data['url'], "", f"Error: {str(e)}")
    
    finally:
        browser.close_browser()
        
        # Monitor desktop applications
        print("\n=== Starting Application Monitoring ===")
        app_manager = AppManager()
        apps_config = "config/apps.txt"
        apps = load_apps(apps_config)
        
        for i, app_data in enumerate(apps):
            print(f"Processing Application {i+1}: {app_data['name']}")
            
            try:
                # Determine which monitoring method to use based on app name
                if "outlook" in app_data['name'].lower():
                    screenshots = app_manager.monitor_outlook(
                        app_data['path'], 
                        app_data['name']
                    )
                elif "putty" in app_data['name'].lower():
                    # Support two sessions 136 and 106, username from config if provided
                    screenshots = app_manager.monitor_putty(
                        app_data['path'],
                        app_data['name'],
                        app_data.get('username', 'exkrvak'),
                        app_data.get('password'),
                        session_names=["158.234.100.136", "158.234.100.106"]
                    )
                else:
                    screenshots = app_manager.monitor_mc_client_console(
                        app_data['path'], 
                        app_data['name'], 
                        app_data['password']
                    )
                # Add each screenshot to the report in order taken
                if screenshots and isinstance(screenshots, list):
                    for shot in screenshots:
                        label = shot.get('label') or f"{app_data['name']} Application"
                        filename = shot.get('filename') or ""
                        status = "Captured"
                        report.add_screenshot(label, filename, status)
                else:
                    report.add_screenshot(f"{app_data['name']} Application", "", "No screenshots captured")
                    
            except Exception as e:
                print(f"Error monitoring {app_data['name']}: {e}")
                report.add_screenshot(f"{app_data['name']} Application", "", f"Error: {str(e)}")
        
        # Save the final report after ALL monitoring is complete
        report_filename = f"{report_dir}/monitoring_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        report.save_report(report_filename)
        
        print("=== Monitoring Complete ===")
        print(f"Report generated: {report_filename}")

if __name__ == "__main__":
    main()