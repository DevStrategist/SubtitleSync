import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import re
from datetime import timedelta
import os


# ============================================================================
# MODERN COLOR SCHEME
# ============================================================================
class Colors:
    """Modern dark theme color palette"""
    # Background colors
    BG_DARK = "#1a1b26"          # Main background
    BG_MEDIUM = "#24283b"         # Panel background
    BG_LIGHT = "#2f3549"          # Input/card background
    BG_HOVER = "#3d4259"          # Hover state

    # Accent colors
    ACCENT_PRIMARY = "#7aa2f7"    # Primary blue
    ACCENT_SUCCESS = "#9ece6a"    # Green for success
    ACCENT_WARNING = "#e0af68"    # Orange/yellow for warnings
    ACCENT_ERROR = "#f7768e"      # Red for errors
    ACCENT_PURPLE = "#bb9af7"     # Purple accent

    # Text colors
    TEXT_PRIMARY = "#c0caf5"      # Main text
    TEXT_SECONDARY = "#565f89"    # Muted text
    TEXT_BRIGHT = "#ffffff"       # Bright text

    # Border colors
    BORDER = "#3d4259"
    BORDER_FOCUS = "#7aa2f7"

    # Timestamp highlighting
    TIMESTAMP_BG = "#2d3250"
    TIMESTAMP_FG = "#7dcfff"


# ============================================================================
# CUSTOM TOOLTIP CLASS
# ============================================================================
class Tooltip:
    """Modern tooltip implementation"""
    def __init__(self, widget, text, delay=500):
        """
        Initialize a Tooltip for a given Tkinter widget.
        
        Creates a tooltip instance that will display `text` near `widget` after `delay` milliseconds when the pointer enters the widget; it also binds pointer leave and button events to hide the tooltip.
        
        Parameters:
            widget (tk.Widget): The widget to attach the tooltip to.
            text (str): The message to display in the tooltip.
            delay (int): Milliseconds to wait after pointer enter before showing the tooltip.
        """
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tooltip_window = None
        self.scheduled_id = None

        widget.bind('<Enter>', self.schedule_show)
        widget.bind('<Leave>', self.hide)
        widget.bind('<Button>', self.hide)

    def schedule_show(self, event=None):
        """
        Schedule the tooltip to be shown after the configured delay.
        
        Parameters:
            event (tk.Event | None): Optional event object from the widget binding; ignored by this method.
        """
        self.scheduled_id = self.widget.after(self.delay, self.show)

    def show(self, event=None):
        """
        Display the tooltip window positioned below the associated widget.
        
        If a tooltip is already visible, this call has no effect. When shown, a borderless
        Toplevel is created just below the widget and populated with a styled label
        containing the tooltip text.
        
        Parameters:
            event (tk.Event | None): Optional event object from an event binding; ignored
                except to match the binding signature.
        """
        if self.tooltip_window:
            return

        x = self.widget.winfo_rootx() + self.widget.winfo_width() // 2
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5

        self.tooltip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")

        frame = tk.Frame(tw, bg=Colors.BG_LIGHT, relief=tk.FLAT, bd=1,
                        highlightbackground=Colors.BORDER, highlightthickness=1)
        frame.pack()

        label = tk.Label(frame, text=self.text, justify=tk.LEFT,
                        bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY,
                        font=("SF Pro Display", 10), padx=8, pady=4)
        label.pack()

    def hide(self, event=None):
        """
        Hide the tooltip and cancel any pending scheduled show.
        
        Parameters:
            event (tk.Event | None): Optional event from an event binding; ignored by this method.
        """
        if self.scheduled_id:
            self.widget.after_cancel(self.scheduled_id)
            self.scheduled_id = None
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None


# ============================================================================
# CUSTOM STYLED BUTTON
# ============================================================================
class ModernButton(tk.Canvas):
    """Custom styled button with hover effects"""
    def __init__(self, parent, text, command=None, width=120, height=36,
                 style="primary", tooltip=None):
        """
                 Create a styled, rounded clickable button widget with optional tooltip.
                 
                 Parameters:
                     parent (tk.Widget): Parent container for the button.
                     text (str): Label text displayed on the button.
                     command (callable|None): Optional callable invoked when the button is clicked.
                     width (int): Width of the button in pixels.
                     height (int): Height of the button in pixels.
                     style (str): Visual style key; one of "primary", "secondary", "success", or "danger".
                     tooltip (str|None): Optional tooltip text shown on hover.
                 """
                 super().__init__(parent, width=width, height=height,
                        bg=Colors.BG_MEDIUM, highlightthickness=0, cursor="hand2")

        self.text = text
        self.command = command
        self.width = width
        self.height = height
        self.style = style
        self._state = tk.NORMAL
        self._hover = False

        # Style configurations
        self.styles = {
            "primary": {
                "bg": Colors.ACCENT_PRIMARY,
                "bg_hover": "#8fb2ff",
                "fg": Colors.BG_DARK,
                "disabled_bg": Colors.BG_LIGHT,
                "disabled_fg": Colors.TEXT_SECONDARY
            },
            "secondary": {
                "bg": Colors.BG_LIGHT,
                "bg_hover": Colors.BG_HOVER,
                "fg": Colors.TEXT_PRIMARY,
                "disabled_bg": Colors.BG_LIGHT,
                "disabled_fg": Colors.TEXT_SECONDARY
            },
            "success": {
                "bg": Colors.ACCENT_SUCCESS,
                "bg_hover": "#b0de7a",
                "fg": Colors.BG_DARK,
                "disabled_bg": Colors.BG_LIGHT,
                "disabled_fg": Colors.TEXT_SECONDARY
            },
            "danger": {
                "bg": Colors.ACCENT_ERROR,
                "bg_hover": "#ff8a9e",
                "fg": Colors.BG_DARK,
                "disabled_bg": Colors.BG_LIGHT,
                "disabled_fg": Colors.TEXT_SECONDARY
            }
        }

        self.draw()

        # Bindings
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        self.bind("<ButtonRelease-1>", self.on_release)

        if tooltip:
            Tooltip(self, tooltip)

    def draw(self):
        """
        Render the button's current visual state on the canvas.
        
        Redraws the entire widget: clears existing items, selects colors based on enabled/disabled and hover state, draws a rounded rectangle background, and centers the button label text.
        """
        self.delete("all")
        style = self.styles[self.style]

        if self._state == tk.DISABLED:
            bg = style["disabled_bg"]
            fg = style["disabled_fg"]
        elif self._hover:
            bg = style["bg_hover"]
            fg = style["fg"]
        else:
            bg = style["bg"]
            fg = style["fg"]

        # Draw rounded rectangle
        r = 8  # Corner radius
        self.create_rounded_rect(2, 2, self.width - 2, self.height - 2, r, fill=bg)

        # Draw text
        self.create_text(self.width // 2, self.height // 2, text=self.text,
                        font=("SF Pro Display", 11, "bold"), fill=fg)

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        """
        Create a rounded rectangle polygon on the canvas.
        
        Parameters:
            x1 (float): Left (minimum) x coordinate of the rectangle.
            y1 (float): Top (minimum) y coordinate of the rectangle.
            x2 (float): Right (maximum) x coordinate of the rectangle.
            y2 (float): Bottom (maximum) y coordinate of the rectangle.
            r (float): Corner radius; controls the curvature of each corner.
            **kwargs: Additional options forwarded to Canvas.create_polygon (e.g., fill, outline, width).
        
        Returns:
            int: Canvas item ID of the created polygon.
        """
        points = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def on_enter(self, event):
        """
        Handle pointer entering the widget to enable hover visuals.
        
        Sets the internal hover state and redraws the button unless it is disabled.
        
        Parameters:
            event (tk.Event): The Tkinter event object for the pointer-enter event.
        """
        if self._state != tk.DISABLED:
            self._hover = True
            self.draw()

    def on_leave(self, event):
        """
        Handle the mouse leaving the widget by clearing hover state and redrawing the control.
        
        Parameters:
            event (tk.Event): The Tkinter event object for the leave event (may be None).
        """
        self._hover = False
        self.draw()

    def on_click(self, event):
        """
        Handle a button press by applying a small visual offset when the widget is enabled.
        
        Applies a 1-pixel offset to the button's canvas items to produce a pressed effect if the widget is not disabled.
        """
        if self._state != tk.DISABLED and self.command:
            # Visual feedback
            self.move("all", 1, 1)

    def on_release(self, event):
        """
        Handle a mouse/button release on the widget: restore its visual position and invoke the assigned command if enabled.
        
        Parameters:
            event (tk.Event): The Tkinter event object for the release event.
        """
        if self._state != tk.DISABLED and self.command:
            self.move("all", -1, -1)
            self.command()

    def config(self, **kwargs):
        """
        Update the widget configuration and apply state-dependent visual changes.
        
        If a 'state' keyword is provided, update the internal state, set the cursor to
        "hand2" when enabled or "arrow" when disabled, and redraw the widget.
        
        Parameters:
            **kwargs: Arbitrary keyword arguments accepted by the widget.
                state (str, optional): Widget state (e.g., `tk.NORMAL` or `tk.DISABLED`).
        """
        if "state" in kwargs:
            self._state = kwargs["state"]
            self.configure(cursor="hand2" if self._state != tk.DISABLED else "arrow")
            self.draw()

    def configure(self, **kwargs):
        """
        Handle widget configuration, intercepting the `state` key to update internal enablement, cursor, and redraw.
        
        When `state` is provided, update the widget's internal `_state`, set the cursor to "hand2" when enabled or "arrow" when disabled, and redraw the control. All other keyword arguments are passed through to the base `configure` implementation.
        
        Parameters:
            **kwargs: Configuration options for the widget. Recognized key:
                state (str): If present, sets the widget's state (e.g., tk.DISABLED) and triggers cursor and visual updates.
        """
        if "state" in kwargs:
            self._state = kwargs["state"]
            super().configure(cursor="hand2" if self._state != tk.DISABLED else "arrow")
            self.draw()
        else:
            super().configure(**kwargs)


# ============================================================================
# MODERN SPINBOX
# ============================================================================
class ModernSpinbox(tk.Frame):
    """Custom styled spinbox with better visuals"""
    def __init__(self, parent, from_=0, to=59, textvariable=None, width=80):
        """
        Create a styled numeric spinbox widget with increment/decrement buttons, mouse-wheel support, and focus visuals.
        
        Initializes the widget with a numeric range and an associated text variable, builds a contained entry field flanked by decrement and increment controls, and binds focus, click, and mouse-wheel interactions to update the value.
        
        Parameters:
            parent: The parent Tk widget to which this spinbox is attached.
            from_ (int): Minimum allowed integer value (inclusive).
            to (int): Maximum allowed integer value (inclusive).
            textvariable (tk.StringVar | None): Optional StringVar to use for the entry's value; a new one is created when omitted.
            width (int): Preferred widget width in pixels.
        """
        super().__init__(parent, bg=Colors.BG_MEDIUM)

        self.var = textvariable or tk.StringVar(value=str(from_))
        self.min_val = from_
        self.max_val = to

        # Container frame with border
        self.container = tk.Frame(self, bg=Colors.BG_LIGHT,
                                 highlightbackground=Colors.BORDER,
                                 highlightthickness=1)
        self.container.pack(fill=tk.BOTH, expand=True)

        # Decrement button
        self.btn_dec = tk.Label(self.container, text="−", font=("SF Pro Display", 14),
                               bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY,
                               cursor="hand2", width=2)
        self.btn_dec.pack(side=tk.LEFT, padx=(4, 0))
        self.btn_dec.bind("<Button-1>", self.decrement)
        self.btn_dec.bind("<Enter>", lambda e: self.btn_dec.config(fg=Colors.ACCENT_PRIMARY))
        self.btn_dec.bind("<Leave>", lambda e: self.btn_dec.config(fg=Colors.TEXT_SECONDARY))

        # Entry
        self.entry = tk.Entry(self.container, textvariable=self.var, width=4,
                             font=("SF Mono", 12), bg=Colors.BG_LIGHT,
                             fg=Colors.TEXT_PRIMARY, relief=tk.FLAT,
                             justify=tk.CENTER, insertbackground=Colors.TEXT_PRIMARY,
                             highlightthickness=0, bd=0)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4, pady=6)

        # Increment button
        self.btn_inc = tk.Label(self.container, text="+", font=("SF Pro Display", 14),
                               bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY,
                               cursor="hand2", width=2)
        self.btn_inc.pack(side=tk.RIGHT, padx=(0, 4))
        self.btn_inc.bind("<Button-1>", self.increment)
        self.btn_inc.bind("<Enter>", lambda e: self.btn_inc.config(fg=Colors.ACCENT_PRIMARY))
        self.btn_inc.bind("<Leave>", lambda e: self.btn_inc.config(fg=Colors.TEXT_SECONDARY))

        # Focus effects
        self.entry.bind("<FocusIn>", self.on_focus_in)
        self.entry.bind("<FocusOut>", self.on_focus_out)

        # Mouse wheel support
        self.entry.bind("<MouseWheel>", self.on_mousewheel)
        self.container.bind("<MouseWheel>", self.on_mousewheel)

    def on_focus_in(self, event):
        """
        Set the container's focus border color when the widget receives focus.
        
        Updates the container widget's highlightbackground to the focused border color from Colors.
        """
        self.container.config(highlightbackground=Colors.BORDER_FOCUS)

    def on_focus_out(self, event):
        """
        Handle loss of focus for the spinbox container.
        
        Restores the container's border color to the theme default and validates the current numeric value,
        clamping or correcting it as necessary.
        
        Parameters:
            event (tk.Event): The focus-out event triggering this handler.
        """
        self.container.config(highlightbackground=Colors.BORDER)
        self.validate_value()

    def validate_value(self):
        """
        Clamp the current numeric value in self.var to the allowed range and store it back.
        
        Reads the value from self.var, converts it to an integer, clamps it to the range
        [self.min_val, self.max_val], and writes the clamped integer (as a string)
        back to self.var. If the current value is not a valid integer, sets self.var to
        self.min_val.
        """
        try:
            val = int(self.var.get())
            val = max(self.min_val, min(self.max_val, val))
            self.var.set(str(val))
        except ValueError:
            self.var.set(str(self.min_val))

    def increment(self, event=None):
        """
        Increment the spinbox value by one, clamped to the configured maximum.
        
        If the current value parses to an integer and is less than self.max_val, sets the value to current + 1. If the current value is not a valid integer, resets the value to self.min_val. The optional `event` parameter is ignored.
        """
        try:
            val = int(self.var.get())
            if val < self.max_val:
                self.var.set(str(val + 1))
        except ValueError:
            self.var.set(str(self.min_val))

    def decrement(self, event=None):
        """
        Decrease the current numeric value by one if it is greater than the minimum allowed.
        
        If the associated variable contains an integer greater than self.min_val, set it to that integer minus one. If the value is at or below self.min_val, leave it unchanged. If the variable cannot be parsed as an integer, reset it to self.min_val.
        """
        try:
            val = int(self.var.get())
            if val > self.min_val:
                self.var.set(str(val - 1))
        except ValueError:
            self.var.set(str(self.min_val))

    def on_mousewheel(self, event):
        """
        Handle mouse wheel scrolling to adjust the spinbox value.
        
        Parameters:
            event: Mouse wheel event; a positive `event.delta` increments the value, a non-positive `event.delta` decrements it.
        """
        if event.delta > 0:
            self.increment()
        else:
            self.decrement()


# ============================================================================
# MODERN CARD FRAME
# ============================================================================
class CardFrame(tk.Frame):
    """Modern card-style container"""
    def __init__(self, parent, title=None, **kwargs):
        """
        Create a card-style container with an inner content area and an optional title row.
        
        When a `title` is provided, a title label and a decorative separator line are added at the top of the inner area. The widget and its inner frame use the module's medium background color; additional keyword arguments are forwarded to the underlying Frame constructor.
        
        Parameters:
            parent: The parent widget in which this CardFrame will be placed.
            title (str, optional): Text to display as the card's title. If omitted, no title row is created.
            **kwargs: Additional keyword arguments forwarded to the base tk.Frame initializer (e.g., padding, relief).
        """
        super().__init__(parent, bg=Colors.BG_MEDIUM, **kwargs)

        # Inner container with padding
        self.inner = tk.Frame(self, bg=Colors.BG_MEDIUM)
        self.inner.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        if title:
            title_frame = tk.Frame(self.inner, bg=Colors.BG_MEDIUM)
            title_frame.pack(fill=tk.X, pady=(0, 12))

            tk.Label(title_frame, text=title, font=("SF Pro Display", 12, "bold"),
                    bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY).pack(side=tk.LEFT)

            # Decorative line
            tk.Frame(title_frame, bg=Colors.BORDER, height=1).pack(
                side=tk.LEFT, fill=tk.X, expand=True, padx=(12, 0), pady=8)

    def get_inner(self):
        """
        Access the inner content frame of the card.
        
        Returns:
            tk.Frame: The inner frame where child widgets should be placed.
        """
        return self.inner


# ============================================================================
# STATUS BAR
# ============================================================================
class StatusBar(tk.Frame):
    """Modern status bar with animations"""
    def __init__(self, parent):
        """
        Create a compact bottom status bar widget containing an icon, a primary status text, a right-aligned info label, and keyboard shortcut hints.
        
        Parameters:
            parent (tk.Widget): Parent/container widget to attach the status bar to. The bar is created with a fixed height of 32 pixels and uses the module's dark theme colors.
        """
        super().__init__(parent, bg=Colors.BG_DARK, height=32)
        self.pack_propagate(False)

        # Status icon
        self.icon_label = tk.Label(self, text="●", font=("SF Pro Display", 10),
                                  bg=Colors.BG_DARK, fg=Colors.TEXT_SECONDARY)
        self.icon_label.pack(side=tk.LEFT, padx=(12, 6))

        # Status text
        self.status_label = tk.Label(self, text="Ready", font=("SF Pro Display", 10),
                                    bg=Colors.BG_DARK, fg=Colors.TEXT_SECONDARY)
        self.status_label.pack(side=tk.LEFT)

        # Right side info
        self.info_label = tk.Label(self, text="", font=("SF Pro Display", 10),
                                  bg=Colors.BG_DARK, fg=Colors.TEXT_SECONDARY)
        self.info_label.pack(side=tk.RIGHT, padx=12)

        # Keyboard shortcuts hint
        self.shortcut_label = tk.Label(self, text="⌘O: Open  •  ⌘S: Save  •  ⌘⇧A: Apply",
                                      font=("SF Pro Display", 9),
                                      bg=Colors.BG_DARK, fg=Colors.TEXT_SECONDARY)
        self.shortcut_label.pack(side=tk.RIGHT, padx=12)

    def set_status(self, text, status_type="info"):
        """
        Update the status bar text and icon color according to a semantic status.
        
        Parameters:
            text (str): Message to display in the status area.
            status_type (str, optional): One of "info", "success", "warning", "error", or "working" determining the color applied to the icon and text. Defaults to "info".
        """
        colors = {
            "info": Colors.TEXT_SECONDARY,
            "success": Colors.ACCENT_SUCCESS,
            "warning": Colors.ACCENT_WARNING,
            "error": Colors.ACCENT_ERROR,
            "working": Colors.ACCENT_PRIMARY
        }
        color = colors.get(status_type, Colors.TEXT_SECONDARY)
        self.icon_label.config(fg=color)
        self.status_label.config(text=text, fg=color)

    def set_info(self, text):
        """
        Update the right-side informational text displayed in the status bar.
        
        Parameters:
            text (str): Text to show in the info area; use an empty string to clear it.
        """
        self.info_label.config(text=text)


# ============================================================================
# MAIN APPLICATION CLASS
# ============================================================================
class SRTShifter:
    def __init__(self, root):
        """
        Initialize the SRTShifter application on the provided Tk root window.
        
        Configures the main window (title, size, dark background, HiDPI scaling where available), initializes file-related state, constructs the UI, binds keyboard shortcuts, and sets the initial status message.
        
        Parameters:
            root (tk.Tk): The main Tkinter root window used for the application.
        """
        self.root = root
        self.root.title("SubtitleSync")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.resizable(True, True)

        # Set dark background
        self.root.configure(bg=Colors.BG_DARK)

        # Configure for macOS
        try:
            self.root.tk.call('tk', 'scaling', 2.0)  # HiDPI support
        except:
            pass

        self.file_path = None
        self.shifted_content = None
        self.original_content = None

        # Build UI
        self.create_ui()

        # Bind keyboard shortcuts
        self.bind_shortcuts()

        # Initialize status
        self.status_bar.set_status("Ready to sync subtitles", "info")

    def create_ui(self):
        """Build the main UI layout"""
        # Main container
        main_container = tk.Frame(self.root, bg=Colors.BG_DARK)
        main_container.pack(fill=tk.BOTH, expand=True)

        # Header
        self.create_header(main_container)

        # Content area (two panels)
        content_frame = tk.Frame(main_container, bg=Colors.BG_DARK)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        content_frame.columnconfigure(0, weight=0, minsize=320)
        content_frame.columnconfigure(1, weight=1)
        content_frame.rowconfigure(0, weight=1)

        # Left panel (controls)
        self.create_left_panel(content_frame)

        # Right panel (preview)
        self.create_right_panel(content_frame)

        # Status bar
        self.status_bar = StatusBar(main_container)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def create_header(self, parent):
        """Create the app header - compact version"""
        header = tk.Frame(parent, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, padx=20, pady=(12, 8))

        # App icon/title in one line
        tk.Label(header, text="🎬", font=("SF Pro Display", 20),
                bg=Colors.BG_DARK).pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(header, text="SubtitleSync", font=("SF Pro Display", 18, "bold"),
                bg=Colors.BG_DARK, fg=Colors.TEXT_BRIGHT).pack(side=tk.LEFT)

    def create_left_panel(self, parent):
        """
        Builds and attaches the left-side control panel containing file selection, time-shift inputs, quick presets, and action buttons.
        
        Creates and packs the panel into the given parent widget and initializes the widgets and control variables used by the UI. Sets instance attributes for key controls and state: file_label, browse_btn, direction_var, forward_btn, backward_btn, hours_var, minutes_var, seconds_var, milliseconds_var, apply_btn, save_btn, and reset_btn.
        
        Parameters:
            parent (tk.Widget): Container widget to which the left panel will be added.
        """
        left_panel = tk.Frame(parent, bg=Colors.BG_DARK)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # File selection - compact
        file_frame = tk.Frame(left_panel, bg=Colors.BG_MEDIUM)
        file_frame.pack(fill=tk.X, pady=(0, 8))

        file_inner = tk.Frame(file_frame, bg=Colors.BG_MEDIUM)
        file_inner.pack(fill=tk.X, padx=12, pady=10)

        tk.Label(file_inner, text="File", font=("SF Pro Display", 11, "bold"),
                bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY).pack(anchor=tk.W)

        self.file_label = tk.Label(file_inner, text="No file selected",
                                  font=("SF Pro Display", 10),
                                  bg=Colors.BG_MEDIUM, fg=Colors.TEXT_SECONDARY)
        self.file_label.pack(anchor=tk.W, pady=(4, 8))

        self.browse_btn = ModernButton(file_inner, text="Browse",
                                       command=self.browse_file, width=100, height=30,
                                       style="secondary", tooltip="Open file (⌘O)")
        self.browse_btn.pack(anchor=tk.W)

        # Time Shift section - compact
        shift_frame = tk.Frame(left_panel, bg=Colors.BG_MEDIUM)
        shift_frame.pack(fill=tk.X, pady=(0, 8))

        shift_inner = tk.Frame(shift_frame, bg=Colors.BG_MEDIUM)
        shift_inner.pack(fill=tk.X, padx=12, pady=10)

        tk.Label(shift_inner, text="Time Shift", font=("SF Pro Display", 11, "bold"),
                bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY).pack(anchor=tk.W, pady=(0, 8))

        # Direction toggle - inline
        self.direction_var = tk.StringVar(value="+")
        dir_row = tk.Frame(shift_inner, bg=Colors.BG_MEDIUM)
        dir_row.pack(fill=tk.X, pady=(0, 10))

        self.forward_btn = tk.Label(dir_row, text="+",
                                   font=("SF Pro Display", 12, "bold"),
                                   bg=Colors.ACCENT_PRIMARY, fg=Colors.BG_DARK,
                                   padx=12, pady=4, cursor="hand2")
        self.forward_btn.pack(side=tk.LEFT, padx=(0, 4))
        self.forward_btn.bind("<Button-1>", lambda e: self.set_direction("+"))

        self.backward_btn = tk.Label(dir_row, text="−",
                                    font=("SF Pro Display", 12),
                                    bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY,
                                    padx=12, pady=4, cursor="hand2")
        self.backward_btn.pack(side=tk.LEFT)
        self.backward_btn.bind("<Button-1>", lambda e: self.set_direction("-"))

        # Time inputs with labels
        self.hours_var = tk.StringVar(value="0")
        self.minutes_var = tk.StringVar(value="0")
        self.seconds_var = tk.StringVar(value="2")
        self.milliseconds_var = tk.StringVar(value="0")

        time_row = tk.Frame(shift_inner, bg=Colors.BG_MEDIUM)
        time_row.pack(fill=tk.X, pady=(0, 10))

        self.create_labeled_time_input(time_row, "Hours", self.hours_var, 0, 23)
        self.create_labeled_time_input(time_row, "Min", self.minutes_var, 0, 59)
        self.create_labeled_time_input(time_row, "Sec", self.seconds_var, 0, 59)
        self.create_labeled_time_input(time_row, "Ms", self.milliseconds_var, 0, 999, width=4)

        # Quick presets - compact
        presets_row = tk.Frame(shift_inner, bg=Colors.BG_MEDIUM)
        presets_row.pack(fill=tk.X)

        for text, ms in [("−1s", -1000), ("−.5", -500), ("+.5", 500), ("+1s", 1000)]:
            btn = tk.Label(presets_row, text=text, font=("SF Mono", 9),
                          bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY,
                          padx=8, pady=3, cursor="hand2")
            btn.pack(side=tk.LEFT, padx=(0, 4))
            btn.bind("<Button-1>", lambda e, m=ms: self.apply_preset(m))
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=Colors.BG_HOVER))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=Colors.BG_LIGHT))

        # Actions section - compact
        action_frame = tk.Frame(left_panel, bg=Colors.BG_MEDIUM)
        action_frame.pack(fill=tk.X)

        action_inner = tk.Frame(action_frame, bg=Colors.BG_MEDIUM)
        action_inner.pack(fill=tk.X, padx=12, pady=10)

        tk.Label(action_inner, text="Actions", font=("SF Pro Display", 11, "bold"),
                bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY).pack(anchor=tk.W, pady=(0, 8))

        # All buttons in one row
        btn_row = tk.Frame(action_inner, bg=Colors.BG_MEDIUM)
        btn_row.pack(fill=tk.X)

        self.apply_btn = ModernButton(btn_row, text="Apply",
                                      command=self.preview_shift, width=80, height=30,
                                      style="primary", tooltip="Preview shift (⌘⇧A)")
        self.apply_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.apply_btn.config(state=tk.DISABLED)

        self.save_btn = ModernButton(btn_row, text="Save",
                                     command=self.save_file, width=80, height=30,
                                     style="success", tooltip="Save file (⌘S)")
        self.save_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.save_btn.config(state=tk.DISABLED)

        self.reset_btn = ModernButton(btn_row, text="Reset",
                                      command=self.reset_preview, width=80, height=30,
                                      style="secondary", tooltip="Reset preview")
        self.reset_btn.pack(side=tk.LEFT)
        self.reset_btn.config(state=tk.DISABLED)

    def create_labeled_time_input(self, parent, label, var, min_val, max_val, width=3):
        """
        Create and pack a compact labeled numeric time input bound to a StringVar.
        
        Creates a small labeled input widget (hours/minutes/seconds/milliseconds style) inside `parent`,
        binds it to `var`, and clamps the entered integer to the inclusive range [min_val, max_val]
        when the entry loses focus. The widget is packed to the left with a small horizontal gap.
        
        Parameters:
            parent (tk.Widget): Container to pack the labeled input into.
            label (str): Text label displayed above the input.
            var (tk.StringVar): Variable holding the input value; updated with the clamped integer string.
            min_val (int): Minimum allowed integer value; values below are replaced with this on validation.
            max_val (int): Maximum allowed integer value; values above are replaced with this on validation.
            width (int, optional): Entry display width in characters. Defaults to 3.
        """
        container = tk.Frame(parent, bg=Colors.BG_MEDIUM)
        container.pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(container, text=label, font=("SF Pro Display", 9),
                bg=Colors.BG_MEDIUM, fg=Colors.TEXT_SECONDARY).pack(anchor=tk.W)

        frame = tk.Frame(container, bg=Colors.BG_LIGHT, highlightbackground=Colors.BORDER,
                        highlightthickness=1)
        frame.pack(pady=(2, 0))

        entry = tk.Entry(frame, textvariable=var, width=width,
                        font=("SF Mono", 11), bg=Colors.BG_LIGHT,
                        fg=Colors.TEXT_PRIMARY, relief=tk.FLAT,
                        justify=tk.CENTER, insertbackground=Colors.TEXT_PRIMARY,
                        highlightthickness=0, bd=0)
        entry.pack(padx=4, pady=4)

        def validate(event):
            """
            Clamp the integer value in the associated StringVar to the allowed range and correct invalid input.
            
            If the current value of `var` parses as an integer, it is clamped to the interval [min_val, max_val] and the clamped integer is written back to `var`. If parsing fails, `var` is set to `min_val`.
            
            Parameters:
                event: The Tkinter event that triggered validation (ignored).
            """
            try:
                val = int(var.get())
                val = max(min_val, min(max_val, val))
                var.set(str(val))
            except ValueError:
                var.set(str(min_val))

        entry.bind("<FocusOut>", validate)

    def create_right_panel(self, parent):
        """
        Builds the right-side preview panel containing the subtitle preview and related controls.
        
        Creates a framed preview area with a header and a "Sync Line" button, a read-only line-numbers column, the main subtitle Text widget (assigned to self.content_text), and a vertical scrollbar. Configures syntax highlighting tags for timestamps, numbers, and arrows, binds selection, key and mouse-wheel events, and inserts the initial welcome message. Also creates and stores the line numbers widget (self.line_numbers) and the sync button (self.sync_btn).
        
        Parameters:
            parent (tk.Widget): Parent container in which the preview panel will be placed.
        """
        right_panel = tk.Frame(parent, bg=Colors.BG_DARK)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.rowconfigure(1, weight=1)
        right_panel.columnconfigure(0, weight=1)

        # Header
        header = tk.Frame(right_panel, bg=Colors.BG_DARK)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        tk.Label(header, text="Preview", font=("SF Pro Display", 12, "bold"),
                bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY).pack(side=tk.LEFT)

        self.sync_btn = ModernButton(header, text="Sync Line",
                                     command=self.sync_selected_line, width=100,
                                     style="secondary", tooltip="Sync selected timestamp")
        self.sync_btn.pack(side=tk.RIGHT)
        self.sync_btn.config(state=tk.DISABLED)

        # Text area container
        text_container = tk.Frame(right_panel, bg=Colors.BG_MEDIUM,
                                 highlightbackground=Colors.BORDER,
                                 highlightthickness=1)
        text_container.grid(row=1, column=0, sticky="nsew")
        text_container.rowconfigure(0, weight=1)
        text_container.columnconfigure(0, weight=1)

        # Line numbers
        self.line_numbers = tk.Text(text_container, width=4, font=("SF Mono", 11),
                                   bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY,
                                   relief=tk.FLAT, padx=8, pady=12, state=tk.DISABLED,
                                   cursor="arrow", highlightthickness=0)
        self.line_numbers.grid(row=0, column=0, sticky="ns")

        # Main text widget
        self.content_text = tk.Text(text_container, wrap=tk.WORD,
                                   font=("SF Mono", 11), bg=Colors.BG_MEDIUM,
                                   fg=Colors.TEXT_PRIMARY, relief=tk.FLAT,
                                   padx=12, pady=12, insertbackground=Colors.TEXT_PRIMARY,
                                   selectbackground=Colors.ACCENT_PRIMARY,
                                   selectforeground=Colors.BG_DARK,
                                   highlightthickness=0)
        self.content_text.grid(row=0, column=1, sticky="nsew")

        # Vertical scrollbar only
        v_scrollbar = tk.Scrollbar(text_container, orient=tk.VERTICAL,
                                  command=self.on_scroll_y)
        v_scrollbar.grid(row=0, column=2, sticky="ns")

        self.content_text.config(yscrollcommand=v_scrollbar.set)

        # Configure tags for syntax highlighting
        self.content_text.tag_configure("timestamp",
                                       foreground=Colors.TIMESTAMP_FG,
                                       font=("SF Mono", 11, "bold"))
        self.content_text.tag_configure("number",
                                       foreground=Colors.ACCENT_PURPLE)
        self.content_text.tag_configure("arrow",
                                       foreground=Colors.TEXT_SECONDARY)

        # Bind events
        self.content_text.bind("<<Selection>>", self.on_text_selection)
        self.content_text.bind("<KeyRelease>", self.update_line_numbers)
        self.content_text.bind("<MouseWheel>", self.on_mousewheel)

        # Initial message
        self.show_welcome_message()

    def show_welcome_message(self):
        """
        Populate the preview pane with the static welcome message and prepare the preview for read-only display.
        
        Inserts the built-in welcome text into the content preview, applies the timestamp highlighting tag for the header line, disables editing of the preview, and refreshes the visible line numbers.
        """
        self.content_text.config(state=tk.NORMAL)
        self.content_text.delete("1.0", tk.END)

        welcome = """
   Welcome to SubtitleSync!

   ─────────────────────────────────────

   Get started:

   1. Click "Browse Files" or drop an SRT file
   2. Set your desired time shift
   3. Click "Apply Shift" to preview
   4. Save your synchronized subtitles

   ─────────────────────────────────────

   Tips:

   • Use "Sync Line" to align a specific
     subtitle to a known timestamp

   • Quick presets help with common adjustments

   • Keyboard shortcuts:
     ⌘O - Open file
     ⌘S - Save file
     ⌘⇧A - Apply shift

"""
        self.content_text.insert("1.0", welcome)
        self.content_text.tag_add("timestamp", "3.3", "3.24")  # "Welcome to SubtitleSync!"
        self.content_text.config(state=tk.DISABLED)
        self.update_line_numbers()

    def on_scroll_y(self, *args):
        """Sync line numbers scroll with main text"""
        self.content_text.yview(*args)
        self.line_numbers.yview(*args)

    def on_mousewheel(self, event):
        """
        Scroll both the content and line numbers vertically in response to a mouse wheel event.
        
        Parameters:
            event: The mouse wheel event containing a `delta` attribute used to determine scroll direction and amount.
        
        Returns:
            str: `"break"` to stop further event propagation and prevent default scrolling behavior.
        """
        self.content_text.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.line_numbers.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    def update_line_numbers(self, event=None):
        """
        Refresh the line-number gutter so it matches the current number of lines in the content text widget.
        
        This updates the read-only `line_numbers` Text widget to contain a numbered list from 1 to the number of lines present in `content_text`. The optional `event` parameter is accepted for use as an event handler but is ignored.
        """
        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete("1.0", tk.END)

        line_count = int(self.content_text.index("end-1c").split(".")[0])
        line_numbers_text = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_numbers.insert("1.0", line_numbers_text)
        self.line_numbers.config(state=tk.DISABLED)

    def highlight_syntax(self):
        """
        Apply text tags to the editor content for SRT-specific syntax highlighting.
        
        Applies the "timestamp" tag to occurrences of timestamps in the format HH:MM:SS,mmm, the "arrow" tag to all "-->" arrow markers, and the "number" tag to lines that contain only a subtitle index (one or more digits). Existing "timestamp", "arrow", and "number" tags are removed before reapplying.
        """
        self.content_text.tag_remove("timestamp", "1.0", tk.END)
        self.content_text.tag_remove("number", "1.0", tk.END)
        self.content_text.tag_remove("arrow", "1.0", tk.END)

        content = self.content_text.get("1.0", tk.END)

        # Highlight timestamps
        timestamp_pattern = r'\d{2}:\d{2}:\d{2},\d{3}'
        for match in re.finditer(timestamp_pattern, content):
            start_idx = f"1.0 + {match.start()} chars"
            end_idx = f"1.0 + {match.end()} chars"
            self.content_text.tag_add("timestamp", start_idx, end_idx)

        # Highlight arrows
        arrow_pattern = r'-->'
        for match in re.finditer(arrow_pattern, content):
            start_idx = f"1.0 + {match.start()} chars"
            end_idx = f"1.0 + {match.end()} chars"
            self.content_text.tag_add("arrow", start_idx, end_idx)

        # Highlight subtitle numbers (lines that are just numbers)
        for match in re.finditer(r'^(\d+)\s*$', content, re.MULTILINE):
            start_idx = f"1.0 + {match.start()} chars"
            end_idx = f"1.0 + {match.end()} chars"
            self.content_text.tag_add("number", start_idx, end_idx)

    def bind_shortcuts(self):
        """
        Register global keyboard shortcuts on the application root for common actions.
        
        Binds:
        - Command+O: open the file browser to select an SRT file.
        - Command+S: save the currently shifted content to disk.
        - Command+Shift+A: apply/preview the current time shift.
        - Escape: move focus back to the root window.
        """
        self.root.bind("<Command-o>", lambda e: self.browse_file())
        self.root.bind("<Command-s>", lambda e: self.save_file())
        self.root.bind("<Command-Shift-a>", lambda e: self.preview_shift())
        self.root.bind("<Command-Shift-A>", lambda e: self.preview_shift())
        self.root.bind("<Escape>", lambda e: self.root.focus_set())

    def set_direction(self, direction):
        """
        Set the time-shift direction and update the forward/backward button appearance.
        
        Parameters:
            direction (str): "+" to select forward (advance) or "-" to select backward (delay); updates the internal direction_var and the visual state of the forward/backward buttons.
        """
        self.direction_var.set(direction)
        if direction == "+":
            self.forward_btn.config(bg=Colors.ACCENT_PRIMARY, fg=Colors.BG_DARK,
                                   font=("SF Pro Display", 11, "bold"))
            self.backward_btn.config(bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY,
                                    font=("SF Pro Display", 11))
        else:
            self.forward_btn.config(bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY,
                                   font=("SF Pro Display", 11))
            self.backward_btn.config(bg=Colors.ACCENT_PRIMARY, fg=Colors.BG_DARK,
                                    font=("SF Pro Display", 11, "bold"))

    def apply_preset(self, delta_ms):
        """
        Adjust the current time-shift inputs by a millisecond delta.
        
        Updates the hours, minutes, seconds, and milliseconds StringVars shown in the UI to reflect applying delta_ms to the current configured shift. The current direction control is respected (a "+" applies delta_ms, a "-" applies -delta_ms); if the resulting total shift is negative the direction is flipped and the magnitude is made positive. The hours value is clamped to 23. After updating the input variables, the status bar is set to summarize the adjustment.
        
        Parameters:
            delta_ms (int): Milliseconds to apply to the current shift (can be positive or negative).
        """
        # Get current total milliseconds
        try:
            current_h = int(self.hours_var.get())
            current_m = int(self.minutes_var.get())
            current_s = int(self.seconds_var.get())
            current_ms = int(self.milliseconds_var.get())
        except ValueError:
            current_h = current_m = current_s = current_ms = 0

        # Calculate current total in ms
        current_total_ms = (current_h * 3600000 + current_m * 60000 +
                           current_s * 1000 + current_ms)

        # Apply direction
        direction = 1 if self.direction_var.get() == "+" else -1

        # Add delta (respecting current direction)
        new_total_ms = current_total_ms + (delta_ms * direction)

        # If result is negative, flip direction and make positive
        if new_total_ms < 0:
            self.set_direction("-" if self.direction_var.get() == "+" else "+")
            new_total_ms = abs(new_total_ms)

        # Convert back to h:m:s:ms
        new_h = new_total_ms // 3600000
        new_total_ms %= 3600000
        new_m = new_total_ms // 60000
        new_total_ms %= 60000
        new_s = new_total_ms // 1000
        new_ms = new_total_ms % 1000

        # Clamp values
        new_h = min(23, new_h)

        self.hours_var.set(str(new_h))
        self.minutes_var.set(str(new_m))
        self.seconds_var.set(str(new_s))
        self.milliseconds_var.set(str(new_ms))

        # Show status
        sign = '+' if self.direction_var.get() == '+' else '−'
        delta_sign = '+' if delta_ms >= 0 else ''
        self.status_bar.set_status(f"Adjusted by {delta_sign}{delta_ms}ms → {sign}{new_h}:{new_m:02d}:{new_s:02d}.{new_ms:03d}", "info")

    def browse_file(self):
        """
        Show a file chooser, load the selected SRT file, and update the UI state.
        
        If the user selects a file, store its path on self.file_path, clear any cached shifted content, update the displayed filename, enable or disable the Apply/Sync/Save/Reset controls appropriately, load the file into the preview pane, and update the status bar and subtitle count.
        """
        file_path = filedialog.askopenfilename(
            title="Select SRT File",
            filetypes=[("SRT files", "*.srt"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path = file_path
            self.shifted_content = None

            # Update file label
            filename = os.path.basename(file_path)
            self.file_label.config(text=f"📄 {filename}", fg=Colors.TEXT_PRIMARY)

            # Enable buttons
            self.apply_btn.config(state=tk.NORMAL)
            self.sync_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.DISABLED)
            self.reset_btn.config(state=tk.DISABLED)

            # Load content
            self.load_srt_content()

            # Update status
            self.status_bar.set_status(f"Loaded: {filename}", "success")
            self.status_bar.set_info(f"{self.count_subtitles()} subtitles")

    def count_subtitles(self):
        """
        Count subtitle entries in the currently loaded SRT content.
        
        Counts lines that consist solely of an integer (subtitle index) in the loaded file. Returns 0 if no content is loaded.
        
        Returns:
        	int: Number of subtitle entries found.
        """
        if not self.original_content:
            return 0
        pattern = r'^\d+\s*$'
        return len(re.findall(pattern, self.original_content, re.MULTILINE))

    def load_srt_content(self):
        """
        Load the SRT file located at self.file_path and update the preview.
        
        Reads the file into self.original_content, populates the preview Text widget with the file contents (with the widget left read-only), applies syntax highlighting, and refreshes the visible line numbers. If no file_path is set the method does nothing. On I/O or parsing errors a modal error dialog is shown via self.show_error.
        """
        if not self.file_path:
            return

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            self.original_content = content

            # Update text widget
            self.content_text.config(state=tk.NORMAL)
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", content)

            # Apply syntax highlighting
            self.highlight_syntax()

            self.content_text.config(state=tk.DISABLED)
            self.update_line_numbers()

        except Exception as e:
            self.show_error("Load Error", f"Could not load file:\n{str(e)}")

    def on_text_selection(self, event=None):
        """Handle text selection in the content viewer"""
        pass

    def sync_selected_line(self):
        """
        Open a dialog to synchronize the start time of the currently selected subtitle line.
        
        This requires an SRT file to be loaded and a text selection that includes a timestamp line
        in the format "HH:MM:SS,mmm --> HH:MM:SS,mmm". If no file is loaded or the selection
        does not contain a valid timestamp line, a user-facing warning or error is shown.
        On success, the function invokes the sync dialog with the selected line's start timestamp.
        """
        if not self.file_path:
            self.show_error("Error", "Please select an SRT file first.")
            return

        # Enable text widget temporarily for selection
        self.content_text.config(state=tk.NORMAL)

        try:
            # Get selected text
            try:
                selection = self.content_text.get(tk.SEL_FIRST, tk.SEL_LAST)
            except tk.TclError:
                self.show_warning("No Selection",
                    "Please select a subtitle line (including its timestamp) in the preview.")
                self.content_text.config(state=tk.DISABLED)
                return

            # Extract timestamp from selection
            timestamp_pattern = r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})'
            match = re.search(timestamp_pattern, selection)

            if not match:
                self.show_warning("Invalid Selection",
                    "Please select text that includes a timestamp line.\nExample: 00:00:10,500 --> 00:00:13,000")
                self.content_text.config(state=tk.DISABLED)
                return

            current_start = match.group(1)

            # Create modern sync dialog
            self.show_sync_dialog(current_start)

        except Exception as e:
            self.show_error("Error", f"An error occurred:\n{str(e)}")

        self.content_text.config(state=tk.DISABLED)

    def show_sync_dialog(self, current_timestamp):
        """
        Open a modal dialog to enter a replacement timestamp and apply the computed time shift to the UI.
        
        Displays a centered dialog pre-filled with current_timestamp; if the user confirms a valid `HH:MM:SS,mmm` value the function computes the difference between the new and current timestamps, updates the instance's direction and the hours/minutes/seconds/milliseconds input variables, and updates the status bar with a summary of the calculated shift. If the user cancels, no state is changed. If the entered timestamp is invalid, an error dialog is shown and no change is applied.
        
        Parameters:
            current_timestamp (str): The currently-selected timestamp in `HH:MM:SS,mmm` format to be replaced.
        """
        dialog = tk.Toplevel(self.root)
        dialog.title("Sync Subtitle")
        dialog.geometry("420x340")
        dialog.configure(bg=Colors.BG_DARK)
        dialog.transient(self.root)
        dialog.grab_set()

        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 420) // 2
        y = (dialog.winfo_screenheight() - 340) // 2
        dialog.geometry(f"+{x}+{y}")

        # Content
        content = tk.Frame(dialog, bg=Colors.BG_DARK)
        content.pack(fill=tk.BOTH, expand=True, padx=24, pady=24)

        tk.Label(content, text="Sync Timestamp", font=("SF Pro Display", 16, "bold"),
                bg=Colors.BG_DARK, fg=Colors.TEXT_BRIGHT).pack(anchor=tk.W, pady=(0, 16))

        # Current timestamp
        current_frame = tk.Frame(content, bg=Colors.BG_LIGHT, padx=16, pady=12)
        current_frame.pack(fill=tk.X, pady=(0, 16))

        tk.Label(current_frame, text="Current:", font=("SF Pro Display", 10),
                bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY).pack(anchor=tk.W)
        tk.Label(current_frame, text=current_timestamp, font=("SF Mono", 14),
                bg=Colors.BG_LIGHT, fg=Colors.TIMESTAMP_FG).pack(anchor=tk.W, pady=(4, 0))

        # New timestamp
        tk.Label(content, text="New timestamp (HH:MM:SS,mmm):",
                font=("SF Pro Display", 10), bg=Colors.BG_DARK,
                fg=Colors.TEXT_SECONDARY).pack(anchor=tk.W, pady=(0, 6))

        entry_frame = tk.Frame(content, bg=Colors.BG_LIGHT,
                              highlightbackground=Colors.BORDER, highlightthickness=1)
        entry_frame.pack(fill=tk.X)

        timestamp_entry = tk.Entry(entry_frame, font=("SF Mono", 14), bg=Colors.BG_LIGHT,
                                  fg=Colors.TEXT_PRIMARY, relief=tk.FLAT,
                                  insertbackground=Colors.TEXT_PRIMARY)
        timestamp_entry.pack(fill=tk.X, padx=12, pady=10)
        timestamp_entry.insert(0, current_timestamp)
        timestamp_entry.focus()
        timestamp_entry.select_range(0, tk.END)

        result = {"confirmed": False, "new_timestamp": None}

        def on_confirm():
            """
            Validate the timestamp entered by the user; on successful validation set result["confirmed"]
            to True, store the parsed timestamp string in result["new_timestamp"], and close the dialog.
            If the format is invalid, display an error message and leave the dialog open.
            """
            new_timestamp = timestamp_entry.get().strip()
            if not re.match(r'^\d{2}:\d{2}:\d{2},\d{3}$', new_timestamp):
                self.show_error("Invalid Format",
                    "Please use format: HH:MM:SS,mmm\nExample: 00:00:12,500")
                return
            result["confirmed"] = True
            result["new_timestamp"] = new_timestamp
            dialog.destroy()

        def on_cancel():
            """
            Close the modal dialog and destroy its window.
            
            This discards any input or pending actions tied to the dialog by destroying the dialog widget.
            """
            dialog.destroy()

        # Buttons
        btn_frame = tk.Frame(content, bg=Colors.BG_DARK)
        btn_frame.pack(fill=tk.X, pady=(20, 0))

        cancel_btn = ModernButton(btn_frame, text="Cancel", command=on_cancel,
                                 width=100, style="secondary")
        cancel_btn.pack(side=tk.RIGHT, padx=(8, 0))

        apply_btn = ModernButton(btn_frame, text="Calculate", command=on_confirm,
                                width=100, style="primary")
        apply_btn.pack(side=tk.RIGHT)

        timestamp_entry.bind('<Return>', lambda e: on_confirm())
        timestamp_entry.bind('<Escape>', lambda e: on_cancel())

        self.root.wait_window(dialog)

        if not result["confirmed"]:
            return

        # Calculate shift
        current_td = self.parse_timestamp(current_timestamp)
        new_td = self.parse_timestamp(result["new_timestamp"])
        shift_delta = new_td - current_td

        # Update UI with calculated shift
        total_seconds = abs(shift_delta.total_seconds())
        hours = int(total_seconds // 3600)
        minutes = int((total_seconds % 3600) // 60)
        seconds = int(total_seconds % 60)
        milliseconds = int((shift_delta.microseconds // 1000) if shift_delta.total_seconds() >= 0
                          else (1000 - (shift_delta.microseconds // 1000)) % 1000)

        if shift_delta.total_seconds() < 0:
            self.set_direction("-")
        else:
            self.set_direction("+")

        self.hours_var.set(str(hours))
        self.minutes_var.set(str(minutes))
        self.seconds_var.set(str(seconds))
        self.milliseconds_var.set(str(milliseconds))

        # Update status
        sign = '+' if shift_delta.total_seconds() >= 0 else '−'
        self.status_bar.set_status(
            f"Shift calculated: {sign}{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}",
            "success"
        )

    def parse_timestamp(self, timestamp):
        """
        Convert an SRT timestamp string (format "HH:MM:SS,mmm") into a timedelta.
        
        Parameters:
            timestamp (str): Timestamp in SRT format "HH:MM:SS,mmm" (hours:minutes:seconds,milliseconds).
        
        Returns:
            timedelta: A datetime.timedelta representing the parsed timestamp, including milliseconds.
        """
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
        """
        Apply a time delta to an SRT timestamp string and return the resulting timestamp.
        
        Parameters:
            timestamp (str): Timestamp in "HH:MM:SS,mmm" format.
            shift_delta (datetime.timedelta): Time delta to add to the timestamp (may be negative).
        
        Returns:
            str: Resulting timestamp in "HH:MM:SS,mmm" format; values earlier than 00:00:00,000 are clamped to "00:00:00,000".
        """
        td = self.parse_timestamp(timestamp)
        new_td = td + shift_delta

        if new_td.total_seconds() < 0:
            new_td = timedelta(0)

        return self.format_timestamp(new_td)

    def preview_shift(self):
        """
        Apply the configured time shift to the loaded SRT and update the preview.
        
        Reads the currently selected SRT file, shifts every subtitle timestamp by the hours/minutes/seconds/milliseconds and direction set in the UI, stores the result in self.shifted_content, and refreshes the preview (content_text) with syntax highlighting and updated line numbers. Also enables the Save and Reset controls and sets an informative status message. If no file is selected, shows an error and returns; on unexpected errors shows an error dialog and sets the status to error.
        """
        if not self.file_path:
            self.show_error("Error", "Please select an SRT file first.")
            return

        try:
            self.status_bar.set_status("Applying time shift...", "working")
            self.root.update()

            # Get shift values
            hours = int(self.hours_var.get())
            minutes = int(self.minutes_var.get())
            seconds = int(self.seconds_var.get())
            milliseconds = int(self.milliseconds_var.get())
            direction = self.direction_var.get()

            # Create timedelta
            shift_delta = timedelta(hours=hours, minutes=minutes,
                                   seconds=seconds, milliseconds=milliseconds)

            if direction == "-":
                shift_delta = -shift_delta

            # Read the SRT file
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Pattern to match timestamps
            timestamp_pattern = r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})'

            def replace_timestamps(match):
                """
                Produce a replacement SRT timestamp line with the matched start and end timestamps shifted by the outer-scope `shift_delta`.
                
                Parameters:
                    match (re.Match): A regex match where group 1 is the start timestamp and group 2 is the end timestamp in "HH:MM:SS,mmm" format.
                
                Returns:
                    str: A timestamp line "HH:MM:SS,mmm --> HH:MM:SS,mmm" where both timestamps have been shifted by `shift_delta`.
                """
                start = match.group(1)
                end = match.group(2)
                new_start = self.shift_timestamp(start, shift_delta)
                new_end = self.shift_timestamp(end, shift_delta)
                return f"{new_start} --> {new_end}"

            # Replace all timestamps
            self.shifted_content = re.sub(timestamp_pattern, replace_timestamps, content)

            # Update the display
            self.content_text.config(state=tk.NORMAL)
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", self.shifted_content)
            self.highlight_syntax()
            self.content_text.config(state=tk.DISABLED)
            self.update_line_numbers()

            # Enable buttons
            self.save_btn.config(state=tk.NORMAL)
            self.reset_btn.config(state=tk.NORMAL)

            # Update status
            shift_str = f"{direction}{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"
            self.status_bar.set_status(f"Shift applied: {shift_str}", "success")

        except Exception as e:
            self.show_error("Error", f"An error occurred:\n{str(e)}")
            self.status_bar.set_status("Shift failed", "error")

    def reset_preview(self):
        """
        Restore the preview text to the originally loaded SRT content.
        
        Replaces the preview text with `original_content`, reapplies syntax highlighting, refreshes line numbers,
        clears any stored `shifted_content`, disables the Save and Reset action buttons, and updates the status bar.
        """
        if self.original_content:
            self.content_text.config(state=tk.NORMAL)
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", self.original_content)
            self.highlight_syntax()
            self.content_text.config(state=tk.DISABLED)
            self.update_line_numbers()

            self.shifted_content = None
            self.save_btn.config(state=tk.DISABLED)
            self.reset_btn.config(state=tk.DISABLED)

            self.status_bar.set_status("Preview reset to original", "info")

    def save_file(self):
        """
        Open a save dialog and write the current shifted SRT content to disk.
        
        If no shifted content exists, shows an error and does nothing. Otherwise prompts the user for a save location (defaulting the filename to the original name with `_synced.srt`), writes `self.shifted_content` using UTF-8 encoding, updates the status bar on success, and shows a confirmation dialog. On failure, shows an error dialog describing the problem.
        """
        if not self.shifted_content:
            self.show_error("Error", "No shifted content to save. Click 'Apply Shift' first.")
            return

        try:
            save_path = filedialog.asksaveasfilename(
                title="Save Shifted SRT File",
                defaultextension=".srt",
                initialfile=os.path.basename(self.file_path).replace('.srt', '_synced.srt'),
                filetypes=[("SRT files", "*.srt"), ("All files", "*.*")]
            )

            if save_path:
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(self.shifted_content)

                self.status_bar.set_status(f"Saved: {os.path.basename(save_path)}", "success")
                self.show_success("Success", f"File saved successfully!\n\n{os.path.basename(save_path)}")

        except Exception as e:
            self.show_error("Error", f"An error occurred:\n{str(e)}")

    def show_error(self, title, message):
        """
        Display an error dialog to the user and update the status bar to an error state.
        
        Parameters:
            title (str): Title shown on the error dialog.
            message (str): Error message displayed in the dialog.
        """
        messagebox.showerror(title, message)
        self.status_bar.set_status("Error occurred", "error")

    def show_warning(self, title, message):
        """
        Display a warning message box to the user.
        
        Parameters:
            title (str): Title text shown in the dialog window.
            message (str): Warning message body displayed to the user.
        """
        messagebox.showwarning(title, message)

    def show_success(self, title, message):
        """
        Display a modal informational dialog indicating a successful operation.
        
        Parameters:
            title (str): The dialog window title.
            message (str): The message text displayed inside the dialog.
        """
        messagebox.showinfo(title, message)


def main():
    """
    Create and run the SRTShifter Tkinter application.
    
    Initializes the Tk root window, attempts to set an application icon if available, instantiates SRTShifter with the root, and starts the Tkinter main event loop.
    """
    root = tk.Tk()

    # Set app icon (if available)
    try:
        root.iconbitmap('')  # Would set icon if we had one
    except:
        pass

    app = SRTShifter(root)
    root.mainloop()


if __name__ == "__main__":
    main()