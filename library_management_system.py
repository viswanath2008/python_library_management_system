import tkinter as tk
from tkinter import messagebox, simpledialog
import csv
import os
import datetime
# ------------------ ADMINS ------------------
ADM1 = "VISHWANATH"
# ------------------ CSV LOAD/SAVE ------------------

def ld_bks():
    bks = {}
    if os.path.exists("books.csv"):
        with open("books.csv", "r", newline='') as f:
            rd = csv.reader(f)
            rows = list(rd)
            if not rows:
                return bks
            for row in rows[1:]:
                if not row or len(row) < 6:
                    continue
                t = row[0].strip()
                if not t:
                    continue
                bks[t] = {
                    "gen": row[1].strip(),
                    "pg": int(row[2]) if row[2].strip().isdigit() else 0,
                    "avl": row[3].strip().lower() in ("true", "1", "yes"),
                    "due": row[4].strip() or None,
                    "usr": row[5].strip() or None
                }
    return bks


def sv_bks(bks):
    fn = ["Title", "Genre", "Pages", "Available", "DueDate", "BorrowedBy"]
    with open("books.csv", "w", newline='') as f:
        wt = csv.writer(f)
        wt.writerow(fn)
        for t, d in bks.items():
            wt.writerow([
                t,
                d["gen"],
                d["pg"],
                d["avl"] or "",
                d["due"] or "",
                d["usr"] or ""
            ])


def ld_us():
    us = {}
    if os.path.exists("users.csv"):
        with open("users.csv", "r", newline='') as f:
            rd = csv.reader(f)
            rows = list(rd)
            if not rows:
                return us
            for row in rows[1:]:
                if not row or len(row) < 2:
                    continue
                u = row[0].strip()
                if not u:
                    continue
                bks_list = [x.strip() for x in row[1].split(",") if x.strip()]
                us[u] = bks_list
    return us


def sv_us(us):
    with open("users.csv", "w", newline='') as f:
        wt = csv.writer(f)
        wt.writerow(["Username", "Borrowed_Books"])
        for u, bs in us.items():
            wt.writerow([u, ",".join(bs)])


# ------------------ APP CLASS ------------------

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.bks = ld_bks()
        self.us = ld_us()
        self.user = None
        self.main_menu()

    # MAIN MENU
    def main_menu(self):
        self.clear()
        tk.Label(self.root, text="Library Management System", font=("Arial", 18, "bold")).pack(pady=20)
        tk.Button(self.root, text="Register", width=20, command=self.register).pack(pady=5)
        tk.Button(self.root, text="Login", width=20, command=self.login).pack(pady=5)
        tk.Button(self.root, text="Exit", width=20, command=self.root.quit).pack(pady=5)

    # CLEAR WINDOW
    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    # REGISTER
    def register(self):
        u = simpledialog.askstring("Register", "Enter a username:")
        if not u:
            return
        u = u.strip()
        if not u:
            messagebox.showerror("Error", "Username cannot be empty.")
            return
        if u in self.us or u in (ADM1):
            messagebox.showerror("Error", "Username already exists.")
            return
        self.us[u] = []
        sv_us(self.us)
        messagebox.showinfo("Success", f"User '{u}' registered successfully!")

    # LOGIN
    def login(self):
        u = simpledialog.askstring("Login", "Enter username:")
        if not u:
            return
        u = u.strip()
        if not u:
            return
        if u not in self.us and u not in (ADM1):
            messagebox.showerror("Error", "User not found! Please register.")
            return
        self.user = u
        messagebox.showinfo("Welcome", "Logged in as " + u)
        self.user_menu()

    # LOGOUT
    def logout(self):
        self.user = None
        self.main_menu()

    # USER MENU
    def user_menu(self):
        self.clear()
        tk.Label(self.root, text="Logged in as: " + self.user, font=("Arial", 14)).pack(pady=10)
        # Admins can access all options
        tk.Button(self.root, text="Add a Book", width=25, command=self.add_book).pack(pady=3)
        tk.Button(self.root, text="Remove Book", width=25, command=self.remove_book).pack(pady=3)
        tk.Button(self.root, text="Display Available Books", width=25, command=self.show_available).pack(pady=3)
        tk.Button(self.root, text="Borrow Book", width=25, command=self.borrow_book).pack(pady=3)
        tk.Button(self.root, text="Return Book", width=25, command=self.return_book).pack(pady=3)
        tk.Button(self.root, text="Renew Book", width=25, command=self.renew_book).pack(pady=3)
        tk.Button(self.root, text="My Borrowed Books", width=25, command=self.my_books).pack(pady=3)
        tk.Button(self.root, text="Overdue Books", width=25, command=self.overdue_books).pack(pady=3)
        tk.Button(self.root, text="Recommend by Genre", width=25, command=self.recommend_by_genre).pack(pady=3)
        tk.Button(self.root, text="Search by Title", width=25, command=self.search_by_title).pack(pady=3)
        tk.Button(self.root, text="Show All Books", width=25, command=self.show_all).pack(pady=3)
        tk.Button(self.root, text="Logout", width=25, command=self.logout).pack(pady=3)

    # ------------------ TITLE SELECTION WITH PERSISTENT LIST ------------------
    def select_title(self, prompt):
        # Persistent window showing all books
        win = tk.Toplevel(self.root)
        win.title("Select a Book")
        tk.Label(win, text="Books List:", font=("Arial", 12, "bold")).pack(pady=5)

        text = tk.Text(win, width=60, height=20)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = tk.Scrollbar(win, command=text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text.config(yscrollcommand=scrollbar.set)

        for t in self.bks:
            d = self.bks[t]
            status = "Available" if d["avl"] else f"Borrowed by {d['usr']}"
            text.insert(tk.END, f"{t} | {d['gen']} | {d['pg']} pages | {status}\n")
        text.config(state=tk.DISABLED)

        t_key = simpledialog.askstring("Select Book", prompt, parent=win)
        win.destroy()
        return t_key.strip() if t_key else None

    # ------------------ FUNCTIONS ------------------

    def show_available(self):
        self.show_books([t for t, d in self.bks.items() if d["avl"]])

    def show_all(self):
        self.show_books(list(self.bks.keys()))

    def show_books(self, book_list):
        if not book_list:
            messagebox.showinfo("Books", "No books to show.")
            return
        out = ""
        for t in book_list:
            d = self.bks[t]
            status = "Available" if d["avl"] else "Borrowed by " + str(d["usr"])
            out += t + " | " + d["gen"] + " | " + str(d["pg"]) + " pages | " + status + "\n"
        messagebox.showinfo("Books", out)

    def borrow_book(self):
        t_key = self.select_title("Enter title to borrow:")
        if t_key and self.bks.get(t_key, {}).get("avl"):
            du = datetime.date.today() + datetime.timedelta(days=14)
            self.bks[t_key]["avl"] = False
            self.bks[t_key]["due"] = du.isoformat()
            self.bks[t_key]["usr"] = self.user
            if self.user not in (ADM1):
                self.us.setdefault(self.user, []).append(t_key)
            sv_bks(self.bks)
            sv_us(self.us)
            messagebox.showinfo("Success", f"Borrowed '{t_key}' due on {du.isoformat()}")
        else:
            messagebox.showerror("Error", "Book not available or not found.")

    def return_book(self):
        t_key = self.select_title("Enter title to return:")
        if t_key:
            if t_key in self.bks and not self.bks[t_key]["avl"]:
                self.bks[t_key]["avl"] = True
                self.bks[t_key]["due"] = None
                self.bks[t_key]["usr"] = None
                if self.user not in (ADM1) and t_key in self.us.get(self.user, []):
                    self.us[self.user].remove(t_key)
                sv_bks(self.bks)
                sv_us(self.us)
                messagebox.showinfo("Success", "Book returned.")
            else:
                messagebox.showerror("Error", "Book not found.")

    def renew_book(self):
        t_key = self.select_title("Enter title to renew:")
        if t_key and self.bks.get(t_key, {}).get("usr") == self.user or self.user in (ADM1):
            try:
                nd = datetime.date.fromisoformat(self.bks[t_key]["due"]) + datetime.timedelta(days=7)
                self.bks[t_key]["due"] = nd.isoformat()
                sv_bks(self.bks)
                messagebox.showinfo("Success", "Renewed. New due date: " + nd.isoformat())
            except Exception:
                messagebox.showerror("Error", "Cannot renew this book.")

    def overdue_books(self):
        od = []
        td = datetime.date.today()
        for t, d in self.bks.items():
            if d["due"] and not d["avl"]:
                try:
                    du = datetime.date.fromisoformat(d["due"])
                    if du < td:
                        od.append((t, d["usr"], d["due"]))
                except Exception:
                    pass
        if not od:
            messagebox.showinfo("Overdue Books", "No overdue books.")
        else:
            out = ""
            for t, usr, due in od:
                out += t + " | Borrowed by: " + usr + " | Due: " + due + "\n"
            messagebox.showinfo("Overdue Books", out)

    def recommend_by_genre(self):
        g = simpledialog.askstring("Genre", "Enter genre:")
        if not g:
            return
        g = g.lower()
        out = ""
        for t, d in self.bks.items():
            if d["gen"].lower() == g and d["avl"]:
                out += t + " | Pages: " + str(d["pg"]) + "\n"
        if not out:
            messagebox.showinfo("Recommendations", "No recommendations.")
        else:
            messagebox.showinfo("Recommendations", out)

    def search_by_title(self):
        t_key = self.select_title("Enter title to search:")
        if t_key:
            if t_key in self.bks:
                d = self.bks[t_key]
                st = "Available" if d["avl"] else f"Borrowed by {d['usr']} (Due {d['due']})"
                messagebox.showinfo("Search", f"{t_key} | {d['gen']} | {d['pg']} pages | {st}")
            else:
                messagebox.showinfo("Search", "Book not found.")

    def my_books(self):
        if self.user in (ADM1):
            messagebox.showinfo("My Books", "Admins do not borrow books.")
            return
        bs = self.us.get(self.user, [])
        if not bs:
            messagebox.showinfo("My Books", "You have no borrowed books.")
        else:
            out = "\n".join(bs)
            messagebox.showinfo("My Borrowed Books", out)

    def add_book(self):
        if self.user not in (ADM1):
            messagebox.showerror("Error", "Only admins can add books.")
            return
        t = simpledialog.askstring("Add Book", "Enter title:")
        if not t:
            return
        t = t.strip()
        if t in self.bks:
            messagebox.showerror("Error", "Book already exists.")
            return
        g = simpledialog.askstring("Add Book", "Enter genre:")
        p = simpledialog.askstring("Add Book", "Enter pages:")
        try:
            p = int(p) if p else 0
        except Exception:
            p = 0
        self.bks[t] = {"gen": g, "pg": p, "avl": True, "due": None, "usr": None}
        sv_bks(self.bks)
        messagebox.showinfo("Success", "Book added.")

    def remove_book(self):
        if self.user not in (ADM1):
            messagebox.showerror("Error", "Only admins can remove books.")
            return
        t_key = self.select_title("Enter title to remove:")
        if t_key:
            if t_key in self.bks:
                # Remove from all users' borrowed lists
                for u in self.us:
                    if t_key in self.us[u]:
                        self.us[u].remove(t_key)
                self.bks.pop(t_key)
                sv_bks(self.bks)
                sv_us(self.us)
                messagebox.showinfo("Success", "Book removed.")
            else:
                messagebox.showerror("Error", "Book not found.")


# ------------------ RUN APP ------------------
root = tk.Tk()
app = LibraryApp(root)
root.mainloop()
