import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import re
from datetime import timedelta
import os


class SRTShifter:
    def __init__(self, root):
        self.root = root
        self.root.title("SRT Subtitle Shifter")
        self.root.geometry("1000x600")
        self.root.resizable(True, True)

        self.file_path = None
        self.shifted_content = None  # Store the shifted content before saving

        # Configure style
        style = ttk.Style()
        style.theme_use('default')

        # Configure grid weights for resizing
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        # Main container with two columns
        main_container = ttk.Frame(root)
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_container.columnconfigure(0, weight=1)
        main_container.columnconfigure(1, weight=2)
        main_container.rowconfigure(0, weight=1)

        # Left panel for controls
        main_frame = ttk.Frame(main_container, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Title
        title_label = ttk.Label(main_frame, text="SRT Subtitle Time Shifter",
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # File selection
        file_frame = ttk.LabelFrame(main_frame, text="Select SRT File", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))

        self.file_label = ttk.Label(file_frame, text="No file selected",
                                    foreground="gray")
        self.file_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))

        browse_btn = ttk.Button(file_frame, text="Browse", command=self.browse_file)
        browse_btn.grid(row=0, column=1)

        # Time shift settings
        shift_frame = ttk.LabelFrame(main_frame, text="Time Shift Settings", padding="10")
        shift_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))

        # Direction (Plus/Minus)
        ttk.Label(shift_frame, text="Direction:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.direction_var = tk.StringVar(value="+")

        direction_frame = ttk.Frame(shift_frame)
        direction_frame.grid(row=0, column=1, sticky=tk.W, pady=5)

        ttk.Radiobutton(direction_frame, text="+ (Forward)", variable=self.direction_var,
                       value="+").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Radiobutton(direction_frame, text="- (Backward)", variable=self.direction_var,
                       value="-").pack(side=tk.LEFT)

        # Hours
        ttk.Label(shift_frame, text="Hours:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.hours_var = tk.StringVar(value="0")
        hours_spinbox = ttk.Spinbox(shift_frame, from_=0, to=23, textvariable=self.hours_var,
                                   width=10)
        hours_spinbox.grid(row=1, column=1, sticky=tk.W, pady=5)

        # Minutes
        ttk.Label(shift_frame, text="Minutes:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.minutes_var = tk.StringVar(value="0")
        minutes_spinbox = ttk.Spinbox(shift_frame, from_=0, to=59, textvariable=self.minutes_var,
                                     width=10)
        minutes_spinbox.grid(row=2, column=1, sticky=tk.W, pady=5)

        # Seconds
        ttk.Label(shift_frame, text="Seconds:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.seconds_var = tk.StringVar(value="2")
        seconds_spinbox = ttk.Spinbox(shift_frame, from_=0, to=59, textvariable=self.seconds_var,
                                     width=10)
        seconds_spinbox.grid(row=3, column=1, sticky=tk.W, pady=5)

        # Milliseconds
        ttk.Label(shift_frame, text="Milliseconds:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.milliseconds_var = tk.StringVar(value="0")
        milliseconds_spinbox = ttk.Spinbox(shift_frame, from_=0, to=999,
                                          textvariable=self.milliseconds_var, width=10)
        milliseconds_spinbox.grid(row=4, column=1, sticky=tk.W, pady=5)

        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=20)

        self.preview_btn = ttk.Button(button_frame, text="Apply Shift",
                                      command=self.preview_shift, state=tk.DISABLED)
        self.preview_btn.pack(side=tk.LEFT, padx=5)

        self.save_btn = ttk.Button(button_frame, text="Save File",
                                   command=self.save_file, state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, padx=5)

        ttk.Button(button_frame, text="Exit", command=root.quit).pack(side=tk.LEFT, padx=5)

        # Right panel for SRT content display
        right_panel = ttk.Frame(main_container, padding="20")
        right_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_panel.columnconfigure(0, weight=1)
        right_panel.rowconfigure(1, weight=1)

        # Title and sync button for content panel
        content_header = ttk.Frame(right_panel)
        content_header.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        content_header.columnconfigure(0, weight=1)

        content_title = ttk.Label(content_header, text="SRT Content Preview",
                                 font=("Arial", 12, "bold"))
        content_title.grid(row=0, column=0, sticky=tk.W)

        self.sync_btn = ttk.Button(content_header, text="Sync Selected Line",
                                   command=self.sync_selected_line, state=tk.DISABLED)
        self.sync_btn.grid(row=0, column=1, padx=(10, 0))

        # Text widget with scrollbar
        text_frame = ttk.Frame(right_panel)
        text_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)

        # Scrollbar
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Text widget
        self.content_text = tk.Text(text_frame, wrap=tk.WORD,
                                   yscrollcommand=scrollbar.set,
                                   font=("Courier", 10),
                                   bg="#f5f5f5", fg="#1a1a1a", relief=tk.SUNKEN,
                                   padx=10, pady=10)
        self.content_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.config(command=self.content_text.yview)

        # Make text selectable
        self.content_text.bind("<<Selection>>", self.on_text_selection)

        # Initial message
        self.content_text.insert("1.0", "No file loaded.\n\nSelect an SRT file to view its content here.")
        self.content_text.config(state=tk.DISABLED)

    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="Select SRT File",
            filetypes=[("SRT files", "*.srt"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path = file_path
            self.shifted_content = None
            self.file_label.config(text=os.path.basename(file_path), foreground="black")
            self.preview_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.DISABLED)
            self.sync_btn.config(state=tk.NORMAL)
            self.load_srt_content()

    def load_srt_content(self):
        """Load and display SRT file content"""
        if not self.file_path:
            return

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Update text widget
            self.content_text.config(state=tk.NORMAL)
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", content)
            self.content_text.config(state=tk.DISABLED)

        except Exception as e:
            messagebox.showerror("Error", f"Could not load file:\n{str(e)}")

    def on_text_selection(self, event=None):
        """Handle text selection in the content viewer"""
        # This is just a placeholder to track selection
        pass

    def sync_selected_line(self):
        """Sync a selected subtitle line to a specified timestamp"""
        if not self.file_path:
            messagebox.showerror("Error", "Please select an SRT file first.")
            return

        try:
            # Get selected text
            try:
                selection = self.content_text.get(tk.SEL_FIRST, tk.SEL_LAST)
            except tk.TclError:
                messagebox.showwarning("No Selection",
                    "Please select a subtitle line (including its timestamp) in the preview.")
                return

            # Extract timestamp from selection using regex
            timestamp_pattern = r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})'
            match = re.search(timestamp_pattern, selection)

            if not match:
                messagebox.showwarning("Invalid Selection",
                    "Please select text that includes a timestamp line.\nExample: 00:00:10,500 --> 00:00:13,000")
                return

            current_start = match.group(1)

            # Create dialog to get desired timestamp
            sync_dialog = tk.Toplevel(self.root)
            sync_dialog.title("Sync Subtitle")
            sync_dialog.geometry("400x250")
            sync_dialog.transient(self.root)
            sync_dialog.grab_set()

            ttk.Label(sync_dialog, text="Current timestamp:",
                     font=("Arial", 10, "bold")).pack(pady=(20, 5))
            ttk.Label(sync_dialog, text=current_start,
                     font=("Courier", 12)).pack(pady=(0, 20))

            ttk.Label(sync_dialog, text="Enter desired timestamp (HH:MM:SS,mmm):",
                     font=("Arial", 10, "bold")).pack(pady=(0, 5))

            timestamp_entry = ttk.Entry(sync_dialog, width=20, font=("Courier", 12))
            timestamp_entry.pack(pady=(0, 20))
            timestamp_entry.insert(0, current_start)
            timestamp_entry.focus()

            result = {"confirmed": False, "new_timestamp": None}

            def on_confirm():
                new_timestamp = timestamp_entry.get().strip()
                # Validate timestamp format
                if not re.match(r'^\d{2}:\d{2}:\d{2},\d{3}$', new_timestamp):
                    messagebox.showerror("Invalid Format",
                        "Please use format: HH:MM:SS,mmm\nExample: 00:00:12,500")
                    return
                result["confirmed"] = True
                result["new_timestamp"] = new_timestamp
                sync_dialog.destroy()

            def on_cancel():
                sync_dialog.destroy()

            button_frame = ttk.Frame(sync_dialog)
            button_frame.pack(pady=10)

            ttk.Button(button_frame, text="Apply", command=on_confirm).pack(side=tk.LEFT, padx=5)
            ttk.Button(button_frame, text="Cancel", command=on_cancel).pack(side=tk.LEFT, padx=5)

            # Bind Enter key to confirm
            timestamp_entry.bind('<Return>', lambda e: on_confirm())

            # Wait for dialog to close
            self.root.wait_window(sync_dialog)

            if not result["confirmed"]:
                return

            # Calculate the shift needed
            current_td = self.parse_timestamp(current_start)
            new_td = self.parse_timestamp(result["new_timestamp"])
            shift_delta = new_td - current_td

            # Update the UI with calculated shift
            total_seconds = abs(shift_delta.total_seconds())
            hours = int(total_seconds // 3600)
            minutes = int((total_seconds % 3600) // 60)
            seconds = int(total_seconds % 60)
            milliseconds = int((shift_delta.microseconds // 1000) if shift_delta.total_seconds() >= 0
                              else (1000 - (shift_delta.microseconds // 1000)) % 1000)

            if shift_delta.total_seconds() < 0:
                self.direction_var.set("-")
            else:
                self.direction_var.set("+")

            self.hours_var.set(str(hours))
            self.minutes_var.set(str(minutes))
            self.seconds_var.set(str(seconds))
            self.milliseconds_var.set(str(milliseconds))

            # Show confirmation
            shift_str = f"{'−' if shift_delta.total_seconds() < 0 else '+'}{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"
            msg = f"Shift calculated!\n\n"
            msg += f"From: {current_start}\n"
            msg += f"To:   {result['new_timestamp']}\n"
            msg += f"Shift: {shift_str}\n\n"
            msg += "Click 'Apply Shift' to preview, then 'Save File' to save."

            messagebox.showinfo("Sync Ready", msg)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")

    def parse_timestamp(self, timestamp):
        """Parse SRT timestamp to timedelta object"""
        # Format: 00:00:10,500
        time_part, ms_part = timestamp.split(',')
        h, m, s = map(int, time_part.split(':'))
        ms = int(ms_part)
        return timedelta(hours=h, minutes=m, seconds=s, milliseconds=ms)

    def format_timestamp(self, td):
        """Format timedelta object back to SRT timestamp"""
        total_seconds = int(td.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        milliseconds = td.microseconds // 1000
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

    def shift_timestamp(self, timestamp, shift_delta):
        """Shift a timestamp by the given delta"""
        td = self.parse_timestamp(timestamp)
        new_td = td + shift_delta

        # Handle negative times (set to 00:00:00,000)
        if new_td.total_seconds() < 0:
            new_td = timedelta(0)

        return self.format_timestamp(new_td)

    def preview_shift(self):
        """Apply shift and preview the result"""
        if not self.file_path:
            messagebox.showerror("Error", "Please select an SRT file first.")
            return

        try:
            # Get shift values
            hours = int(self.hours_var.get())
            minutes = int(self.minutes_var.get())
            seconds = int(self.seconds_var.get())
            milliseconds = int(self.milliseconds_var.get())
            direction = self.direction_var.get()

            # Create timedelta
            shift_delta = timedelta(hours=hours, minutes=minutes,
                                   seconds=seconds, milliseconds=milliseconds)

            # Apply direction
            if direction == "-":
                shift_delta = -shift_delta

            # Read the SRT file
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Pattern to match timestamps: 00:00:10,500 --> 00:00:13,000
            timestamp_pattern = r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})'

            def replace_timestamps(match):
                start = match.group(1)
                end = match.group(2)
                new_start = self.shift_timestamp(start, shift_delta)
                new_end = self.shift_timestamp(end, shift_delta)
                return f"{new_start} --> {new_end}"

            # Replace all timestamps
            self.shifted_content = re.sub(timestamp_pattern, replace_timestamps, content)

            # Update the display with shifted content
            self.content_text.config(state=tk.NORMAL)
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", self.shifted_content)
            self.content_text.config(state=tk.DISABLED)

            # Enable save button
            self.save_btn.config(state=tk.NORMAL)

            shift_str = f"{direction}{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"
            messagebox.showinfo("Shift Applied",
                              f"Time shift applied: {shift_str}\n\nReview the changes in the preview, then click 'Save File' to save.")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")

    def save_file(self):
        """Save the shifted content to a file"""
        if not self.shifted_content:
            messagebox.showerror("Error", "No shifted content to save. Click 'Apply Shift' first.")
            return

        try:
            # Ask where to save
            save_path = filedialog.asksaveasfilename(
                title="Save Shifted SRT File",
                defaultextension=".srt",
                initialfile=os.path.basename(self.file_path).replace('.srt', '_shifted.srt'),
                filetypes=[("SRT files", "*.srt"), ("All files", "*.*")]
            )

            if save_path:
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(self.shifted_content)

                messagebox.showinfo("Success",
                                  f"File saved successfully!\n\nSaved to: {os.path.basename(save_path)}")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")


def main():
    root = tk.Tk()
    app = SRTShifter(root)
    root.mainloop()


if __name__ == "__main__":
    main()
