import tkinter as tk
from tkinter import ttk, messagebox
import psycopg




def get_connection():
    return psycopg.connect(
        host="192.168.135.10",
        port=5432,
        dbname="obce",
        user="student",
        password="bluemonkey3"
    )




def nacti_obce(order_by="nazev", direction="ASC", search=""):
    conn = get_connection()
    cur = conn.cursor()

    columns = {
        "nazev": "o.nazev",
        "obyvatele": "o.pocet_obyvatel",
        "vek": "o.prumerny_vek"
    }

    if order_by not in columns:
        order_by = "nazev"

    if direction not in ["ASC", "DESC"]:
        direction = "ASC"

    if search:
        cur.execute(f"""
            SELECT
                o.id_obec,
                o.nazev,
                ok.nazev,
                o.pocet_obyvatel,
                o.prumerny_vek
            FROM obce_pob o
            JOIN okresy ok
                ON o.id_okres = ok.id_okres
            WHERE LOWER(o.nazev) LIKE LOWER(%s)
            ORDER BY {columns[order_by]} {direction}
        """, (f"%{search}%",))
    else:
        cur.execute(f"""
            SELECT
                o.id_obec,
                o.nazev,
                ok.nazev,
                o.pocet_obyvatel,
                o.prumerny_vek
            FROM obce_pob o
            JOIN okresy ok
                ON o.id_okres = ok.id_okres
            ORDER BY {columns[order_by]} {direction}
        """)

    data = cur.fetchall()

    cur.close()
    conn.close()

    return data


def detail_obce(id_obec):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            o.id_obec,
            o.nazev,
            ok.nazev,
            o.pocet_obyvatel,
            o.pocet_muzi,
            o.pocet_zeny,
            o.prumerny_vek
        FROM obce_pob o
        JOIN okresy ok
            ON o.id_okres = ok.id_okres
        WHERE o.id_obec = %s
    """, (id_obec,))

    data = cur.fetchone()

    cur.close()
    conn.close()

    return data




class App:

    def __init__(self, root):
        self.root = root
        self.root.title("Evidence obcí")
        self.root.geometry("1200x700")

        self.sort_direction = {
            "nazev": "ASC",
            "obyvatele": "DESC",
            "vek": "DESC"
        }


        frame = tk.Frame(root)
        frame.pack(pady=10)

        tk.Label(frame, text="Hledat obec:").grid(row=0, column=0)

        self.search_entry = tk.Entry(frame, width=40)
        self.search_entry.grid(row=0, column=1, padx=5)

        self.search_entry.bind("<KeyRelease>", self.search)

        tk.Button(frame, text="Načíst", command=self.load).grid(row=0, column=2, padx=5)
        tk.Button(frame, text="Konec", command=root.destroy).grid(row=0, column=3, padx=5)


        self.tree = ttk.Treeview(
            root,
            columns=("id", "nazev", "okres", "obyv", "vek"),
            show="headings"
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("nazev", text="Název obce",
                          command=lambda: self.sort("nazev"))
        self.tree.heading("okres", text="Okres")
        self.tree.heading("obyv", text="Počet obyvatel",
                          command=lambda: self.sort("obyvatele"))
        self.tree.heading("vek", text="Průměrný věk",
                          command=lambda: self.sort("vek"))

        self.tree.column("id", width=80)
        self.tree.column("nazev", width=300)
        self.tree.column("okres", width=200)
        self.tree.column("obyv", width=150)
        self.tree.column("vek", width=120)

        self.tree.pack(fill="both", expand=True)

        self.tree.bind("<Double-1>", self.open_detail)

        self.load()


    def fill_table(self, data):
        self.tree.delete(*self.tree.get_children())

        for row in data:
            self.tree.insert("", tk.END, values=row)


    def load(self):
        data = nacti_obce()
        self.fill_table(data)


    def search(self, event=None):
        text = self.search_entry.get().strip()

        data = nacti_obce(search=text)
        self.fill_table(data)


    def sort(self, column):
        direction = self.sort_direction.get(column, "ASC")

        if direction == "ASC":
            direction = "DESC"
        else:
            direction = "ASC"

        self.sort_direction[column] = direction

        text = self.search_entry.get().strip()

        data = nacti_obce(
            order_by=column,
            direction=direction,
            search=text
        )

        self.fill_table(data)


    def open_detail(self, event):
        item = self.tree.selection()

        if not item:
            return

        id_obec = self.tree.item(item[0])["values"][0]

        data = detail_obce(id_obec)

        if not data:
            return

        messagebox.showinfo(
            "Detail obce",
            f"""
ID: {data[0]}
Název: {data[1]}
Okres: {data[2]}

Počet obyvatel: {data[3]}
Muži: {data[4]}
Ženy: {data[5]}
Průměrný věk: {data[6]}
"""
        )



def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()