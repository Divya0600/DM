from docx import Document
from docx.shared import Inches
from datetime import datetime
import os

class ReportGenerator:
    def __init__(self):
        self.document = Document()
        self.document.add_heading('Application Monitoring Report', 0)
        self.document.add_paragraph(f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        
    def add_screenshot(self, url, screenshot_path, status):
        self.document.add_heading(f'URL: {url}', level=2)
        self.document.add_paragraph(f'Status: {status}')
        self.document.add_paragraph(f'Timestamp: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        
        if os.path.exists(screenshot_path):
            self.document.add_picture(screenshot_path, width=Inches(6))
        else:
            self.document.add_paragraph('Screenshot not available')
        
        self.document.add_page_break()
        
    def save_report(self, filename):
        self.document.save(filename)
        print(f"Report saved: {filename}")