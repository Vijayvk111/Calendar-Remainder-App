import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import calendar
from datetime import datetime, timedelta
import threading
import time
import json
import os

class CalendarReminderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📅 Vj Calendar & Remainder Application")
        self.root.geometry("1200x750")
        self.root.configure(bg="#f0f0f0")
        
        # Data storage
        self.reminders_file = "reminders.json"
        self.reminders = self.load_reminders()
        
        # Important days database
        self.important_days = self.load_important_days()
        
        # Current date
        self.current_date = datetime.now()
        self.selected_date = None
        self.editing_reminder_id = None
        
        # Create UI
        self.create_widgets()
        
        # Start reminder checker thread
        self.running = True
        self.reminder_thread = threading.Thread(target=self.check_reminders, daemon=True)
        self.reminder_thread.start()
        
        # Display current month
        self.display_calendar()
        
    def load_important_days(self):
        """Load important days/holidays"""
        return {
            # Format: "MM-DD": "Holiday Name"
            "01-01": "New Year's Day",
            "01-26": "Republic Day (India)",
            "02-14": "Valentine's Day",
            "03-08": "Women's Day",
            "03-13": "Badma Priya's Birthday",
            "03-21": "World Poetry Day",
            "04-01": "April Fool's Day",
            "04-22": "Earth Day",
            "05-01": "Labour Day",
            "05-08": "Mother's Day",
            "06-05": "World Environment Day",
            "06-16": "Father's Day",
            "06-21": "Yoga Day",
            "07-04": "Independence Day (USA)",
            "08-15": "Independence Day (India)",
            "09-05": "Teachers' Day (India)",
            "10-02": "Gandhi Jayanti",
            "10-30": "Vijay's Birthday",
            "10-31": "Halloween",
            "11-14": "Children's Day (India)",
            "12-10": "Human Rights Day",
            "12-25": "Christmas",
            "12-31": "New Year's Eve"
        }
        
    def create_widgets(self):
        # Title
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        title_frame.pack(fill="x")
        title_label = tk.Label(title_frame, text="📅 Calendar & Remainder Manager", 
                              font=("Arial", 20, "bold"), fg="white", bg="#2c3e50")
        title_label.pack(pady=15)
        
        # Main container
        main_container = tk.Frame(self.root, bg="#f0f0f0")
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left Panel - Calendar
        left_panel = tk.Frame(main_container, bg="white", relief="raised", bd=2)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Calendar controls
        control_frame = tk.Frame(left_panel, bg="white")
        control_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(control_frame, text="◀", command=self.prev_month, 
                 font=("Arial", 12, "bold"), bg="#3498db", fg="white", 
                 width=3, relief="flat").pack(side="left", padx=5)
        
        self.month_label = tk.Label(control_frame, text="", font=("Arial", 14, "bold"), bg="white")
        self.month_label.pack(side="left", expand=True)
        
        tk.Button(control_frame, text="▶", command=self.next_month, 
                 font=("Arial", 12, "bold"), bg="#3498db", fg="white", 
                 width=3, relief="flat").pack(side="right", padx=5)
        
        tk.Button(control_frame, text="Today", command=self.goto_today, 
                 font=("Arial", 10), bg="#2ecc71", fg="white", 
                 relief="flat").pack(side="right", padx=5)
        
        # Calendar grid
        self.calendar_frame = tk.Frame(left_panel, bg="white")
        self.calendar_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Legend
        legend_frame = tk.Frame(left_panel, bg="white")
        legend_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        tk.Label(legend_frame, text="🔵 Today  ", bg="white", fg="#3498db", 
                font=("Arial", 9, "bold")).pack(side="left", padx=5)
        tk.Label(legend_frame, text="🟠 Reminder  ", bg="white", fg="#f39c12", 
                font=("Arial", 9, "bold")).pack(side="left", padx=5)
        tk.Label(legend_frame, text="🌟 Holiday  ", bg="white", fg="#9b59b6", 
                font=("Arial", 9, "bold")).pack(side="left", padx=5)
        tk.Label(legend_frame, text="🔴 Both", bg="white", fg="#e74c3c", 
                font=("Arial", 9, "bold")).pack(side="left", padx=5)
        
        # Right Panel - Reminders
        right_panel = tk.Frame(main_container, bg="white", relief="raised", bd=2, width=400)
        right_panel.pack(side="right", fill="both", padx=(5, 0))
        right_panel.pack_propagate(False)
        
        # Reminder header
        reminder_header = tk.Label(right_panel, text="📝 Reminders", 
                                  font=("Arial", 14, "bold"), bg="#34495e", 
                                  fg="white", pady=10)
        reminder_header.pack(fill="x")
        
        # Add/Edit reminder section
        add_frame = tk.LabelFrame(right_panel, text="Add/Edit Reminder", 
                                 font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        add_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(add_frame, text="Date:", bg="white", font=("Arial", 9)).grid(row=0, column=0, sticky="w", pady=2)
        self.date_entry = tk.Entry(add_frame, font=("Arial", 9), width=25)
        self.date_entry.grid(row=0, column=1, pady=2)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        tk.Label(add_frame, text="Time:", bg="white", font=("Arial", 9)).grid(row=1, column=0, sticky="w", pady=2)
        self.time_entry = tk.Entry(add_frame, font=("Arial", 9), width=25)
        self.time_entry.grid(row=1, column=1, pady=2)
        self.time_entry.insert(0, "12:00")
        
        tk.Label(add_frame, text="Title:", bg="white", font=("Arial", 9)).grid(row=2, column=0, sticky="w", pady=2)
        self.title_entry = tk.Entry(add_frame, font=("Arial", 9), width=25)
        self.title_entry.grid(row=2, column=1, pady=2)
        
        tk.Label(add_frame, text="Message:", bg="white", font=("Arial", 9)).grid(row=3, column=0, sticky="w", pady=2)
        self.message_entry = scrolledtext.ScrolledText(add_frame, font=("Arial", 9), 
                                                       width=25, height=3)
        self.message_entry.grid(row=3, column=1, pady=2)
        
        # Button frame for Add/Update
        btn_container = tk.Frame(add_frame, bg="white")
        btn_container.grid(row=4, column=0, columnspan=2, pady=10)
        
        self.add_update_btn = tk.Button(btn_container, text="➕ Add Reminder", 
                                       command=self.add_or_update_reminder, 
                                       bg="#27ae60", fg="white", font=("Arial", 9, "bold"), 
                                       relief="flat", width=15)
        self.add_update_btn.pack(side="left", padx=5)
        
        self.cancel_edit_btn = tk.Button(btn_container, text="✖ Cancel Edit", 
                                         command=self.cancel_edit, 
                                         bg="#95a5a6", fg="white", font=("Arial", 9, "bold"), 
                                         relief="flat", width=15)
        self.cancel_edit_btn.pack(side="left", padx=5)
        self.cancel_edit_btn.pack_forget()  # Hide initially
        
        # Reminders list
        list_frame = tk.LabelFrame(right_panel, text="Upcoming Reminders", 
                                  font=("Arial", 10, "bold"), bg="white", padx=5, pady=5)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollable frame for reminders
        self.reminders_canvas = tk.Canvas(list_frame, bg="#ecf0f1", highlightthickness=0)
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=self.reminders_canvas.yview)
        self.reminders_scrollable_frame = tk.Frame(self.reminders_canvas, bg="#ecf0f1")
        
        self.reminders_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.reminders_canvas.configure(scrollregion=self.reminders_canvas.bbox("all"))
        )
        
        self.reminders_canvas.create_window((0, 0), window=self.reminders_scrollable_frame, anchor="nw")
        self.reminders_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.reminders_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        btn_frame = tk.Frame(right_panel, bg="white")
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(btn_frame, text="🗑️ Delete All", command=self.clear_all_reminders, 
                 bg="#e74c3c", fg="white", font=("Arial", 9), 
                 relief="flat", width=15).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="🔄 Refresh", command=self.update_reminders_display, 
                 bg="#3498db", fg="white", font=("Arial", 9), 
                 relief="flat", width=15).pack(side="right", padx=5)
    
    def display_calendar(self):
        # Clear previous calendar
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        
        # Update month label
        month_name = calendar.month_name[self.current_date.month]
        year = self.current_date.year
        self.month_label.config(text=f"{month_name} {year}")
        
        # Days of week header
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, day in enumerate(days):
            label = tk.Label(self.calendar_frame, text=day, font=("Arial", 10, "bold"), 
                           bg="#34495e", fg="white", width=10, height=2)
            label.grid(row=0, column=i, padx=1, pady=1, sticky="nsew")
        
        # Get calendar for current month
        cal = calendar.monthcalendar(year, self.current_date.month)
        
        today = datetime.now()
        
        # Display dates
        for week_num, week in enumerate(cal, start=1):
            for day_num, day in enumerate(week):
                if day == 0:
                    # Empty cell
                    frame = tk.Frame(self.calendar_frame, bg="white", width=10, height=8)
                    frame.grid(row=week_num, column=day_num, padx=1, pady=1, sticky="nsew")
                else:
                    # Date cell
                    date_obj = datetime(year, self.current_date.month, day)
                    date_str = date_obj.strftime("%m-%d")
                    
                    # Check if this date has reminders
                    has_reminder = any(r['datetime'].startswith(date_obj.strftime("%Y-%m-%d")) 
                                     for r in self.reminders)
                    
                    # Check if this date is an important day
                    is_holiday = date_str in self.important_days
                    
                    # Create frame for date cell
                    cell_frame = tk.Frame(self.calendar_frame, bg="white")
                    cell_frame.grid(row=week_num, column=day_num, padx=1, pady=1, sticky="nsew")
                    
                    # Determine background color
                    if date_obj.date() == today.date():
                        bg_color = "#3498db"
                        fg_color = "white"
                    elif has_reminder and is_holiday:
                        bg_color = "#e74c3c"  # Red for both
                        fg_color = "white"
                    elif is_holiday:
                        bg_color = "#9b59b6"  # Purple for holidays
                        fg_color = "white"
                    elif has_reminder:
                        bg_color = "#f39c12"  # Orange for reminders
                        fg_color = "white"
                    elif date_obj.date() < today.date():
                        bg_color = "#bdc3c7"
                        fg_color = "#7f8c8d"
                    else:
                        bg_color = "#ecf0f1"
                        fg_color = "black"
                    
                    btn = tk.Button(cell_frame, text=str(day), 
                                  font=("Arial", 11, "bold"), bg=bg_color, fg=fg_color,
                                  relief="flat",
                                  command=lambda d=day: self.select_date(d))
                    btn.pack(fill="both", expand=True)
                    
                    # Add holiday indicator
                    if is_holiday:
                        holiday_label = tk.Label(cell_frame, text="🌟", bg=bg_color, 
                                               font=("Arial", 8))
                        holiday_label.place(relx=0.05, rely=0.05)
                        
                        # Tooltip
                        self.create_tooltip(btn, self.important_days[date_str])
        
        # Configure grid weights
        for i in range(7):
            self.calendar_frame.columnconfigure(i, weight=1)
        for i in range(len(cal) + 1):
            self.calendar_frame.rowconfigure(i, weight=1)
    
    def create_tooltip(self, widget, text):
        """Create a tooltip for a widget"""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, background="#ffffe0", 
                           relief="solid", borderwidth=1, font=("Arial", 9))
            label.pack()
            widget.tooltip = tooltip
        
        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip
        
        widget.bind('<Enter>', on_enter)
        widget.bind('<Leave>', on_leave)
    
    def select_date(self, day):
        selected = datetime(self.current_date.year, self.current_date.month, day)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, selected.strftime("%Y-%m-%d"))
        
        date_str = selected.strftime("%m-%d")
        if date_str in self.important_days:
            messagebox.showinfo("Date Selected", 
                              f"Selected: {selected.strftime('%B %d, %Y')}\n\n🌟 {self.important_days[date_str]}")
        else:
            messagebox.showinfo("Date Selected", f"Selected: {selected.strftime('%B %d, %Y')}")
    
    def prev_month(self):
        if self.current_date.month == 1:
            self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        self.display_calendar()
    
    def next_month(self):
        if self.current_date.month == 12:
            self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        self.display_calendar()
    
    def goto_today(self):
        self.current_date = datetime.now()
        self.display_calendar()
    
    def add_or_update_reminder(self):
        date = self.date_entry.get().strip()
        time_str = self.time_entry.get().strip()
        title = self.title_entry.get().strip()
        message = self.message_entry.get("1.0", tk.END).strip()
        
        if not all([date, time_str, title, message]):
            messagebox.showwarning("Missing Information", "Please fill all fields!")
            return
        
        try:
            datetime_str = f"{date} {time_str}"
            reminder_time = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
            
            if reminder_time < datetime.now() and not self.editing_reminder_id:
                messagebox.showwarning("Invalid Time", "Reminder time must be in the future!")
                return
            
            if self.editing_reminder_id:
                # Update existing reminder
                for reminder in self.reminders:
                    if reminder['id'] == self.editing_reminder_id:
                        reminder['datetime'] = datetime_str
                        reminder['title'] = title
                        reminder['message'] = message
                        reminder['notified'] = False
                        break
                messagebox.showinfo("Success", "Reminder updated successfully!")
                self.cancel_edit()
            else:
                # Add new reminder
                reminder = {
                    "id": max([r['id'] for r in self.reminders], default=0) + 1,
                    "datetime": datetime_str,
                    "title": title,
                    "message": message,
                    "notified": False
                }
                self.reminders.append(reminder)
                messagebox.showinfo("Success", "Reminder added successfully!")
                
                # Clear entries
                self.title_entry.delete(0, tk.END)
                self.message_entry.delete("1.0", tk.END)
            
            self.save_reminders()
            self.update_reminders_display()
            self.display_calendar()
            
        except ValueError:
            messagebox.showerror("Invalid Format", 
                               "Please use correct format:\nDate: YYYY-MM-DD\nTime: HH:MM")
    
    def edit_reminder(self, reminder_id):
        """Load reminder data for editing"""
        for reminder in self.reminders:
            if reminder['id'] == reminder_id:
                # Load data into form
                datetime_obj = datetime.strptime(reminder['datetime'], "%Y-%m-%d %H:%M")
                
                self.date_entry.delete(0, tk.END)
                self.date_entry.insert(0, datetime_obj.strftime("%Y-%m-%d"))
                
                self.time_entry.delete(0, tk.END)
                self.time_entry.insert(0, datetime_obj.strftime("%H:%M"))
                
                self.title_entry.delete(0, tk.END)
                self.title_entry.insert(0, reminder['title'])
                
                self.message_entry.delete("1.0", tk.END)
                self.message_entry.insert("1.0", reminder['message'])
                
                # Update UI state
                self.editing_reminder_id = reminder_id
                self.add_update_btn.config(text="💾 Update Reminder", bg="#f39c12")
                self.cancel_edit_btn.pack(side="left", padx=5)
                break
    
    def cancel_edit(self):
        """Cancel editing mode"""
        self.editing_reminder_id = None
        self.add_update_btn.config(text="➕ Add Reminder", bg="#27ae60")
        self.cancel_edit_btn.pack_forget()
        
        # Clear form
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(0, "12:00")
        self.title_entry.delete(0, tk.END)
        self.message_entry.delete("1.0", tk.END)
    
    def delete_reminder(self, reminder_id):
        """Delete a specific reminder"""
        result = messagebox.askyesno("Confirm Delete", 
                                     "Are you sure you want to delete this reminder?")
        if result:
            self.reminders = [r for r in self.reminders if r['id'] != reminder_id]
            self.save_reminders()
            self.update_reminders_display()
            self.display_calendar()
            messagebox.showinfo("Success", "Reminder deleted successfully!")
    
    def update_reminders_display(self):
        # Clear previous reminders
        for widget in self.reminders_scrollable_frame.winfo_children():
            widget.destroy()
        
        # Sort reminders by datetime
        sorted_reminders = sorted(self.reminders, 
                                 key=lambda x: datetime.strptime(x['datetime'], "%Y-%m-%d %H:%M"))
        
        if not sorted_reminders:
            no_reminder_label = tk.Label(self.reminders_scrollable_frame, 
                                        text="No reminders set.\n\nAdd your first reminder to get started!", 
                                        bg="#ecf0f1", font=("Arial", 10), fg="#7f8c8d")
            no_reminder_label.pack(pady=50)
        else:
            for reminder in sorted_reminders:
                # Create reminder card
                card = tk.Frame(self.reminders_scrollable_frame, bg="white", 
                              relief="raised", bd=2)
                card.pack(fill="x", padx=5, pady=5)
                
                # Header with status
                header_frame = tk.Frame(card, bg="#34495e")
                header_frame.pack(fill="x")
                
                status = "✅ Notified" if reminder['notified'] else "⏰ Pending"
                status_color = "#27ae60" if reminder['notified'] else "#f39c12"
                
                tk.Label(header_frame, text=status, bg="#34495e", fg=status_color, 
                        font=("Arial", 9, "bold"), pady=5).pack(side="left", padx=10)
                
                tk.Label(header_frame, text=f"ID: {reminder['id']}", bg="#34495e", 
                        fg="white", font=("Arial", 8)).pack(side="right", padx=10)
                
                # Content
                content_frame = tk.Frame(card, bg="white", padx=10, pady=10)
                content_frame.pack(fill="both")
                
                dt = datetime.strptime(reminder['datetime'], "%Y-%m-%d %H:%M")
                
                tk.Label(content_frame, text=f"📅 {dt.strftime('%B %d, %Y')}", 
                        bg="white", fg="#3498db", font=("Arial", 9), 
                        anchor="w").pack(fill="x")
                
                tk.Label(content_frame, text=f"🕐 {dt.strftime('%I:%M %p')}", 
                        bg="white", fg="#e74c3c", font=("Arial", 9), 
                        anchor="w").pack(fill="x")
                
                tk.Label(content_frame, text=f"📌 {reminder['title']}", 
                        bg="white", fg="#27ae60", font=("Arial", 10, "bold"), 
                        anchor="w", wraplength=320).pack(fill="x", pady=(5, 2))
                
                tk.Label(content_frame, text=f"💬 {reminder['message']}", 
                        bg="white", fg="#34495e", font=("Arial", 9), 
                        anchor="w", wraplength=320, justify="left").pack(fill="x")
                
                # Action buttons
                btn_frame = tk.Frame(card, bg="white", pady=5)
                btn_frame.pack(fill="x")
                
                tk.Button(btn_frame, text="✏️ Edit", 
                         command=lambda r_id=reminder['id']: self.edit_reminder(r_id),
                         bg="#3498db", fg="white", font=("Arial", 8, "bold"), 
                         relief="flat", width=10).pack(side="left", padx=5)
                
                tk.Button(btn_frame, text="🗑️ Delete", 
                         command=lambda r_id=reminder['id']: self.delete_reminder(r_id),
                         bg="#e74c3c", fg="white", font=("Arial", 8, "bold"), 
                         relief="flat", width=10).pack(side="right", padx=5)
    
    def check_reminders(self):
        while self.running:
            current_time = datetime.now()
            
            for reminder in self.reminders:
                if not reminder['notified']:
                    reminder_time = datetime.strptime(reminder['datetime'], "%Y-%m-%d %H:%M")
                    
                    # Check if reminder time has passed
                    if current_time >= reminder_time:
                        reminder['notified'] = True
                        self.save_reminders()
                        
                        # Show notification
                        self.root.after(0, lambda r=reminder: self.show_notification(r))
            
            time.sleep(30)  # Check every 30 seconds
    
    def show_notification(self, reminder):
        notification = tk.Toplevel(self.root)
        notification.title("⏰ Reminder Alert!")
        notification.geometry("400x250")
        notification.configure(bg="#e74c3c")
        
        # Make it stay on top
        notification.attributes('-topmost', True)
        
        tk.Label(notification, text="⏰ REMINDER!", 
                font=("Arial", 18, "bold"), bg="#e74c3c", fg="white").pack(pady=20)
        
        tk.Label(notification, text=reminder['title'], 
                font=("Arial", 14, "bold"), bg="#e74c3c", fg="white").pack(pady=10)
        
        message_frame = tk.Frame(notification, bg="white", relief="solid", bd=2)
        message_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        message_label = tk.Label(message_frame, text=reminder['message'], 
                                font=("Arial", 11), bg="white", wraplength=350, justify="left")
        message_label.pack(padx=10, pady=10)
        
        tk.Button(notification, text="✓ OK", command=notification.destroy, 
                 font=("Arial", 12, "bold"), bg="white", fg="#e74c3c", 
                 width=15, relief="flat").pack(pady=10)
        
        # Update display
        self.update_reminders_display()
        self.display_calendar()
        
        # Play sound (beep)
        notification.bell()
    
    def clear_all_reminders(self):
        if not self.reminders:
            messagebox.showinfo("No Reminders", "There are no reminders to delete!")
            return
            
        if messagebox.askyesno("Confirm Delete All", 
                              "Are you sure you want to delete ALL reminders?\n\nThis action cannot be undone!"):
            self.reminders = []
            self.save_reminders()
            self.update_reminders_display()
            self.display_calendar()
            self.cancel_edit()  # Cancel any ongoing edits
            messagebox.showinfo("Success", "All reminders deleted successfully!")
    
    def load_reminders(self):
        if os.path.exists(self.reminders_file):
            try:
                with open(self.reminders_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_reminders(self):
        with open(self.reminders_file, 'w') as f:
            json.dump(self.reminders, f, indent=2)
    
    def on_closing(self):
        self.running = False
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = CalendarReminderApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()