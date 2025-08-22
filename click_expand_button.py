import uiautomation as auto
import time

def click_expand_button():
    """Click the expand button for SE CGI ISIT GLOBAL node"""
    try:
        # Find MultiCenter window
        window = auto.WindowControl(Name="MultiCenter - Infra - [ SE CGI ISIT GLOBAL ]", searchDepth=1)
        if not window.Exists(maxSearchSeconds=5):
            print("MultiCenter window not found")
            return False
        
        print("Found MultiCenter window")
        window.SetFocus()
        time.sleep(1)
        
        # Find tree control
        tree = window.TreeControl()
        if not tree.Exists(maxSearchSeconds=3):
            print("Tree control not found")
            return False
        
        print("Found tree control")
        
        # Find SE CGI node
        se_cgi_node = tree.TreeItemControl(Name="SE CGI ISIT GLOBAL")
        if not se_cgi_node.Exists(maxSearchSeconds=3):
            print("SE CGI node not found")
            return False
        
        print("Found SE CGI node")
        
        # Get the position of the SE CGI node
        rect = se_cgi_node.BoundingRectangle
        print(f"SE CGI Position: left={rect.left}, top={rect.top}, right={rect.right}, bottom={rect.bottom}")
        
        # Calculate where the expand button should be
        # The expand button is typically 16-20 pixels to the left of the text
        expand_x = rect.left - 30  # 16 pixels to the left
        expand_y = rect.top + (rect.bottom - rect.top) // 2  # Middle of the node height
        
        print(f"Calculated expand button position: ({expand_x}, {expand_y})")
        
        # First, let's try to see what's at that position
        try:
            control_at_pos = auto.ControlFromPoint(expand_x, expand_y)
            if control_at_pos:
                name = getattr(control_at_pos, 'Name', 'No Name')
                control_type = getattr(control_at_pos, 'ControlTypeName', 'Unknown')
                print(f"Control at expand position: {control_type} - '{name}'")
        except Exception as e:
            print(f"Could not get control at position: {e}")
        
        # Click on the calculated expand button position
        print(f"Clicking expand button at ({expand_x}, {expand_y})")
        auto.Click(expand_x, expand_y)
        
        # Wait for expansion
        time.sleep(2)
        
        # Check if expansion worked by looking for child nodes
        try:
            # Look for seapp00491 and seapp00493 nodes
            seapp1 = tree.TreeItemControl(Name="seapp00491")
            seapp2 = tree.TreeItemControl(Name="seapp00493") 
            
            if seapp1.Exists(maxSearchSeconds=2) and seapp2.Exists(maxSearchSeconds=2):
                print("SUCCESS: Tree expanded - child nodes are now visible!")
                return True
            else:
                print("Tree may not have expanded - child nodes not found")
                return False
                
        except Exception as e:
            print(f"Error checking for child nodes: {e}")
            return False
        
    except Exception as e:
        print(f"Error clicking expand button: {e}")
        return False

def try_multiple_expand_positions():
    """Try clicking at multiple positions around the SE CGI node"""
    try:
        window = auto.WindowControl(Name="MultiCenter - Infra - [ SE CGI ISIT GLOBAL ]", searchDepth=1)
        if not window.Exists(maxSearchSeconds=5):
            print("MultiCenter window not found")
            return False
        
        window.SetFocus()
        tree = window.TreeControl()
        se_cgi_node = tree.TreeItemControl(Name="SE CGI ISIT GLOBAL")
        
        if not se_cgi_node.Exists():
            print("SE CGI node not found")
            return False
        
        rect = se_cgi_node.BoundingRectangle
        node_middle_y = rect.top + (rect.bottom - rect.top) // 2
        
        # Try multiple x positions to the left of the text
        positions_to_try = [
            (16, 134),  # 16px left
           # 8px left
        ]
        
        for i, (x, y) in enumerate(positions_to_try):
            print(f"\nTrying position {i+1}: ({x}, {y})")
            
            # Click the position
            auto.Click(x, y)
            time.sleep(1)
            
            # Check if tree expanded
            seapp1 = tree.TreeItemControl(Name="seapp00491")
            if seapp1.Exists(maxSearchSeconds=1):
                print(f"SUCCESS! Expand button found at position ({x}, {y})")
                return True
            else:
                print(f"Position ({x}, {y}) did not expand the tree")
        
        print("None of the positions successfully expanded the tree")
        return False
        
    except Exception as e:
        print(f"Error trying multiple positions: {e}")
        return False

if __name__ == "__main__":
    print("Expand Button Clicker")
    print("Make sure MultiCenter is open!")
    print("1. Try calculated expand button position")
    print("2. Try multiple positions around SE CGI node")
    
    choice = input("Enter choice (1-2): ").strip()
    
    if choice == "1":
        success = click_expand_button()
    elif choice == "2":
        success = try_multiple_expand_positions()
    else:
        print("Invalid choice")
        success = False
    
    if success:
        print("\nTree expansion successful!")
    else:
        print("\nTree expansion failed.")