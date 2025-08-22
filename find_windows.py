import uiautomation as auto
import pyautogui

def list_all_windows():
    """List all visible windows to help identify MultiCenter"""
    print("=== All Visible Windows ===")
    
    try:
        # Method 1: Using pyautogui
        print("\n--- Method 1: PyAutoGUI Windows ---")
        windows = pyautogui.getAllWindows()
        for i, window in enumerate(windows[:20]):  # Show first 20
            try:
                if window.title.strip():  # Only show windows with titles
                    print(f"{i+1:2d}. Title: '{window.title}' | Size: {window.size} | Position: {window.topleft}")
            except:
                continue
    except Exception as e:
        print(f"PyAutoGUI method failed: {e}")
    
    try:
        # Method 2: Using UI Automation
        print("\n--- Method 2: UI Automation Windows ---")
        root = auto.GetRootControl()
        windows = root.GetChildren()
        
        for i, window in enumerate(windows[:20]):  # Show first 20
            try:
                name = getattr(window, 'Name', 'No Name')
                class_name = getattr(window, 'ClassName', 'No Class')
                automation_id = getattr(window, 'AutomationId', 'No ID')
                
                if name and name.strip() and name != 'Desktop':
                    print(f"{i+1:2d}. Name: '{name}' | Class: '{class_name}' | ID: '{automation_id}'")
                    
                    # Check if this might be MultiCenter
                    if any(keyword in name.lower() for keyword in ['multicenter', 'client', 'mc', 'console']):
                        print(f"    *** POTENTIAL MATCH: {name} ***")
                        
            except Exception as e:
                continue
                
    except Exception as e:
        print(f"UI Automation method failed: {e}")

def find_multicenter_specifically():
    """Try to find MultiCenter with various search patterns"""
    print("\n=== Searching for MultiCenter Specifically ===")
    
    search_patterns = [
        "MultiCenter",
        "MC Client Console", 
        "MC Client",
        "Client Console",
        "Client",
        "*MultiCenter*",
        "*Client*",
        "*MC*"
    ]
    
    for pattern in search_patterns:
        try:
            print(f"\nTrying pattern: '{pattern}'")
            
            if pattern.startswith('*') and pattern.endswith('*'):
                # Partial matching
                root = auto.GetRootControl()
                windows = root.GetChildren()
                search_term = pattern.strip('*').lower()
                
                for window in windows:
                    try:
                        name = getattr(window, 'Name', '')
                        if name and search_term in name.lower():
                            print(f"  FOUND: '{name}'")
                            return window
                    except:
                        continue
            else:
                # Exact matching
                window = auto.WindowControl(Name=pattern, searchDepth=1)
                if window.Exists(maxSearchSeconds=2):
                    print(f"  FOUND: '{pattern}'")
                    return window
                    
        except Exception as e:
            print(f"  Error with pattern '{pattern}': {e}")
    
    print("No MultiCenter window found with any pattern")
    return None

if __name__ == "__main__":
    print("Window Detection Script")
    print("Make sure MultiCenter is open and visible!")
    input("Press Enter when ready...")
    
    list_all_windows()
    find_multicenter_specifically()
    
    print("\n=== Instructions ===")
    print("1. Look for your MultiCenter application in the list above")
    print("2. Note the exact window title/name")
    print("3. Update the multicenter_uia_automation.py script with the correct name")