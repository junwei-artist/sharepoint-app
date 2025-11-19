#!/usr/bin/env python3
"""
SharePoint App - GUI Control Panel
Main entry point with GUI to control the server
"""
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import logging
import socket
import webbrowser
from app.server import create_app
from app.config_loader import get_config, reload_config
import uvicorn


class ServerControlPanel:
    """GUI Control Panel for SharePoint Server"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("SharePoint Server Control Panel")
        self.root.geometry("750x650")
        
        # Server state
        self.server_thread = None
        self.server_process = None
        self.is_running = False
        self.uvicorn_server = None
        
        # Load configuration
        self.config = get_config()
        
        # Setup UI
        self.setup_ui()
        
        # Load current settings
        self.load_settings()
        
        # Setup logging to GUI
        self.setup_logging()
        
        # Get local IP address
        self.local_ip = self.get_local_ip()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="SharePoint Server Control Panel", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Root Folder Section
        folder_frame = ttk.LabelFrame(main_frame, text="Root Folder", padding="10")
        folder_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        folder_frame.columnconfigure(1, weight=1)
        
        ttk.Label(folder_frame, text="Root Folder:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.folder_var = tk.StringVar()
        self.folder_entry = ttk.Entry(folder_frame, textvariable=self.folder_var, width=50)
        self.folder_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(folder_frame, text="Browse...", command=self.browse_folder).grid(row=0, column=2, padx=5)
        
        # Server Settings Section
        settings_frame = ttk.LabelFrame(main_frame, text="Server Settings", padding="10")
        settings_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        settings_frame.columnconfigure(1, weight=1)
        
        ttk.Label(settings_frame, text="Host:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.host_var = tk.StringVar()
        ttk.Entry(settings_frame, textvariable=self.host_var, width=30).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(settings_frame, text="Port:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.port_var = tk.StringVar()
        ttk.Entry(settings_frame, textvariable=self.port_var, width=30).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(settings_frame, text="Read-Only Mode:").grid(row=2, column=0, sticky=tk.W, padx=5)
        readonly_frame = ttk.Frame(settings_frame)
        readonly_frame.grid(row=2, column=1, sticky=tk.W, padx=5)
        
        self.readonly_var = tk.BooleanVar()
        self.readonly_button = ttk.Button(readonly_frame, text="", command=self.toggle_readonly_mode, width=30)
        self.readonly_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.readonly_status_label = ttk.Label(readonly_frame, text="", font=("Arial", 9))
        self.readonly_status_label.pack(side=tk.LEFT)
        
        # Control Buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        self.start_button = ttk.Button(control_frame, text="Start Server", 
                                       command=self.start_server, width=15)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(control_frame, text="Stop Server", 
                                      command=self.stop_server, width=15, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="Save Settings", 
                  command=self.save_settings, width=15).pack(side=tk.LEFT, padx=5)
        
        # Status Section
        status_frame = ttk.LabelFrame(main_frame, text="Server Status", padding="10")
        status_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        status_frame.columnconfigure(1, weight=1)
        
        ttk.Label(status_frame, text="Status:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.status_var = tk.StringVar(value="Stopped")
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, 
                                      foreground="red", font=("Arial", 10, "bold"))
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(status_frame, text="Local URL:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.local_url_var = tk.StringVar(value="")
        local_url_label = ttk.Label(status_frame, textvariable=self.local_url_var, foreground="blue", cursor="hand2")
        local_url_label.grid(row=1, column=1, sticky=tk.W, padx=5)
        local_url_label.bind("<Button-1>", lambda e: self.open_url(self.local_url_var.get()))
        
        ttk.Label(status_frame, text="Network URL:").grid(row=2, column=0, sticky=tk.W, padx=5)
        self.network_url_var = tk.StringVar(value="")
        network_url_label = ttk.Label(status_frame, textvariable=self.network_url_var, foreground="green", cursor="hand2")
        network_url_label.grid(row=2, column=1, sticky=tk.W, padx=5)
        network_url_label.bind("<Button-1>", lambda e: self.open_url(self.network_url_var.get()))
        
        ttk.Label(status_frame, text="(Click URLs to open in browser)", 
                 font=("Arial", 8), foreground="gray").grid(row=3, column=1, sticky=tk.W, padx=5)
        
        self.network_info_var = tk.StringVar(value="")
        network_info_label = ttk.Label(status_frame, textvariable=self.network_info_var, 
                                      font=("Arial", 8), foreground="darkgreen", wraplength=400)
        network_info_label.grid(row=4, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(5, 0))
        
        # Logs Section
        logs_frame = ttk.LabelFrame(main_frame, text="Server Logs", padding="10")
        logs_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        logs_frame.columnconfigure(0, weight=1)
        logs_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(logs_frame, height=10, width=80, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.log_text.config(state=tk.DISABLED)
    
    def setup_logging(self):
        """Setup logging to GUI text widget"""
        class TextHandler(logging.Handler):
            def __init__(self, text_widget):
                super().__init__()
                self.text_widget = text_widget
            
            def emit(self, record):
                msg = self.format(record)
                def append():
                    self.text_widget.config(state=tk.NORMAL)
                    self.text_widget.insert(tk.END, msg + '\n')
                    self.text_widget.see(tk.END)
                    self.text_widget.config(state=tk.DISABLED)
                self.text_widget.after(0, append)
        
        # Add handler to root logger
        handler = TextHandler(self.log_text)
        handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logging.getLogger().addHandler(handler)
        logging.getLogger().setLevel(logging.INFO)
    
    def load_settings(self):
        """Load settings from configuration"""
        self.folder_var.set(self.config.root_folder)
        self.host_var.set(self.config.server_host)
        self.port_var.set(str(self.config.server_port))
        self.readonly_var.set(self.config.get("server.read_only", False))
        self.update_readonly_button()
    
    def save_settings(self):
        """Save settings to configuration"""
        try:
            # Validate folder
            folder = self.folder_var.get().strip()
            if folder and not os.path.isdir(folder):
                messagebox.showerror("Error", f"Invalid folder path: {folder}")
                return
            
            # Validate port
            try:
                port = int(self.port_var.get())
                if port < 1 or port > 65535:
                    raise ValueError("Port must be between 1 and 65535")
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid port: {e}")
                return
            
            # Save to config
            if folder:
                self.config.root_folder = folder
            self.config.set("server.host", self.host_var.get().strip())
            self.config.set("server.port", port)
            # Note: read_only is saved separately via toggle_readonly_mode
            self.config.save()
            
            # Reload config
            self.config = reload_config()
            
            messagebox.showinfo("Success", "Settings saved successfully!")
            logging.info("Settings saved")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {e}")
            logging.error(f"Failed to save settings: {e}")
    
    def get_local_ip(self) -> str:
        """Get the local IP address of this machine"""
        try:
            # Connect to a remote address to determine local IP
            # This doesn't actually send data, just determines the route
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                # Connect to a public DNS server (doesn't actually connect)
                s.connect(('8.8.8.8', 80))
                ip = s.getsockname()[0]
            except Exception:
                # Fallback: try to get hostname IP
                ip = socket.gethostbyname(socket.gethostname())
            finally:
                s.close()
            return ip
        except Exception:
            return "127.0.0.1"  # Fallback to localhost
    
    def open_url(self, url: str):
        """Open URL in default browser"""
        if url:
            try:
                webbrowser.open(url)
            except Exception as e:
                logging.error(f"Failed to open browser: {e}")
    
    def update_readonly_button(self):
        """Update read-only button text and status based on current mode"""
        is_readonly = self.readonly_var.get()
        if is_readonly:
            self.readonly_button.config(text="🔒 Read-Only Mode: ON")
            self.readonly_status_label.config(text="(Click to switch to Write Mode)", foreground="green")
        else:
            self.readonly_button.config(text="✏️ Write Mode: ON")
            self.readonly_status_label.config(text="(Click to switch to Read-Only Mode)", foreground="blue")
    
    def toggle_readonly_mode(self):
        """Toggle read-only mode with confirmation and restart"""
        current_mode = self.readonly_var.get()
        new_mode = not current_mode
        
        mode_name = "Read-Only" if new_mode else "Write"
        current_mode_name = "Read-Only" if current_mode else "Write"
        
        # Confirm the change
        confirm_msg = (
            f"Switch from {current_mode_name} Mode to {mode_name} Mode?\n\n"
            f"This will:\n"
            f"• Save the setting\n"
            f"• Restart the server to apply changes\n\n"
            f"Continue?"
        )
        
        if not messagebox.askyesno("Confirm Mode Change", confirm_msg):
            return
        
        # Save the setting
        try:
            self.config.set("server.read_only", new_mode)
            self.config.save()
            self.readonly_var.set(new_mode)
            self.update_readonly_button()
            
            # If server is running, restart it
            if self.is_running:
                messagebox.showinfo(
                    "Mode Changed", 
                    f"Mode changed to {mode_name} Mode.\n\n"
                    f"The server will now restart to apply the changes."
                )
                
                # Stop server first, then restart when stopped
                def restart_after_stop():
                    self.start_server()
                
                self._stop_for_restart(restart_after_stop)
            else:
                messagebox.showinfo(
                    "Mode Changed", 
                    f"Mode changed to {mode_name} Mode.\n\n"
                    f"Start the server to apply the changes."
                )
            
            logging.info(f"Read-only mode changed to: {new_mode}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to change mode: {e}")
            logging.error(f"Failed to change read-only mode: {e}")
    
    def browse_folder(self):
        """Browse for root folder"""
        folder = filedialog.askdirectory(title="Select Root Folder")
        if folder:
            self.folder_var.set(folder)
    
    def start_server(self):
        """Start the server"""
        if self.is_running:
            messagebox.showwarning("Warning", "Server is already running!")
            return
        
        # Validate settings before starting
        folder = self.folder_var.get().strip()
        if not folder or not os.path.isdir(folder):
            messagebox.showerror("Error", "Please select a valid root folder")
            return
        
        try:
            port = int(self.port_var.get())
            if port < 1 or port > 65535:
                raise ValueError("Port must be between 1 and 65535")
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid port: {e}")
            return
        
        # Save settings before starting
        self.save_settings()
        
        # Update UI
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.status_var.set("Starting...")
        self.status_label.config(foreground="orange")
        
        # Start server in separate thread
        host = self.host_var.get().strip() or "0.0.0.0"
        self.server_thread = threading.Thread(
            target=self._run_server_thread,
            args=(host, port),
            daemon=True
        )
        self.server_thread.start()
        
        # Update URLs
        local_url = f"http://localhost:{port}"
        network_url = f"http://{self.local_ip}:{port}"
        
        self.local_url_var.set(local_url)
        self.network_url_var.set(network_url)
        
        # Show current mode in network info
        mode_text = "Read-Only Mode" if self.readonly_var.get() else "Write Mode"
        self.network_info_var.set(f"Other users on your network can access using: {network_url} | Mode: {mode_text}")
        
        # Open browser after a short delay to ensure server is ready
        threading.Timer(2.0, lambda: self.open_url(local_url)).start()
        
        logging.info(f"Starting server on {host}:{port}")
        logging.info(f"Local URL: {local_url}")
        logging.info(f"Network URL: {network_url}")
        logging.info(f"Read-only mode: {self.readonly_var.get()}")
    
    def _run_server_thread(self, host, port):
        """Run server in separate thread"""
        try:
            self.is_running = True
            self.root.after(0, lambda: self.status_var.set("Running"))
            self.root.after(0, lambda: self.status_label.config(foreground="green"))
            
            # Run server with config that allows shutdown
            config = get_config()
            app = create_app()
            
            # Create uvicorn config
            uvicorn_config = uvicorn.Config(
                app,
                host=host,
                port=port,
                log_level="info"
            )
            self.uvicorn_server = uvicorn.Server(uvicorn_config)
            self.uvicorn_server.run()
        except Exception as e:
            logging.error(f"Server error: {e}")
            self.root.after(0, lambda: self.stop_server())
            self.root.after(0, lambda: messagebox.showerror("Error", f"Server error: {e}"))
        finally:
            self.is_running = False
            self.uvicorn_server = None
    
    def stop_server(self):
        """Stop the server"""
        if not self.is_running:
            return
        
        try:
            # Try to gracefully shutdown uvicorn server
            if self.uvicorn_server:
                self.uvicorn_server.should_exit = True
                # Give it a moment to shutdown
                threading.Timer(1.0, self._finalize_stop).start()
            else:
                self._finalize_stop()
        except Exception as e:
            logging.error(f"Error stopping server: {e}")
            self._finalize_stop()
    
    def _stop_for_restart(self, callback):
        """Stop server and call callback when done (for restart)"""
        if not self.is_running:
            callback()
            return
        
        try:
            # Try to gracefully shutdown uvicorn server
            if self.uvicorn_server:
                self.uvicorn_server.should_exit = True
            # Wait a moment then finalize and callback
            threading.Timer(1.5, lambda: [self._finalize_stop(), callback()]).start()
        except Exception as e:
            logging.error(f"Error stopping server: {e}")
            self._finalize_stop()
            callback()
    
    def _finalize_stop(self):
        """Finalize server stop"""
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set("Stopped")
        self.status_label.config(foreground="red")
        self.local_url_var.set("")
        self.network_url_var.set("")
        self.network_info_var.set("")
        logging.info("Server stopped")


def main():
    """Main entry point"""
    root = tk.Tk()
    app = ServerControlPanel(root)
    root.mainloop()


if __name__ == "__main__":
    main()

