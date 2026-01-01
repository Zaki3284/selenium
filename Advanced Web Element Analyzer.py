from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import json
import csv
import threading
import time
import os
import pyperclip


class WebElementAnalyzer:
    def __init__(self):
        self.driver = None
        self.root = tk.Tk()
        self.root.title("Advanced Web Element Analyzer")
        self.root.geometry("1300x850")
        
        # Storage variables
        self.all_elements = []
        self.filtered_elements = []
        self.search_results = []
        self.highlight_enabled = False
        self.current_selected_element = None
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Setup color scheme
        bg_color = "#f5f5f5"
        button_color = "#3498db"
        highlight_color = "#2ecc71"
        
        self.root.configure(bg=bg_color)
        
        # Title Frame
        title_frame = tk.Frame(self.root, bg=bg_color, height=60)
        title_frame.pack(fill="x", padx=10, pady=5)
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="🔍 Advanced Web Element Analyzer", 
                font=("Arial", 18, "bold"), bg=bg_color, fg="#2c3e50").pack(pady=10)
        
        # URL Input Frame
        input_frame = tk.Frame(self.root, bg=bg_color)
        input_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(input_frame, text="Website URL:", bg=bg_color, 
                font=("Arial", 12)).grid(row=0, column=0, sticky="w", padx=5)
        
        self.url_entry = tk.Entry(input_frame, width=70, font=("Arial", 12))
        self.url_entry.grid(row=0, column=1, padx=5, pady=5)
        self.url_entry.insert(0, "https://example.com")
        
        # Control Buttons Frame
        button_frame = tk.Frame(self.root, bg=bg_color)
        button_frame.pack(fill="x", padx=20, pady=10)
        
        # Create all buttons
        self.create_buttons(button_frame, button_color, highlight_color)
        
        # Filter Frame
        filter_frame = tk.Frame(self.root, bg=bg_color)
        filter_frame.pack(fill="x", padx=20, pady=10)
        self.create_filters(filter_frame, bg_color)
        
        # Search Frame
        search_frame = tk.Frame(self.root, bg=bg_color)
        search_frame.pack(fill="x", padx=20, pady=5)
        self.create_search_frame(search_frame, bg_color)
        
        # Create Notebook (Tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Create all tabs
        self.create_elements_tab()
        self.create_details_tab()
        self.create_selenium_tab()
        
        # Status Bar
        self.status_bar = tk.Label(self.root, text="Ready", bd=1, relief="sunken", 
                                 anchor="w", bg="#e0e0e0", font=("Arial", 10))
        self.status_bar.pack(side="bottom", fill="x", padx=10, pady=5)
    
    def create_buttons(self, parent_frame, button_color, highlight_color):
        """Create control buttons"""
        self.start_btn = tk.Button(parent_frame, text="Start Analysis", 
                                  bg=button_color, fg="white", font=("Arial", 12),
                                  command=self.start_analysis, width=15)
        self.start_btn.pack(side="left", padx=5)
        
        self.refresh_btn = tk.Button(parent_frame, text="Refresh Page", 
                                    bg="#9b59b6", fg="white", font=("Arial", 12),
                                    command=self.refresh_page, width=15, state="disabled")
        self.refresh_btn.pack(side="left", padx=5)
        
        self.quit_btn = tk.Button(parent_frame, text="Close Browser", 
                                 bg="#e74c3c", fg="white", font=("Arial", 12),
                                 command=self.quit_driver, width=15)
        self.quit_btn.pack(side="left", padx=5)
        
        self.export_btn = tk.Button(parent_frame, text="Export Data", 
                                   bg="#27ae60", fg="white", font=("Arial", 12),
                                   command=self.export_data, width=15, state="disabled")
        self.export_btn.pack(side="left", padx=5)
        
        self.highlight_btn = tk.Button(parent_frame, text="Toggle Highlight", 
                                      bg="#f39c12", fg="white", font=("Arial", 12),
                                      command=self.toggle_highlight, width=15, state="disabled")
        self.highlight_btn.pack(side="left", padx=5)
        
        # NEW: Quick Copy Selector Button
        self.copy_quick_btn = tk.Button(parent_frame, text="Copy Best Selector", 
                                       bg="#e67e22", fg="white", font=("Arial", 12),
                                       command=self.copy_best_selector_simple, width=15, state="disabled")
        self.copy_quick_btn.pack(side="left", padx=5)
        
        # NEW: Find by Text Button
        self.find_text_btn = tk.Button(parent_frame, text="Find by Text", 
                                      bg="#16a085", fg="white", font=("Arial", 12),
                                      command=self.find_by_text_simple, width=15, state="disabled")
        self.find_text_btn.pack(side="left", padx=5)
    
    def create_filters(self, parent_frame, bg_color):
        """Create filter options"""
        tk.Label(parent_frame, text="Filter Elements:", bg=bg_color, 
                font=("Arial", 11)).grid(row=0, column=0, sticky="w")
        
        self.filter_var = tk.StringVar(value="all")
        filters = [
            ("All Elements", "all"),
            ("Links Only", "links"),
            ("Inputs Only", "inputs"),
            ("Buttons Only", "buttons"),
            ("With ID", "with_id"),
            ("With Unique Selector", "unique"),
            ("Clickable Elements", "clickable")
        ]
        
        for i, (text, value) in enumerate(filters):
            tk.Radiobutton(parent_frame, text=text, variable=self.filter_var, 
                         value=value, bg=bg_color, command=self.filter_elements).grid(row=0, column=i+1, padx=5)
    
    def create_search_frame(self, parent_frame, bg_color):
        """Create search frame"""
        tk.Label(parent_frame, text="Search:", bg=bg_color, 
                font=("Arial", 11)).grid(row=0, column=0, sticky="w", padx=5)
        
        self.search_entry = tk.Entry(parent_frame, width=50, font=("Arial", 11))
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_entry.bind("<KeyRelease>", self.search_elements)
    
    def create_elements_tab(self):
        """Create elements tab with Treeview"""
        elements_frame = ttk.Frame(self.notebook)
        self.notebook.add(elements_frame, text="Discovered Elements")
        
        # Treeview for elements with scrollbar
        self.elements_tree = ttk.Treeview(elements_frame, columns=("ID", "Class", "Text", "Tag", "Best Selector"), show="headings")
        
        # Define columns
        columns = ["ID", "Class", "Text", "Tag", "Best Selector"]
        for col in columns:
            self.elements_tree.heading(col, text=col)
            self.elements_tree.column(col, width=120 if col != "Text" else 250)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(elements_frame, orient="vertical", command=self.elements_tree.yview)
        self.elements_tree.configure(yscrollcommand=scrollbar.set)
        
        self.elements_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind double-click event
        self.elements_tree.bind("<Double-1>", self.on_element_select)
    
    def create_details_tab(self):
        """Create element details tab"""
        details_frame = ttk.Frame(self.notebook)
        self.notebook.add(details_frame, text="Element Details")
        
        # Details text with copy buttons
        details_top_frame = tk.Frame(details_frame)
        details_top_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Label(details_top_frame, text="Element Details:", font=("Arial", 12, "bold")).pack(side="left")
        
        self.copy_selector_btn = tk.Button(details_top_frame, text="Copy Best Selector", 
                                          bg="#2ecc71", fg="white", font=("Arial", 10),
                                          command=self.copy_best_selector, width=15, state="disabled")
        self.copy_selector_btn.pack(side="right", padx=5)
        
        self.copy_xpath_btn = tk.Button(details_top_frame, text="Copy XPath", 
                                       bg="#9b59b6", fg="white", font=("Arial", 10),
                                       command=self.copy_xpath, width=12, state="disabled")
        self.copy_xpath_btn.pack(side="right", padx=5)
        
        self.copy_css_btn = tk.Button(details_top_frame, text="Copy CSS", 
                                     bg="#3498db", fg="white", font=("Arial", 10),
                                     command=self.copy_css, width=10, state="disabled")
        self.copy_css_btn.pack(side="right", padx=5)
        
        self.details_text = scrolledtext.ScrolledText(details_frame, width=80, height=20, font=("Arial", 11))
        self.details_text.pack(fill="both", expand=True, padx=10, pady=5)
    
    def create_selenium_tab(self):
        """Create selenium code tab"""
        selenium_frame = ttk.Frame(self.notebook)
        self.notebook.add(selenium_frame, text="Selenium Code")
        
        # Code area with copy button
        code_top_frame = tk.Frame(selenium_frame)
        code_top_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Label(code_top_frame, text="Generated Selenium Code:", font=("Arial", 12, "bold")).pack(side="left")
        
        self.copy_code_btn = tk.Button(code_top_frame, text="Copy Code", 
                                      bg="#2ecc71", fg="white", font=("Arial", 10),
                                      command=self.copy_selenium_code, width=12)
        self.copy_code_btn.pack(side="right", padx=5)
        
        self.selenium_code_text = scrolledtext.ScrolledText(selenium_frame, width=80, height=20, font=("Courier", 10))
        self.selenium_code_text.pack(fill="both", expand=True, padx=10, pady=5)
    
    # ========== BROWSER SETUP METHODS ==========
    
    def setup_driver(self):
        """Setup Chrome browser"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument("--start-maximized")
            
            # Try using webdriver-manager automatically
            try:
                from selenium.webdriver.chrome.service import Service
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except:
                # Fallback to local path
                chromedriver_path = os.path.join(os.path.dirname(__file__), "chromedriver")
                if os.name == "nt":
                    chromedriver_path += ".exe"
                
                if os.path.exists(chromedriver_path):
                    service = ChromeService(executable_path=chromedriver_path)
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                else:
                    messagebox.showwarning("Warning", "ChromeDriver not found. Please install it.")
                    return False
            
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to setup browser: {str(e)}")
            return False
    
    # ========== ANALYSIS METHODS ==========
    
    def start_analysis(self):
        """Start website analysis"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("Warning", "Please enter a website URL")
            return
        
        if not url.startswith("http"):
            url = "https://" + url
        
        self.status_bar.config(text="Loading website...")
        self.start_btn.config(state="disabled")
        
        # Run in separate thread
        thread = threading.Thread(target=self.analyze_website, args=(url,))
        thread.daemon = True
        thread.start()
    
    def analyze_website(self, url):
        """Analyze website and collect elements"""
        try:
            if not self.driver:
                if not self.setup_driver():
                    return
            
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            time.sleep(3)  # Additional wait for dynamic content
            
            # Collect all elements
            self.all_elements = []
            elements = self.driver.find_elements(By.XPATH, "//*")
            
            for idx, elem in enumerate(elements):
                try:
                    tag_name = elem.tag_name.lower()
                    elem_id = elem.get_attribute("id") or ""
                    elem_class = elem.get_attribute("class") or ""
                    elem_text = elem.text.strip()[:100] if elem.text else ""
                    
                    # Generate best selector
                    best_selector = self.generate_best_selector(elem, tag_name, elem_id, elem_class, elem_text)
                    
                    elem_info = {
                        'index': idx,
                        'tag': tag_name,
                        'id': elem_id,
                        'class': elem_class,
                        'text': elem_text,
                        'name': elem.get_attribute("name") or "",
                        'type': elem.get_attribute("type") or "",
                        'href': elem.get_attribute("href") or "",
                        'value': elem.get_attribute("value") or "",
                        'placeholder': elem.get_attribute("placeholder") or "",
                        'xpath': self.get_xpath(elem),
                        'css_selector': self.get_css_selector(elem, tag_name, elem_id, elem_class),
                        'best_selector': best_selector,
                        'element': elem
                    }
                    
                    self.all_elements.append(elem_info)
                    
                except Exception as e:
                    continue  # Skip elements that can't be read
            
            self.root.after(0, self.display_elements)
            self.root.after(0, lambda: self.status_bar.config(text=f"Found {len(self.all_elements)} elements"))
            self.root.after(0, lambda: self.start_btn.config(state="normal"))
            self.root.after(0, lambda: self.refresh_btn.config(state="normal"))
            self.root.after(0, lambda: self.export_btn.config(state="normal"))
            self.root.after(0, lambda: self.highlight_btn.config(state="normal"))
            self.root.after(0, lambda: self.copy_quick_btn.config(state="normal"))
            self.root.after(0, lambda: self.find_text_btn.config(state="normal"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to analyze website: {str(e)}"))
            self.root.after(0, lambda: self.status_bar.config(text="Failed to analyze website"))
            self.root.after(0, lambda: self.start_btn.config(state="normal"))
    
    # ========== SELECTOR GENERATION METHODS ==========
    
    def generate_best_selector(self, element, tag, elem_id, elem_class, elem_text):
        """Generate the best selector for an element"""
        # Priority 1: ID (most reliable)
        if elem_id and self.is_id_unique(elem_id):
            return f"By.ID: '{elem_id}'"
        
        # Priority 2: Unique name
        name = element.get_attribute("name")
        if name and self.is_name_unique(name):
            return f"By.NAME: '{name}'"
        
        # Priority 3: Combination of tag and unique attributes
        if elem_class:
            classes = elem_class.split()
            # Check if first class is unique enough
            if classes and self.is_class_unique(classes[0], tag):
                return f"By.CLASS_NAME: '{classes[0]}'"
            
            # Try CSS selector with class
            css_with_class = f"{tag}.{'.'.join(classes[:2])}"
            if len(self.driver.find_elements(By.CSS_SELECTOR, css_with_class)) == 1:
                return f"By.CSS_SELECTOR: '{css_with_class}'"
        
        # Priority 4: Text content for buttons and links
        if elem_text and tag in ['a', 'button', 'input[type="submit"]', 'input[type="button"]']:
            if len(elem_text) < 50:
                return f"By.LINK_TEXT: '{elem_text}'" if tag == 'a' else f"By.XPATH: //{tag}[text()='{elem_text}']"
        
        # Priority 5: XPath based on position
        xpath = self.get_robust_xpath(element)
        return f"By.XPATH: '{xpath}'"
    
    def get_xpath(self, element):
        """Generate XPath for element"""
        try:
            tag = element.tag_name.lower()
            elem_id = element.get_attribute("id")
            
            if elem_id:
                return f"//{tag}[@id='{elem_id}']"
            
            classes = element.get_attribute("class")
            if classes:
                class_str = ' '.join(classes.split()[:2])
                return f"//{tag}[@class='{class_str}']"
            
            return f"//{tag}"
        except:
            return "//*"
    
    def get_robust_xpath(self, element):
        """Generate more robust XPath"""
        try:
            script = """
            function getXPath(element) {
                if (element.id !== '')
                    return '//' + element.tagName.toLowerCase() + '[@id=\\"' + element.id + '\\"]';
                if (element === document.body)
                    return '/html/body';
                
                var ix = 0;
                var siblings = element.parentNode.childNodes;
                
                for (var i = 0; i < siblings.length; i++) {
                    var sibling = siblings[i];
                    if (sibling === element)
                        return getXPath(element.parentNode) + '/' + element.tagName.toLowerCase() + '[' + (ix + 1) + ']';
                    if (sibling.nodeType === 1 && sibling.tagName === element.tagName)
                        ix++;
                }
            }
            return getXPath(arguments[0]);
            """
            return self.driver.execute_script(script, element)
        except:
            return self.get_xpath(element)
    
    def get_css_selector(self, element, tag, elem_id, elem_class):
        """Generate CSS selector"""
        if elem_id:
            return f"#{elem_id}"
        
        if elem_class:
            classes = elem_class.split()
            if classes:
                return f"{tag}.{'.'.join(classes[:2])}"
        
        return tag
    
    def is_id_unique(self, elem_id):
        """Check if ID is unique on the page"""
        if not self.driver:
            return False
        try:
            elements = self.driver.find_elements(By.ID, elem_id)
            return len(elements) == 1
        except:
            return False
    
    def is_name_unique(self, name):
        """Check if name is unique on the page"""
        if not self.driver:
            return False
        try:
            elements = self.driver.find_elements(By.NAME, name)
            return len(elements) == 1
        except:
            return False
    
    def is_class_unique(self, class_name, tag):
        """Check if class is relatively unique"""
        if not self.driver:
            return False
        try:
            elements = self.driver.find_elements(By.CLASS_NAME, class_name)
            return len(elements) <= 3
        except:
            return False
    
    # ========== ELEMENT DISPLAY METHODS ==========
    
    def display_elements(self):
        """Display elements in Treeview"""
        # Clear previous elements
        for item in self.elements_tree.get_children():
            self.elements_tree.delete(item)
        
        self.filtered_elements = self.all_elements.copy()
        
        # Apply current filter
        self.filter_elements(update_display=False)
    
    def filter_elements(self, update_display=True):
        """Filter elements based on selection"""
        filter_type = self.filter_var.get()
        
        if filter_type == "all":
            self.filtered_elements = self.all_elements
        elif filter_type == "links":
            self.filtered_elements = [e for e in self.all_elements if e['tag'] == 'a']
        elif filter_type == "inputs":
            self.filtered_elements = [e for e in self.all_elements if e['tag'] == 'input']
        elif filter_type == "buttons":
            self.filtered_elements = [
                e for e in self.all_elements 
                if e['tag'] in ['button', 'input'] and 
                   e['type'] in ['button', 'submit', 'reset', '']
            ]
        elif filter_type == "with_id":
            self.filtered_elements = [e for e in self.all_elements if e['id']]
        elif filter_type == "unique":
            self.filtered_elements = []
            for e in self.all_elements:
                if e['id'] and self.is_id_unique(e['id']):
                    self.filtered_elements.append(e)
                elif e['name'] and self.is_name_unique(e['name']):
                    self.filtered_elements.append(e)
        elif filter_type == "clickable":
            self.filtered_elements = [
                e for e in self.all_elements 
                if e['tag'] in ['a', 'button', 'input', 'select', 'textarea'] or
                   'onclick' in str(e['element'].get_attribute('outerHTML')).lower()
            ]
        
        # Apply search if exists
        search_term = self.search_entry.get().lower()
        if search_term:
            self.filtered_elements = [
                e for e in self.filtered_elements
                if search_term in str(e['id']).lower() or 
                   search_term in str(e['class']).lower() or 
                   search_term in str(e['text']).lower() or
                   search_term in str(e['tag']).lower()
            ]
        
        if update_display:
            self.update_elements_display()
    
    def update_elements_display(self):
        """Update the elements display"""
        for item in self.elements_tree.get_children():
            self.elements_tree.delete(item)
        
        for elem in self.filtered_elements[:500]:  # Show first 500 elements for performance
            self.elements_tree.insert("", "end", values=(
                elem['id'] if elem['id'] else "-",
                elem['class'] if elem['class'] else "-",
                elem['text'] if elem['text'] else "-",
                elem['tag'],
                elem['best_selector'][:50] + "..." if len(elem['best_selector']) > 50 else elem['best_selector']
            ))
        
        self.status_bar.config(text=f"Showing {len(self.filtered_elements)} of {len(self.all_elements)} elements")
    
    def search_elements(self, event=None):
        """Search in elements"""
        self.filter_elements()
    
    # ========== ELEMENT SELECTION METHODS ==========
    
    def on_element_select(self, event):
        """When element is selected"""
        selection = self.elements_tree.selection()
        if not selection:
            return
        
        item = self.elements_tree.item(selection[0])
        values = item['values']
        
        # Find matching element
        selected_elem = None
        for elem in self.filtered_elements:
            if (elem['id'] == values[0] or (elem['id'] == "" and values[0] == "-")) and \
               elem['tag'] == values[3]:
                selected_elem = elem
                break
        
        if selected_elem:
            self.current_selected_element = selected_elem
            self.show_element_details(selected_elem)
            self.generate_selenium_code(selected_elem)
            
            # Enable copy buttons
            self.copy_selector_btn.config(state="normal")
            self.copy_xpath_btn.config(state="normal")
            self.copy_css_btn.config(state="normal")
            self.copy_code_btn.config(state="normal")
            
            # Highlight element
            if self.highlight_enabled:
                self.highlight_element(selected_elem['element'])
    
    def show_element_details(self, elem):
        """Show element details"""
        details = f"""=== ELEMENT DETAILS ===

Tag: {elem['tag']}
ID: {elem['id'] or 'None'}
Class: {elem['class'] or 'None'}
Text: {elem['text'] or 'None'}
Name: {elem['name'] or 'None'}
Type: {elem['type'] or 'None'}
Href: {elem['href'] or 'None'}
Value: {elem['value'] or 'None'}
Placeholder: {elem['placeholder'] or 'None'}

=== SELECTORS ===

BEST SELECTOR:
{elem['best_selector']}

XPATH:
{elem['xpath']}

CSS SELECTOR:
{elem['css_selector']}

=== SELENIUM LOCATORS ===
"""
        
        # Add Selenium locators
        if elem['id']:
            details += f"\nBy.ID: driver.find_element(By.ID, '{elem['id']}')"
        
        if elem['name']:
            details += f"\nBy.NAME: driver.find_element(By.NAME, '{elem['name']}')"
        
        if elem['class']:
            classes = elem['class'].split()
            if classes:
                details += f"\nBy.CLASS_NAME: driver.find_element(By.CLASS_NAME, '{classes[0]}')"
        
        details += f"\nBy.XPATH: driver.find_element(By.XPATH, \"{elem['xpath']}\")"
        details += f"\nBy.CSS_SELECTOR: driver.find_element(By.CSS_SELECTOR, \"{elem['css_selector']}\")"
        
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, details)
    
    # ========== NEW FEATURES ==========
    
    def copy_best_selector_simple(self):
        """NEW: Copy just the selector without the By.TYPE prefix"""
        if self.current_selected_element:
            selector = self.current_selected_element['best_selector']
            # Clean up the selector - remove "By.TYPE: 'selector'"
            if selector.startswith("By."):
                parts = selector.split(":", 1)
                if len(parts) > 1:
                    selector = parts[1].strip().strip("'\"")
            
            pyperclip.copy(selector)
            self.status_bar.config(text=f"Selector copied: {selector[:60]}...")
            messagebox.showinfo("Copied", f"Selector copied to clipboard:\n\n{selector}")
    
    def find_by_text_simple(self):
        """NEW: Simple dialog to find elements by text"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Find Element by Text")
        dialog.geometry("500x400")
        
        tk.Label(dialog, text="Enter text to search:", font=("Arial", 12)).pack(pady=10)
        
        text_var = tk.StringVar()
        entry = tk.Entry(dialog, textvariable=text_var, font=("Arial", 12), width=40)
        entry.pack(pady=5)
        entry.focus()
        
        # Results listbox
        listbox = tk.Listbox(dialog, height=15, font=("Arial", 10))
        scrollbar = tk.Scrollbar(dialog, orient="vertical", command=listbox.yview)
        listbox.configure(yscrollcommand=scrollbar.set)
        
        listbox.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        def search():
            listbox.delete(0, tk.END)
            search_text = text_var.get().lower()
            
            if not search_text or not self.all_elements:
                listbox.insert(tk.END, "No elements found")
                return
            
            results = []
            for elem in self.all_elements:
                if elem['text'] and search_text in elem['text'].lower():
                    results.append(elem)
            
            if not results:
                listbox.insert(tk.END, "No elements found")
                return
            
            # Store results with listbox items
            dialog.results = results
            
            for elem in results[:50]:  # Limit to 50 results
                display = f"[{elem['tag']}] "
                if elem['id']:
                    display += f"id:{elem['id']} "
                display += f"- {elem['text'][:40]}"
                listbox.insert(tk.END, display)
            
            listbox.insert(0, f"Found {len(results)} elements")
        
        def select():
            selection = listbox.curselection()
            if not selection:
                return
            
            idx = selection[0]
            # Skip the first item if it's the "Found X elements" header
            if listbox.get(0).startswith("Found"):
                if idx == 0:
                    return
                idx -= 1
            
            if hasattr(dialog, 'results') and idx < len(dialog.results):
                elem = dialog.results[idx]
                self.current_selected_element = elem
                
                # Show details
                self.show_element_details(elem)
                self.generate_selenium_code(elem)
                self.notebook.select(1)  # Switch to details tab
                
                # Enable copy buttons
                self.copy_selector_btn.config(state="normal")
                self.copy_xpath_btn.config(state="normal")
                self.copy_css_btn.config(state="normal")
                
                # Highlight if enabled
                if self.highlight_enabled:
                    try:
                        self.highlight_element(elem['element'])
                    except:
                        pass
                
                dialog.destroy()
                self.status_bar.config(text=f"Selected element: {elem['tag']} with text '{elem['text'][:30]}...'")
        
        def copy_selector():
            selection = listbox.curselection()
            if not selection:
                return
            
            idx = selection[0]
            # Skip the first item if it's the "Found X elements" header
            if listbox.get(0).startswith("Found"):
                if idx == 0:
                    return
                idx -= 1
            
            if hasattr(dialog, 'results') and idx < len(dialog.results):
                elem = dialog.results[idx]
                selector = elem['best_selector']
                
                # Clean selector
                if selector.startswith("By."):
                    parts = selector.split(":", 1)
                    if len(parts) > 1:
                        selector = parts[1].strip().strip("'\"")
                
                pyperclip.copy(selector)
                self.status_bar.config(text=f"Selector copied: {selector[:60]}...")
                messagebox.showinfo("Copied", f"Selector copied to clipboard:\n\n{selector}")
        
        # Buttons
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(btn_frame, text="Search", bg="#3498db", fg="white",
                 command=search, width=10).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Select", bg="#2ecc71", fg="white",
                 command=select, width=10).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Copy Selector", bg="#9b59b6", fg="white",
                 command=copy_selector, width=12).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Close", bg="#e74c3c", fg="white",
                 command=dialog.destroy, width=10).pack(side="right", padx=5)
        
        # Bind Enter key to search
        entry.bind("<Return>", lambda e: search())
    
    # ========== HIGHLIGHT METHODS ==========
    
    def highlight_element(self, element):
        """Highlight element in browser"""
        try:
            # Remove previous highlighting
            self.driver.execute_script("""
                var elements = document.querySelectorAll('.highlighted-element');
                for (var i = 0; i < elements.length; i++) {
                    elements[i].style.border = '';
                    elements[i].style.boxShadow = '';
                    elements[i].classList.remove('highlighted-element');
                }
            """)
            
            # Highlight new element
            self.driver.execute_script("""
                arguments[0].style.border = '3px solid #e74c3c';
                arguments[0].style.boxShadow = '0 0 10px rgba(231, 76, 60, 0.8)';
                arguments[0].classList.add('highlighted-element');
                
                // Scroll into view
                arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});
            """, element)
            
        except Exception as e:
            print(f"Highlight error: {e}")
    
    def toggle_highlight(self):
        """Toggle highlighting mode"""
        self.highlight_enabled = not self.highlight_enabled
        
        if self.highlight_enabled:
            self.highlight_btn.config(text="Disable Highlight", bg="#2ecc71")
            self.status_bar.config(text="Highlight mode enabled - Double-click any element to highlight it")
        else:
            self.highlight_btn.config(text="Toggle Highlight", bg="#f39c12")
            
            # Remove highlighting
            if self.driver:
                try:
                    self.driver.execute_script("""
                        var elements = document.querySelectorAll('.highlighted-element');
                        for (var i = 0; i < elements.length; i++) {
                            elements[i].style.border = '';
                            elements[i].style.boxShadow = '';
                            elements[i].classList.remove('highlighted-element');
                        }
                    """)
                except:
                    pass
            
            self.status_bar.config(text="Highlight mode disabled")
    
    # ========== COPY METHODS ==========
    
    def copy_best_selector(self):
        """Copy best selector to clipboard"""
        if self.current_selected_element:
            selector = self.current_selected_element['best_selector']
            pyperclip.copy(selector)
            self.status_bar.config(text="Best selector copied to clipboard!")
    
    def copy_xpath(self):
        """Copy XPath to clipboard"""
        if self.current_selected_element:
            xpath = self.current_selected_element['xpath']
            pyperclip.copy(xpath)
            self.status_bar.config(text="XPath copied to clipboard!")
    
    def copy_css(self):
        """Copy CSS selector to clipboard"""
        if self.current_selected_element:
            css = self.current_selected_element['css_selector']
            pyperclip.copy(css)
            self.status_bar.config(text="CSS selector copied to clipboard!")
    
    def copy_selenium_code(self):
        """Copy Selenium code to clipboard"""
        code = self.selenium_code_text.get(1.0, tk.END)
        if code.strip():
            pyperclip.copy(code)
            self.status_bar.config(text="Selenium code copied to clipboard!")
    
    # ========== SELENIUM CODE GENERATION ==========
    
    def generate_selenium_code(self, elem):
        """Generate Selenium code for element"""
        code = f"""# Selenium code for selected element
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Setup driver
driver = webdriver.Chrome()

# Navigate to your page
driver.get("URL_HERE")

# ====== BEST WAY TO LOCATE THIS ELEMENT ======
# {elem['best_selector']}

# Recommended locator based on element type:

"""
        
        # Generate different locators based on element type
        if elem['id']:
            code += f"""# Option 1: By ID (Most Reliable)
element = driver.find_element(By.ID, "{elem['id']}")
"""
        elif elem['name']:
            code += f"""# Option 1: By Name
element = driver.find_element(By.NAME, "{elem['name']}")
"""
        elif elem['class']:
            classes = elem['class'].split()
            if classes:
                code += f"""# Option 1: By Class Name
element = driver.find_element(By.CLASS_NAME, "{classes[0]}")
"""
        
        # Always include XPath and CSS options
        code += f"""
# Option 2: By XPath
element = driver.find_element(By.XPATH, "{elem['xpath']}")

# Option 3: By CSS Selector
element = driver.find_element(By.CSS_SELECTOR, "{elem['css_selector']}")

# ====== INTERACTING WITH THE ELEMENT ======

# Wait for element to be clickable
element = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.XPATH, "{elem['xpath']}"))
)

"""
        
        # Add interaction based on element type
        tag = elem['tag']
        if tag == 'a':
            code += """# Click the link
element.click()

# Get link URL
url = element.get_attribute("href")
print(f"Link URL: {url}")
"""
        elif tag == 'input':
            input_type = elem['type']
            if input_type in ['text', 'email', 'password', 'search']:
                code += """# Enter text
element.clear()
element.send_keys("Your text here")

# Press Enter
element.send_keys(Keys.RETURN)
"""
            elif input_type == 'checkbox':
                code += """# Check if selected
is_selected = element.is_selected()

# Click to toggle
element.click()
"""
            elif input_type in ['radio', 'submit', 'button']:
                code += """# Click the button
element.click()
"""
        elif tag == 'button':
            code += """# Click the button
element.click()

# Get button text
button_text = element.text
print(f"Button text: {button_text}")
"""
        elif tag == 'select':
            code += """from selenium.webdriver.support.ui import Select

# Create Select object
select = Select(element)

# Select by visible text
select.select_by_visible_text("Option Text")

# Select by value
select.select_by_value("option_value")

# Select by index
select.select_by_index(0)
"""
        elif tag == 'textarea':
            code += """# Enter text
element.clear()
element.send_keys("Your multi-line text here")
"""
        else:
            code += """# Click the element
element.click()

# Get element text
text = element.text
print(f"Element text: {text}")
"""
        
        code += """
# ====== VERIFICATION ======

# Check if element is displayed
if element.is_displayed():
    print("Element is visible")
    
# Check if element is enabled
if element.is_enabled():
    print("Element is enabled")
    
# Get all attributes
attributes = driver.execute_script(
    "var items = {}; for (index = 0; index < arguments[0].attributes.length; ++index) " +
    "{ items[arguments[0].attributes[index].name] = arguments[0].attributes[index].value }; return items;",
    element
)
print(f"All attributes: {attributes}")
"""
        
        self.selenium_code_text.delete(1.0, tk.END)
        self.selenium_code_text.insert(1.0, code)
    
    # ========== EXPORT METHODS ==========
    
    def export_data(self):
        """Export data"""
        if not self.all_elements:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[
                ("JSON files", "*.json"),
                ("CSV files", "*.csv"),
                ("Text files", "*.txt"),
                ("Python files", "*.py"),
                ("All files", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.json'):
                export_data = []
                for elem in self.all_elements:
                    elem_export = elem.copy()
                    elem_export.pop('element', None)
                    export_data.append(elem_export)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, ensure_ascii=False, indent=2)
                    
            elif file_path.endswith('.csv'):
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Tag', 'ID', 'Class', 'Text', 'Best Selector', 'XPath', 'CSS', 'Type', 'Name'])
                    
                    for elem in self.all_elements:
                        writer.writerow([
                            elem['tag'],
                            elem['id'],
                            elem['class'],
                            elem['text'],
                            elem['best_selector'],
                            elem['xpath'],
                            elem['css_selector'],
                            elem['type'],
                            elem['name']
                        ])
            
            elif file_path.endswith('.py'):
                # Export as Python dictionary for direct use
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("# Web Elements Data\n")
                    f.write("# Generated by Web Element Analyzer\n\n")
                    
                    f.write("elements_data = [\n")
                    for elem in self.all_elements[:100]:  # First 100 elements only
                        elem_export = elem.copy()
                        elem_export.pop('element', None)
                        f.write(f"    {elem_export},\n")
                    f.write("]\n")
            
            else:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("=== WEB ELEMENTS ANALYSIS ===\n\n")
                    f.write(f"URL: {self.url_entry.get()}\n")
                    f.write(f"Total Elements: {len(self.all_elements)}\n")
                    f.write(f"Analysis Time: {time.ctime()}\n\n")
                    
                    f.write("=" * 80 + "\n")
                    for elem in self.all_elements[:200]:  # First 200 elements
                        f.write(f"\nTag: {elem['tag']}\n")
                        if elem['id']: f.write(f"ID: {elem['id']}\n")
                        if elem['class']: f.write(f"Class: {elem['class']}\n")
                        if elem['text']: f.write(f"Text: {elem['text']}\n")
                        f.write(f"Best Selector: {elem['best_selector']}\n")
                        f.write("-" * 40 + "\n")
            
            messagebox.showinfo("Success", f"Data exported successfully to:\n{file_path}")
            self.status_bar.config(text=f"Exported to {os.path.basename(file_path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data: {str(e)}")
    
    # ========== UTILITY METHODS ==========
    
    def refresh_page(self):
        """Refresh the current page"""
        if self.driver:
            self.driver.refresh()
            time.sleep(2)
            self.start_analysis()
    
    def quit_driver(self):
        """Close browser"""
        if self.driver:
            try:
                self.driver.quit()
                self.driver = None
                self.status_bar.config(text="Browser closed")
                self.refresh_btn.config(state="disabled")
                self.export_btn.config(state="disabled")
                self.highlight_btn.config(state="disabled")
                self.highlight_btn.config(text="Toggle Highlight", bg="#f39c12")
                self.highlight_enabled = False
                self.copy_selector_btn.config(state="disabled")
                self.copy_xpath_btn.config(state="disabled")
                self.copy_css_btn.config(state="disabled")
                self.copy_quick_btn.config(state="disabled")
                self.find_text_btn.config(state="disabled")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to close browser: {str(e)}")
        else:
            messagebox.showinfo("Info", "Browser is not open")
    
    def run(self):
        """Run application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def on_closing(self):
        """When closing window"""
        if self.driver:
            self.driver.quit()
        self.root.destroy()


def main():
    """Main function"""
    print("=" * 60)
    print("Advanced Web Element Analyzer")
    print("=" * 60)
    print("Features:")
    print("1. Analyze any website and identify all elements")
    print("2. Filter elements (Links, Inputs, Buttons, Unique selectors)")
    print("3. Generate BEST selector for each element")
    print("4. Copy selectors to clipboard (XPath, CSS, Best Selector)")
    print("5. NEW: Quick copy selector (without By.TYPE prefix)")
    print("6. NEW: Find elements by text content")
    print("7. Generate ready-to-use Selenium code")
    print("8. Export data in multiple formats (JSON, CSV, Python)")
    print("9. Highlight elements in browser")
    print("=" * 60)
    print("\nInstructions:")
    print("1. Enter website URL")
    print("2. Click 'Start Analysis'")
    print("3. Use filters to find specific elements")
    print("4. Double-click any element to see details")
    print("5. Use 'Copy Best Selector' button for quick copying")
    print("6. Use 'Find by Text' to search elements by their text")
    print("7. Enable 'Toggle Highlight' to see elements in browser")
    print("=" * 60)
    
    # Check for required libraries
    try:
        import pyperclip
    except ImportError:
        print("Installing required libraries...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyperclip"])
        import pyperclip
    
    try:
        from webdriver_manager.chrome import ChromeDriverManager
    except ImportError:
        print("Installing webdriver-manager...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "webdriver-manager"])
    
    # Run application
    app = WebElementAnalyzer()
    app.run()


if __name__ == "__main__":
    main()