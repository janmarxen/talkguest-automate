#!/usr/bin/env python3
"""
TalkGuest Data Processor - GUI Version for Linux
===============================================
Simple graphical interface for selecting input/output files and running the processor.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import yaml
import threading
import subprocess
import platform
from pathlib import Path


class TalkGuestGUI:
    """GUI for TalkGuest Data Processor."""
    
    def __init__(self, root):
        """Initialize the GUI."""
        self.root = root
        self.root.title("TalkGuest - Processador de Dados")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Variables for file paths
        self.guests_file = tk.StringVar()
        self.reservations_file = tk.StringVar()
        self.faturacao_file = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.occupancy_filename = tk.StringVar()
        self.revenue_filename = tk.StringVar()
        
        # Set default values
        self.output_dir.set(str(Path.cwd() / "output"))
        self.occupancy_filename.set("Relatório_Ocupação.xlsx")
        self.revenue_filename.set("Relatório_Faturação.xlsx")
        
        # Load existing config if available
        self.load_existing_config()
        
        # Create GUI elements
        self.create_widgets()
        
        # Style configuration
        self.configure_styles()
        
    def configure_styles(self):
        """Configure the visual style of the GUI."""
        style = ttk.Style()
        
        # Use appropriate theme based on OS
        available_themes = style.theme_names()
        if platform.system() == "Windows":
            if 'vista' in available_themes:
                style.theme_use('vista')
            elif 'winnative' in available_themes:
                style.theme_use('winnative')
            else:
                style.theme_use('clam')
        else:
            style.theme_use('clam')  # Use clam for Linux/Mac
        
        # Configure colors
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Heading.TLabel', font=('Arial', 10, 'bold'))
        
    def load_existing_config(self):
        """Load existing config.yml if it exists."""
        try:
            if os.path.exists('config.yml'):
                with open('config.yml', 'r', encoding='utf-8') as file:
                    config = yaml.safe_load(file)
                    
                # Set values from existing config
                if 'guests_file' in config:
                    self.guests_file.set(config['guests_file'])
                if 'reservations_file' in config:
                    self.reservations_file.set(config['reservations_file'])
                if 'faturacao_file' in config:
                    self.faturacao_file.set(config['faturacao_file'])
                    
                # Set output filenames from config
                if 'occupancy_report' in config:
                    # Extract just the filename from the full path
                    occupancy_path = config['occupancy_report']
                    self.occupancy_filename.set(os.path.basename(occupancy_path))
                    # Set output directory from the path
                    self.output_dir.set(os.path.dirname(occupancy_path))
                
                if 'revenue_report' in config:
                    # Extract just the filename from the full path
                    revenue_path = config['revenue_report']
                    self.revenue_filename.set(os.path.basename(revenue_path))
                    
        except Exception as e:
            print(f"Warning: Could not load existing config: {e}")
    
    def create_widgets(self):
        """Create all GUI widgets."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="TalkGuest - Processador de Dados", 
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Input Files Section
        input_label = ttk.Label(main_frame, text="Ficheiros de Entrada:", 
                               style='Heading.TLabel')
        input_label.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        
        # Guests file
        ttk.Label(main_frame, text="Lista de Hóspedes:").grid(row=2, column=0, sticky=tk.W, pady=5)
        guests_entry = ttk.Entry(main_frame, textvariable=self.guests_file, width=50)
        guests_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(main_frame, text="Procurar...", 
                  command=self.browse_guests_file).grid(row=2, column=2, padx=(5, 0), pady=5)
        
        # Reservations file
        ttk.Label(main_frame, text="Lista de Reservas:").grid(row=3, column=0, sticky=tk.W, pady=5)
        reservations_entry = ttk.Entry(main_frame, textvariable=self.reservations_file, width=50)
        reservations_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(main_frame, text="Procurar...", 
                  command=self.browse_reservations_file).grid(row=3, column=2, padx=(5, 0), pady=5)
        
        # Faturacao file (optional)
        ttk.Label(main_frame, text="Faturação (opcional):").grid(row=4, column=0, sticky=tk.W, pady=5)
        faturacao_entry = ttk.Entry(main_frame, textvariable=self.faturacao_file, width=50)
        faturacao_entry.grid(row=4, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(main_frame, text="Procurar...", 
                  command=self.browse_faturacao_file).grid(row=4, column=2, padx=(5, 0), pady=5)
        
        # Output Directory Section
        output_label = ttk.Label(main_frame, text="Pasta de Saída:", 
                                style='Heading.TLabel')
        output_label.grid(row=5, column=0, columnspan=3, sticky=tk.W, pady=(20, 10))
        
        ttk.Label(main_frame, text="Pasta de Resultados:").grid(row=6, column=0, sticky=tk.W, pady=5)
        output_entry = ttk.Entry(main_frame, textvariable=self.output_dir, width=50)
        output_entry.grid(row=6, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(main_frame, text="Procurar...", 
                  command=self.browse_output_dir).grid(row=6, column=2, padx=(5, 0), pady=5)
        
        # Output filenames
        ttk.Label(main_frame, text="Nome do Relatório de Ocupação:").grid(row=7, column=0, sticky=tk.W, pady=5)
        occupancy_name_entry = ttk.Entry(main_frame, textvariable=self.occupancy_filename, width=50)
        occupancy_name_entry.grid(row=7, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        
        ttk.Label(main_frame, text="Nome do Relatório de Faturação:").grid(row=8, column=0, sticky=tk.W, pady=5)
        revenue_name_entry = ttk.Entry(main_frame, textvariable=self.revenue_filename, width=50)
        revenue_name_entry.grid(row=8, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        
        # Action Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=9, column=0, columnspan=3, pady=(30, 0))
        
        self.process_button = ttk.Button(button_frame, text="🚀 Processar Dados", 
                                        command=self.start_processing)
        self.process_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="💾 Guardar Configuração", 
                  command=self.save_config).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="❌ Sair", 
                  command=self.root.quit).pack(side=tk.LEFT)
        
        # Progress Section
        progress_label = ttk.Label(main_frame, text="Progresso:", 
                                  style='Heading.TLabel')
        progress_label.grid(row=10, column=0, columnspan=3, sticky=tk.W, pady=(30, 10))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=11, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Pronto para processar")
        self.status_label.grid(row=12, column=0, columnspan=3, sticky=tk.W, pady=5)
        
        # Log output
        log_label = ttk.Label(main_frame, text="Registo de Execução:", 
                             style='Heading.TLabel')
        log_label.grid(row=13, column=0, columnspan=3, sticky=tk.W, pady=(20, 10))
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=12, width=70)
        self.log_text.grid(row=14, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Configure row weights for resizing
        main_frame.rowconfigure(14, weight=1)
        
    def browse_guests_file(self):
        """Browse for guests file."""
        filename = filedialog.askopenfilename(
            title="Seleccionar ficheiro de hóspedes",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")],
            initialdir="data" if os.path.exists("data") else "."
        )
        if filename:
            self.guests_file.set(filename)
    
    def browse_reservations_file(self):
        """Browse for reservations file."""
        filename = filedialog.askopenfilename(
            title="Seleccionar ficheiro de reservas",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")],
            initialdir="data" if os.path.exists("data") else "."
        )
        if filename:
            self.reservations_file.set(filename)
    
    def browse_faturacao_file(self):
        """Browse for faturacao file."""
        filename = filedialog.askopenfilename(
            title="Seleccionar ficheiro de faturação (opcional)",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")],
            initialdir="data" if os.path.exists("data") else "."
        )
        if filename:
            self.faturacao_file.set(filename)
    
    def browse_output_dir(self):
        """Browse for output directory."""
        dirname = filedialog.askdirectory(
            title="Seleccionar pasta de saída",
            initialdir=self.output_dir.get() if self.output_dir.get() else "."
        )
        if dirname:
            self.output_dir.set(dirname)
    
    def validate_inputs(self):
        """Validate that required inputs are provided."""
        if not self.guests_file.get():
            messagebox.showerror("Erro", "Por favor seleccione o ficheiro de hóspedes")
            return False
        
        if not self.reservations_file.get():
            messagebox.showerror("Erro", "Por favor seleccione o ficheiro de reservas")
            return False
        
        if not self.output_dir.get():
            messagebox.showerror("Erro", "Por favor seleccione a pasta de saída")
            return False
        
        # Validate output filenames
        if not self.occupancy_filename.get().strip():
            messagebox.showerror("Erro", "Por favor especifique o nome do relatório de ocupação")
            return False
        
        if not self.revenue_filename.get().strip():
            messagebox.showerror("Erro", "Por favor especifique o nome do relatório de faturação")
            return False
        
        # Check if filenames have .xlsx extension
        occupancy_name = self.occupancy_filename.get().strip()
        if not occupancy_name.endswith('.xlsx'):
            occupancy_name += '.xlsx'
            self.occupancy_filename.set(occupancy_name)
        
        revenue_name = self.revenue_filename.get().strip()
        if not revenue_name.endswith('.xlsx'):
            revenue_name += '.xlsx'
            self.revenue_filename.set(revenue_name)
        
        # Check if files exist
        if not os.path.exists(self.guests_file.get()):
            messagebox.showerror("Erro", f"Ficheiro de hóspedes não encontrado:\n{self.guests_file.get()}")
            return False
        
        if not os.path.exists(self.reservations_file.get()):
            messagebox.showerror("Erro", f"Ficheiro de reservas não encontrado:\n{self.reservations_file.get()}")
            return False
        
        if self.faturacao_file.get() and not os.path.exists(self.faturacao_file.get()):
            messagebox.showerror("Erro", f"Ficheiro de faturação não encontrado:\n{self.faturacao_file.get()}")
            return False
        
        return True
    
    def save_config(self):
        """Save current settings to config.yml."""
        try:
            config = {
                'guests_file': self.guests_file.get(),
                'reservations_file': self.reservations_file.get(),
                'occupancy_report': os.path.join(self.output_dir.get(), self.occupancy_filename.get()),
                'revenue_report': os.path.join(self.output_dir.get(), self.revenue_filename.get()),
                'iva_rates': {
                    'açores': 0.04,
                    'fuzeta': 0.06
                },
                'property_groups': {
                    'angra_combined': ["Angra I", "Angra II", "Angra III"],
                    'doze_ribeiras_combined': ["Doze Ribeiras 0", "Doze Ribeiras 1"],
                    'casas_separate': ["Casa 1", "Casa 2", "Casa 3", "Casa 4", "Casa 5"],
                    'fuzeta_combined': ["Fuzeta 0", "Fuzeta 1"]
                }
            }
            
            # Add faturacao file if provided
            if self.faturacao_file.get():
                config['faturacao_file'] = self.faturacao_file.get()
            
            with open('config.yml', 'w', encoding='utf-8') as file:
                yaml.dump(config, file, default_flow_style=False, allow_unicode=True)
            
            messagebox.showinfo("Sucesso", "Configuração guardada em config.yml")
            self.log_message("✓ Configuração guardada com sucesso")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao guardar configuração:\n{str(e)}")
            self.log_message(f"✗ Erro ao guardar configuração: {str(e)}")
    
    def log_message(self, message):
        """Add a message to the log output."""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def update_status(self, message):
        """Update the status label."""
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    def start_processing(self):
        """Start the data processing in a separate thread."""
        if not self.validate_inputs():
            return
        
        # Save config first
        self.save_config()
        
        # Disable the process button
        self.process_button.config(state='disabled')
        
        # Start progress bar
        self.progress.start()
        self.update_status("Processando dados...")
        
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Start processing in a separate thread
        thread = threading.Thread(target=self.run_processing)
        thread.daemon = True
        thread.start()
    
    def run_processing(self):
        """Run the actual data processing."""
        try:
            # Create output directory if it doesn't exist
            os.makedirs(self.output_dir.get(), exist_ok=True)
            
            self.log_message("Iniciando processamento...")
            
            # Determine the Python executable
            python_exe = sys.executable
            
            # Run the main processor with OS-specific settings
            if platform.system() == "Windows":
                # Windows-specific execution
                result = subprocess.run(
                    [python_exe, 'talkguest_etl.py'],
                    capture_output=True,
                    text=True,
                    cwd=os.getcwd(),
                    shell=False,
                    creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
                )
            else:
                # Linux/Mac execution
                result = subprocess.run(
                    [python_exe, 'talkguest_etl.py'],
                    capture_output=True,
                    text=True,
                    cwd=os.getcwd()
                )
            
            # Process the output
            if result.stdout:
                for line in result.stdout.split('\n'):
                    if line.strip():
                        self.log_message(line)
            
            if result.stderr:
                for line in result.stderr.split('\n'):
                    if line.strip():
                        self.log_message(f"ERRO: {line}")
            
            if result.returncode == 0:
                self.log_message("\n🎉 PROCESSAMENTO CONCLUÍDO COM SUCESSO!")
                self.log_message(f"📁 Resultados guardados em: {self.output_dir.get()}")
                self.log_message(f"📊 Ocupação: {self.occupancy_filename.get()}")
                self.log_message(f"💰 Faturação: {self.revenue_filename.get()}")
                self.update_status("Processamento concluído com sucesso!")
                
                # Show success message
                success_msg = (f"Dados processados com sucesso!\n\n"
                             f"Resultados guardados em:\n{self.output_dir.get()}\n\n"
                             f"Ficheiros criados:\n"
                             f"• {self.occupancy_filename.get()}\n"
                             f"• {self.revenue_filename.get()}")
                self.root.after(0, lambda: messagebox.showinfo("Sucesso", success_msg))
            else:
                self.log_message(f"\n❌ PROCESSAMENTO FALHOU (código: {result.returncode})")
                self.update_status("Processamento falhou - verifique o registo")
                
                # Show error message
                self.root.after(0, lambda: messagebox.showerror(
                    "Erro", 
                    "Processamento falhou. Verifique o registo para detalhes."
                ))
        
        except Exception as e:
            error_msg = f"Erro inesperado: {str(e)}"
            self.log_message(f"\n❌ {error_msg}")
            self.update_status("Erro inesperado")
            
            # Show error message
            self.root.after(0, lambda: messagebox.showerror("Erro", error_msg))
        
        finally:
            # Re-enable button and stop progress bar
            self.root.after(0, self.processing_finished)
    
    def processing_finished(self):
        """Called when processing is finished."""
        self.progress.stop()
        self.process_button.config(state='normal')


def main():
    """Main entry point for GUI version."""
    # Check if we're in the right directory (where talkguest_etl.py exists)
    if not os.path.exists('talkguest_etl.py'):
        messagebox.showerror(
            "Erro", 
            "Ficheiro 'talkguest_etl.py' não encontrado!\n\n"
            "Por favor execute este programa na pasta onde está o TalkGuest."
        )
        return 1
    
    # Create and run the GUI
    root = tk.Tk()
    app = TalkGuestGUI(root)
    
    try:
        root.mainloop()
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as e:
        messagebox.showerror("Erro Fatal", f"Erro inesperado:\n{str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
