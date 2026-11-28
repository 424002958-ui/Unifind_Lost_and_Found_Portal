import os
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import requests

API_URL = "http://127.0.0.1:8000/api"

DARK_NAVY = "#17153B"      
INDIGO_PRIMARY = "#4F46E5"  
INDIGO_HOVER = "#4338CA"
ACCENT_YELLOW = "#FACC15"   
PILL_BG = "#2D2A5E"         
PURE_WHITE = "#FFFFFF"
LIGHT_BG = "#F1F5F9"
BORDER_GRAY = "#CBD5E1"


class AdminDashboard(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("UniFind ADMIN — Campus Lost & Found Portal")
        self.geometry("960x600")
        self.configure(bg=LIGHT_BG)

        self.token = None
        self.items = []
        self.demo_mode = False

        # Load custom logo.png if added later
        self.header_logo = self.load_logo((36, 36))

        self.setup_table_style()
        self.show_login()

    def load_logo(self, size):
        logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
        if os.path.exists(logo_path):
            img = Image.open(logo_path).resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        return None

    def draw_gradient(self, canvas, width, height):
        """Draws a smooth indigo-blue gradient matching the Django login page."""
        canvas.delete("grad")
        r1, g1, b1 = 0x17, 0x15, 0x3B
        r2, g2, b2 = 0x4F, 0x46, 0xE5
        steps = 80
        for i in range(steps):
            ratio = i / steps
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            y0 = int((height / steps) * i)
            y1 = int((height / steps) * (i + 1)) + 1
            canvas.create_rectangle(0, y0, width, y1, fill=color, outline="", tags="grad")

    def draw_unifind_brand(self, parent, bg_color, show_admin_pill=True):
        """Recreates the exact UniFind icon + title + ADMIN badge from the Django UI."""
        wrap = tk.Frame(parent, bg=bg_color)

        if self.header_logo:
            tk.Label(wrap, image=self.header_logo, bg=bg_color).pack(side="left", padx=(0, 8))
        else:
            icon_box = tk.Label(
                wrap, text="🔍", bg=INDIGO_PRIMARY, fg=PURE_WHITE,
                font=("Segoe UI Emoji", 12), width=3, pady=2
            )
            icon_box.pack(side="left", padx=(0, 8))

        tk.Label(
            wrap, text="Uni", font=("Segoe UI", 16, "bold"),
            fg=PURE_WHITE, bg=bg_color
        ).pack(side="left")
        tk.Label(
            wrap, text="Find", font=("Segoe UI", 16, "bold"),
            fg=ACCENT_YELLOW, bg=bg_color
        ).pack(side="left")

        if show_admin_pill:
            tk.Label(
                wrap, text="  ADMIN  ", font=("Segoe UI", 7, "bold"),
                fg="#E2E8F0", bg=PILL_BG, pady=2
            ).pack(side="left", padx=(8, 0))

        return wrap

    def setup_table_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=PURE_WHITE,
            foreground="#1E293B",
            rowheight=30,
            fieldbackground=PURE_WHITE,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=DARK_NAVY,
            foreground=ACCENT_YELLOW,
            relief="flat",
            padding=(8, 7),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Treeview",
            background=[("selected", "#E0E7FF")],
            foreground=[("selected", DARK_NAVY)],
        )

    # 1. LOGIN SCREEN
    def show_login(self):
        self.clear_screen()

        bg_canvas = tk.Canvas(self, highlightthickness=0)
        bg_canvas.pack(fill="both", expand=True)
        bg_canvas.bind("<Configure>", lambda e: self.draw_gradient(bg_canvas, e.width, e.height))

        card = tk.Frame(bg_canvas, bg=PURE_WHITE)
        card.place(relx=0.5, rely=0.5, anchor="center", width=380)

        card_top = tk.Frame(card, bg=DARK_NAVY, pady=16)
        card_top.pack(fill="x")
        brand = self.draw_unifind_brand(card_top, DARK_NAVY, show_admin_pill=True)
        brand.pack()

        tk.Frame(card, bg=ACCENT_YELLOW, height=3).pack(fill="x")

        body = tk.Frame(card, bg=PURE_WHITE, padx=32, pady=24)
        body.pack(fill="both", expand=True)

        tk.Label(
            body, text="Username:", font=("Segoe UI", 9, "bold"),
            fg="#334155", bg=PURE_WHITE
        ).pack(anchor="w")
        self.user_entry = tk.Entry(
            body, font=("Segoe UI", 10), relief="solid", bd=1,
            highlightthickness=1, highlightcolor=INDIGO_PRIMARY
        )
        self.user_entry.insert(0, "admin")
        self.user_entry.pack(fill="x", pady=(4, 14), ipady=6)

        tk.Label(
            body, text="Password:", font=("Segoe UI", 9, "bold"),
            fg="#334155", bg=PURE_WHITE
        ).pack(anchor="w")
        self.pass_entry = tk.Entry(
            body, show="*", font=("Segoe UI", 10), relief="solid", bd=1,
            bg="#F8FAFC", highlightthickness=1, highlightcolor=INDIGO_PRIMARY
        )
        self.pass_entry.pack(fill="x", pady=(4, 20), ipady=6)

        tk.Button(
            body,
            text="Log in",
            bg=INDIGO_PRIMARY,
            fg=PURE_WHITE,
            activebackground=INDIGO_HOVER,
            activeforeground=PURE_WHITE,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self.login,
        ).pack(fill="x", pady=(0, 8))

        tk.Button(
            body,
            text="Preview Offline Mode",
            bg="#EEF2FF",
            fg=INDIGO_PRIMARY,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            pady=5,
            cursor="hand2",
            command=self.start_demo,
        ).pack(fill="x")

    def login(self):
        try:
            res = requests.post(
                f"{API_URL}/admin/login/",
                json={
                    "username": self.user_entry.get(),
                    "password": self.pass_entry.get(),
                },
                timeout=4,
            )
            if res.status_code == 200:
                self.token = res.json().get("token")
                self.demo_mode = False
                self.show_dashboard()
            else:
                messagebox.showerror("Login Failed", "Invalid admin username or password.")
        except Exception as e:
            messagebox.showerror("Server Error", f"Cannot connect to Django server:\n{e}")

    def start_demo(self):
        self.demo_mode = True
        self.items = [
            {
                "id": 1,
                "type": "Found",
                "title": "Black Hydro Flask",
                "location": "Library 2F",
                "status": "Pending",
                "description": "32oz matte black bottle with a small yellow sticker near the base.",
                "contact": "student1@school.edu.ph",
            },
            {
                "id": 2,
                "type": "Lost",
                "title": "Casio Scientific Calculator",
                "location": "Room 304",
                "status": "Approved",
                "description": "fx-991ES PLUS with initials 'J.M.' written at the back.",
                "contact": "0917-555-0142",
            },
            {
                "id": 3,
                "type": "Found",
                "title": "Student ID Lanyard",
                "location": "Main Canteen",
                "status": "Claimed",
                "description": "Blue school lanyard found on table near entrance.",
                "contact": "Guard Desk / OSA",
            },
            {
                "id": 4,
                "type": "Lost",
                "title": "Blue Folding Umbrella",
                "location": "Gymnasium",
                "status": "Pending",
                "description": "Navy blue automatic umbrella left near bleachers.",
                "contact": "student4@school.edu.ph",
            },
        ]
        self.show_dashboard()

    # 2. MAIN DASHBOARD
    def show_dashboard(self):
        self.clear_screen()

        top = tk.Frame(self, bg=DARK_NAVY, pady=12)
        top.pack(fill="x")
        tk.Frame(self, bg=ACCENT_YELLOW, height=3).pack(fill="x")

        brand = self.draw_unifind_brand(top, DARK_NAVY, show_admin_pill=True)
        brand.pack(side="left", padx=(20, 12))

        tk.Label(
            top,
            text="|   Campus Lost & Found Moderation",
            fg="#94A3B8",
            bg=DARK_NAVY,
            font=("Segoe UI", 10),
        ).pack(side="left")

        tk.Button(
            top,
            text="Logout",
            bg=INDIGO_PRIMARY,
            fg=PURE_WHITE,
            activebackground=INDIGO_HOVER,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=14,
            pady=4,
            cursor="hand2",
            command=self.show_login,
        ).pack(side="right", padx=20)

        # Summary Stat Cards Row
        stats_row = tk.Frame(self, bg=LIGHT_BG)
        stats_row.pack(fill="x", padx=18, pady=(14, 6))

        self.stat_total = self.create_stat_card(stats_row, "TOTAL REPORTS", "0", INDIGO_PRIMARY)
        self.stat_pending = self.create_stat_card(stats_row, "PENDING REVIEW", "0", "#D97706")
        self.stat_approved = self.create_stat_card(stats_row, "APPROVED POSTS", "0", "#16A34A")
        self.stat_claimed = self.create_stat_card(stats_row, "CLAIMED ITEMS", "0", DARK_NAVY)

        # Filter & Sync Bar
        bar = tk.Frame(
            self, bg=PURE_WHITE, padx=14, pady=8,
            highlightbackground=BORDER_GRAY, highlightthickness=1
        )
        bar.pack(fill="x", padx=18, pady=(6, 8))

        tk.Label(
            bar, text="Filter by Status:", font=("Segoe UI", 9, "bold"),
            fg=DARK_NAVY, bg=PURE_WHITE
        ).pack(side="left")

        self.filter_box = ttk.Combobox(
            bar,
            values=["All", "Pending", "Approved", "Claimed", "Rejected"],
            state="readonly",
            width=15,
            font=("Segoe UI", 9),
        )
        self.filter_box.set("All")
        self.filter_box.pack(side="left", padx=8)
        self.filter_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

        tk.Label(
            bar,
            text="Tip: Double-click any row to view full item details",
            font=("Segoe UI", 8, "italic"),
            fg="#64748B",
            bg=PURE_WHITE,
        ).pack(side="left", padx=14)

        tk.Button(
            bar,
            text="↻ Refresh Sync",
            bg=INDIGO_PRIMARY,
            fg=PURE_WHITE,
            activebackground=INDIGO_HOVER,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=14,
            pady=3,
            cursor="hand2",
            command=self.load_items,
        ).pack(side="right")

        # Styled Items Table Container
        table_wrap = tk.Frame(
            self, bg=PURE_WHITE,
            highlightbackground=BORDER_GRAY, highlightthickness=1
        )
        table_wrap.pack(fill="both", expand=True, padx=18, pady=2)

        cols = ("id", "type", "title", "location", "status")
        self.tree = ttk.Treeview(table_wrap, columns=cols, show="headings", height=11)
        headers = {"id": "ID", "type": "CATEGORY", "title": "ITEM NAME", "location": "LOCATION", "status": "STATUS"}
        for col in cols:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=170)
        self.tree.column("id", width=65, anchor="center")
        self.tree.column("type", width=110, anchor="center")
        self.tree.column("status", width=120, anchor="center")

        self.tree.tag_configure("odd", background="#F8FAFC")
        self.tree.tag_configure("even", background=PURE_WHITE)
        self.tree.bind("<Double-1>", self.view_item_details)
        self.tree.pack(fill="both", expand=True)

        # Action Buttons Bar
        actions = tk.Frame(self, bg=LIGHT_BG, pady=12)
        actions.pack(fill="x", padx=18)

        tk.Button(
            actions, text="✓ Approve Post", bg="#16A34A", fg=PURE_WHITE,
            font=("Segoe UI", 9, "bold"), relief="flat", width=16, pady=6, cursor="hand2",
            command=lambda: self.change_status("Approved")
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            actions, text="★ Mark as Claimed", bg=INDIGO_PRIMARY, fg=PURE_WHITE,
            font=("Segoe UI", 9, "bold"), relief="flat", width=18, pady=6, cursor="hand2",
            command=lambda: self.change_status("Claimed")
        ).pack(side="left", padx=8)

        tk.Button(
            actions, text="✕ Reject Post", bg="#D97706", fg=PURE_WHITE,
            font=("Segoe UI", 9, "bold"), relief="flat", width=15, pady=6, cursor="hand2",
            command=lambda: self.change_status("Rejected")
        ).pack(side="left", padx=8)

        tk.Button(
            actions, text="Delete Post", bg="#DC2626", fg=PURE_WHITE,
            font=("Segoe UI", 9, "bold"), relief="flat", width=14, pady=6, cursor="hand2",
            command=self.delete_item
        ).pack(side="right")

        self.load_items()

    def create_stat_card(self, parent, title, value, accent_color):
        card = tk.Frame(
            parent, bg=PURE_WHITE,
            highlightbackground=BORDER_GRAY, highlightthickness=1
        )
        card.pack(side="left", fill="x", expand=True, padx=4)
        tk.Frame(card, bg=accent_color, height=4).pack(fill="x")
        tk.Label(
            card, text=title, font=("Segoe UI", 8, "bold"),
            fg="#64748B", bg=PURE_WHITE
        ).pack(anchor="w", padx=12, pady=(8, 0))
        val_label = tk.Label(
            card, text=value, font=("Segoe UI", 16, "bold"),
            fg=DARK_NAVY, bg=PURE_WHITE
        )
        val_label.pack(anchor="w", padx=12, pady=(0, 8))
        return val_label

    # 3. ITEM DETAILS POPUP (DOUBLE-CLICK)
    def view_item_details(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return

        item_id = int(selected[0])
        item = next((i for i in self.items if i["id"] == item_id), None)
        if not item:
            return

        popup = tk.Toplevel(self)
        popup.title(f"Item #{item['id']} Details")
        popup.geometry("420x320")
        popup.configure(bg=PURE_WHITE)
        popup.transient(self)
        popup.grab_set()

        header = tk.Frame(popup, bg=DARK_NAVY, pady=10, padx=16)
        header.pack(fill="x")
        tk.Label(
            header, text=f"{item['type'].upper()} ITEM  •  #{item['id']}",
            font=("Segoe UI", 10, "bold"), fg=ACCENT_YELLOW, bg=DARK_NAVY
        ).pack(anchor="w")
        tk.Frame(popup, bg=ACCENT_YELLOW, height=3).pack(fill="x")

        body = tk.Frame(popup, bg=PURE_WHITE, padx=20, pady=16)
        body.pack(fill="both", expand=True)

        details = [
            ("Item Name:", item.get("title", "N/A")),
            ("Location:", item.get("location", "N/A")),
            ("Status:", item.get("status", "N/A")),
            ("Contact Info:", item.get("contact", "Not provided")),
            ("Description:", item.get("description", "No additional description provided.")),
        ]
        for label, val in details:
            tk.Label(
                body, text=label, font=("Segoe UI", 9, "bold"),
                fg=DARK_NAVY, bg=PURE_WHITE
            ).pack(anchor="w")
            tk.Label(
                body, text=val, font=("Segoe UI", 9),
                fg="#334155", bg=PURE_WHITE, wraplength=370, justify="left"
            ).pack(anchor="w", pady=(0, 8))

        tk.Button(
            popup, text="Close", bg=INDIGO_PRIMARY, fg=PURE_WHITE,
            font=("Segoe UI", 9, "bold"), relief="flat", padx=18, pady=5,
            cursor="hand2", command=popup.destroy
        ).pack(pady=(0, 14))

    # 4. API FUNCTIONS (GET, PATCH, DELETE)
    def load_items(self):
        if not self.demo_mode:
            try:
                res = requests.get(
                    f"{API_URL}/items/",
                    headers={"Authorization": f"Token {self.token}"},
                    timeout=4,
                )
                res.raise_for_status()
                self.items = res.json()
            except Exception as e:
                messagebox.showerror("Sync Error", f"Failed to load items:\n{e}")
        self.refresh_table()

    def refresh_table(self):
        self.stat_total.config(text=str(len(self.items)))
        self.stat_pending.config(text=str(sum(1 for i in self.items if i["status"] == "Pending")))
        self.stat_approved.config(text=str(sum(1 for i in self.items if i["status"] == "Approved")))
        self.stat_claimed.config(text=str(sum(1 for i in self.items if i["status"] == "Claimed")))

        for row in self.tree.get_children():
            self.tree.delete(row)

        selected_status = self.filter_box.get()
        idx = 0
        for item in self.items:
            if selected_status != "All" and item["status"] != selected_status:
                continue
            tag = "odd" if idx % 2 else "even"
            self.tree.insert(
                "", "end", iid=item["id"], tags=(tag,),
                values=(item["id"], item["type"], item["title"], item["location"], item["status"])
            )
            idx += 1

    def change_status(self, new_status):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select Item", "Please click a row in the table first.")
            return

        item_id = int(selected[0])
        if self.demo_mode:
            for item in self.items:
                if item["id"] == item_id:
                    item["status"] = new_status
            self.refresh_table()
        else:
            try:
                res = requests.patch(
                    f"{API_URL}/items/{item_id}/",
                    json={"status": new_status},
                    headers={"Authorization": f"Token {self.token}"},
                    timeout=4,
                )
                res.raise_for_status()
                self.load_items()
            except Exception as e:
                messagebox.showerror("Update Error", f"Could not update status:\n{e}")

    def delete_item(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select Item", "Please click a row in the table first.")
            return

        item_id = int(selected[0])
        if messagebox.askyesno("Confirm", "Delete this post permanently?"):
            if self.demo_mode:
                self.items = [i for i in self.items if i["id"] != item_id]
                self.refresh_table()
            else:
                try:
                    res = requests.delete(
                        f"{API_URL}/items/{item_id}/",
                        headers={"Authorization": f"Token {self.token}"},
                        timeout=4,
                    )
                    res.raise_for_status()
                    self.load_items()
                except Exception as e:
                    messagebox.showerror("Delete Error", f"Could not delete item:\n{e}")

    def clear_screen(self):
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    app = AdminDashboard()
    app.mainloop()