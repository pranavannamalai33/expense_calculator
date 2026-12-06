"""
Expense Calculator - modern dark UI built with CustomTkinter.

Setup:   pip install customtkinter
Run:     python expense_calculator.py
"""

import csv
import json
import os
from datetime import date
from tkinter import ttk, messagebox, filedialog

import customtkinter as ctk

# ---------- Settings ----------
CURRENCY = "₹"  # change to "$", "€", "£" ... if you like
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.json")

CATEGORIES = {
    "Food": "#f59e0b",
    "Transport": "#3b82f6",
    "Shopping": "#ec4899",
    "Bills": "#ef4444",
    "Health": "#10b981",
    "Entertainment": "#8b5cf6",
    "Other": "#94a3b8",
}

BG = "#0f172a"
CARD = "#1e293b"
ACCENT = "#6366f1"
ACCENT_HOVER = "#4f46e5"
TEXT_MUTED = "#94a3b8"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def money(value: float) -> str:
    return f"{CURRENCY}{value:,.2f}"


class ExpenseApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Expense Calculator")
        self.geometry("1100x680")
        self.minsize(980, 600)
        self.configure(fg_color=BG)

        self.expenses = self.load_data()

        self.build_header()
        self.build_body()
        self.style_table()
        self.refresh()

    # ---------- Data ----------
    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return []
        return []

    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.expenses, f, indent=2)
        except OSError as err:
            messagebox.showerror("Save failed", str(err))

    # ---------- UI ----------
    def build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 8))

        ctk.CTkLabel(
            header, text="💸  Expense Calculator",
            font=ctk.CTkFont(size=26, weight="bold"),
        ).pack(side="left")

        # Stat cards
        stats = ctk.CTkFrame(header, fg_color="transparent")
        stats.pack(side="right")
        self.total_label = self.make_stat(stats, "TOTAL SPENT")
        self.count_label = self.make_stat(stats, "TRANSACTIONS")
        self.avg_label = self.make_stat(stats, "AVERAGE")

    def make_stat(self, parent, title):
        card = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=14)
        card.pack(side="left", padx=6)
        ctk.CTkLabel(
            card, text=title, font=ctk.CTkFont(size=10, weight="bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16, pady=(10, 0))
        value = ctk.CTkLabel(card, text="0", font=ctk.CTkFont(size=20, weight="bold"))
        value.pack(anchor="w", padx=16, pady=(0, 10))
        return value

    def build_body(self):
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=(8, 20))
        body.grid_columnconfigure(0, weight=0)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # ----- Left column -----
        left = ctk.CTkFrame(body, fg_color="transparent", width=320)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 16))
        left.grid_propagate(False)

        form = ctk.CTkFrame(left, fg_color=CARD, corner_radius=16)
        form.pack(fill="x")

        ctk.CTkLabel(
            form, text="Add expense", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(18, 8))

        self.desc_entry = self.field(form, "Description", "e.g. Groceries")
        self.amount_entry = self.field(form, "Amount", "0.00")
        self.date_entry = self.field(form, "Date (YYYY-MM-DD)", "")
        self.date_entry.insert(0, date.today().isoformat())

        ctk.CTkLabel(
            form, text="Category", font=ctk.CTkFont(size=12), text_color=TEXT_MUTED
        ).pack(anchor="w", padx=20, pady=(8, 2))
        self.category_menu = ctk.CTkOptionMenu(
            form, values=list(CATEGORIES.keys()), height=36,
            fg_color="#0f172a", button_color=ACCENT, button_hover_color=ACCENT_HOVER,
        )
        self.category_menu.pack(fill="x", padx=20)

        ctk.CTkButton(
            form, text="＋  Add Expense", height=42, corner_radius=10,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            font=ctk.CTkFont(size=14, weight="bold"), command=self.add_expense,
        ).pack(fill="x", padx=20, pady=(18, 20))

        self.bind("<Return>", lambda _e: self.add_expense())

        # Category breakdown
        breakdown_card = ctk.CTkFrame(left, fg_color=CARD, corner_radius=16)
        breakdown_card.pack(fill="both", expand=True, pady=(16, 0))
        ctk.CTkLabel(
            breakdown_card, text="By category", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(16, 6))
        self.breakdown = ctk.CTkScrollableFrame(breakdown_card, fg_color="transparent")
        self.breakdown.pack(fill="both", expand=True, padx=8, pady=(0, 10))

        # ----- Right column -----
        right = ctk.CTkFrame(body, fg_color=CARD, corner_radius=16)
        right.grid(row=0, column=1, sticky="nsew")

        top = ctk.CTkFrame(right, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(
            top, text="Recent expenses", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            top, text="Export CSV", width=100, height=32, fg_color="#334155",
            hover_color="#475569", command=self.export_csv,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            top, text="Clear all", width=90, height=32, fg_color="#7f1d1d",
            hover_color="#991b1b", command=self.clear_all,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            top, text="Delete selected", width=130, height=32, fg_color="#b91c1c",
            hover_color="#dc2626", command=self.delete_selected,
        ).pack(side="right")

        table_wrap = ctk.CTkFrame(right, fg_color="transparent")
        table_wrap.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        cols = ("date", "description", "category", "amount")
        self.tree = ttk.Treeview(
            table_wrap, columns=cols, show="headings", style="Dark.Treeview",
            selectmode="extended",
        )
        for col, text, width, anchor in [
            ("date", "Date", 110, "w"),
            ("description", "Description", 240, "w"),
            ("category", "Category", 130, "w"),
            ("amount", "Amount", 120, "e"),
        ]:
            self.tree.heading(col, text=text, anchor=anchor)
            self.tree.column(col, width=width, anchor=anchor)

        scroll = ctk.CTkScrollbar(table_wrap, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Colour-coded category tags
        for name, color in CATEGORIES.items():
            self.tree.tag_configure(name, foreground=color)

    def field(self, parent, label, placeholder):
        ctk.CTkLabel(
            parent, text=label, font=ctk.CTkFont(size=12), text_color=TEXT_MUTED
        ).pack(anchor="w", padx=20, pady=(8, 2))
        entry = ctk.CTkEntry(
            parent, placeholder_text=placeholder, height=36,
            fg_color="#0f172a", border_color="#334155",
        )
        entry.pack(fill="x", padx=20)
        return entry

    def style_table(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Dark.Treeview", background=CARD, fieldbackground=CARD,
            foreground="#e2e8f0", rowheight=36, borderwidth=0,
            font=("Segoe UI", 11),
        )
        style.configure(
            "Dark.Treeview.Heading", background="#0f172a", foreground=TEXT_MUTED,
            relief="flat", font=("Segoe UI", 10, "bold"), padding=8,
        )
        style.map(
            "Dark.Treeview", background=[("selected", ACCENT)],
            foreground=[("selected", "white")],
        )
        style.map("Dark.Treeview.Heading", background=[("active", "#0f172a")])

    # ---------- Actions ----------
    def add_expense(self):
        desc = self.desc_entry.get().strip()
        amount_text = self.amount_entry.get().strip().replace(",", "")
        date_text = self.date_entry.get().strip()

        if not desc:
            return messagebox.showwarning("Missing info", "Please enter a description.")
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            return messagebox.showwarning("Invalid amount", "Enter a number greater than 0.")
        try:
            date.fromisoformat(date_text)
        except ValueError:
            return messagebox.showwarning("Invalid date", "Use the format YYYY-MM-DD.")

        self.expenses.append({
            "date": date_text,
            "description": desc,
            "category": self.category_menu.get(),
            "amount": round(amount, 2),
        })
        self.save_data()
        self.desc_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        self.desc_entry.focus()
        self.refresh()

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            return messagebox.showinfo("Nothing selected", "Select one or more rows first.")
        to_remove = {int(iid) for iid in selected}
        self.expenses = [e for i, e in enumerate(self.expenses) if i not in to_remove]
        self.save_data()
        self.refresh()

    def clear_all(self):
        if self.expenses and messagebox.askyesno("Clear all", "Delete ALL expenses?"):
            self.expenses = []
            self.save_data()
            self.refresh()

    def export_csv(self):
        if not self.expenses:
            return messagebox.showinfo("Nothing to export", "Add some expenses first.")
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            initialfile="expenses.csv",
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["date", "description", "category", "amount"])
            writer.writeheader()
            writer.writerows(self.expenses)
        messagebox.showinfo("Exported", f"Saved to {path}")

    # ---------- Refresh ----------
    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        ordered = sorted(enumerate(self.expenses), key=lambda p: p[1]["date"], reverse=True)
        for idx, e in ordered:
            self.tree.insert(
                "", "end", iid=str(idx),
                values=(e["date"], e["description"], e["category"], money(e["amount"])),
                tags=(e["category"],),
            )

        total = sum(e["amount"] for e in self.expenses)
        count = len(self.expenses)
        self.total_label.configure(text=money(total))
        self.count_label.configure(text=str(count))
        self.avg_label.configure(text=money(total / count if count else 0))
        self.refresh_breakdown(total)

    def refresh_breakdown(self, total):
        for child in self.breakdown.winfo_children():
            child.destroy()

        sums = {}
        for e in self.expenses:
            sums[e["category"]] = sums.get(e["category"], 0) + e["amount"]

        if not sums:
            ctk.CTkLabel(
                self.breakdown, text="No expenses yet", text_color=TEXT_MUTED
            ).pack(pady=20)
            return

        for cat, amt in sorted(sums.items(), key=lambda kv: kv[1], reverse=True):
            color = CATEGORIES.get(cat, "#94a3b8")
            row = ctk.CTkFrame(self.breakdown, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=6)

            line = ctk.CTkFrame(row, fg_color="transparent")
            line.pack(fill="x")
            ctk.CTkLabel(line, text=cat, text_color=color,
                         font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
            ctk.CTkLabel(line, text=money(amt), font=ctk.CTkFont(size=13)).pack(side="right")

            bar = ctk.CTkProgressBar(row, height=8, progress_color=color, fg_color="#0f172a")
            bar.pack(fill="x", pady=(4, 0))
            bar.set(amt / total if total else 0)


if __name__ == "__main__":
    ExpenseApp().mainloop()
