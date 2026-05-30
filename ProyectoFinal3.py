import sqlite3
import sys
 
# ── Base de datos ─────────────────────────────────────────────────────────────
con = sqlite3.connect("tienda.db")
c   = con.cursor()
 
def base():
    c.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            producto  TEXT,
            categoria TEXT,
            stock     NUMERIC,
            precio    NUMERIC
        )
    """)
    con.commit()
 
def db_insertar(producto, categoria, stock, precio):
    c.execute(
        "INSERT INTO productos (producto,categoria,stock,precio) VALUES (?,?,?,?)",
        (producto, categoria, stock, precio)
    )
    con.commit()
 
def db_leer():
    c.execute("SELECT * FROM productos")
    return c.fetchall()
 
def db_actualizar(id_, producto, categoria, stock, precio):
    c.execute(
        "UPDATE productos SET producto=?,categoria=?,stock=?,precio=? WHERE id=?",
        (producto, categoria, stock, precio, id_)
    )
    con.commit()
 
def db_eliminar(id_):
    c.execute("DELETE FROM productos WHERE id=?", (id_,))
    con.commit()
 
 
# ══════════════════════════════════════════════════════════════════════════════
# MODO TERMINAL
# ══════════════════════════════════════════════════════════════════════════════
 
def limpiar_pantalla():
    import os
    os.system("cls" if os.name == "nt" else "clear")
 
def pausar():
    input("\n  Presiona Enter para continuar...")
 
def encabezado():
    print("\n" + "═" * 50)
    print("INVENTARIO DE TIENDA")
    print("═" * 50)
 
def ver_tabla_terminal():
    filas = db_leer()
    encabezado()
    if not filas:
        print("\n  No hay productos registrados.\n")
        return
    print(f"\n  {'ID':<5} {'Producto':<20} {'Categoría':<15} {'Stock':<8} {'Precio'}")
    print("  " + "─" * 58)
    for f in filas:
        stock = f[3]
        if stock <= 0:
            estado = "❌"
        elif stock < 5:
            estado = "⚠️ "
        else:
            estado = "✅"
        print(f"  {f[0]:<5} {f[1]:<20} {f[2]:<15} {estado}{str(stock):<6} ${float(f[4]):,.2f}")
    print("  " + "─" * 58)
    total = len(filas)
    low   = sum(1 for f in filas if 0 < f[3] < 5)
    empty = sum(1 for f in filas if f[3] <= 0)
    print(f"\n  Total: {total}  |  Stock bajo: {low}  |  Sin stock: {empty}\n")
 
def input_numero(prompt, tipo=float):
    while True:
        val = input(prompt).strip()
        try:
            return tipo(val)
        except ValueError:
            print("  ⚠  Ingresa un número válido.")
 
def agregar_terminal():
    encabezado()
    print("  [ AGREGAR PRODUCTO ]\n")
    producto  = input("  Producto:  ").strip()
    categoria = input("  Categoría: ").strip()
    if not producto or not categoria:
        print("  ⚠  El producto y categoría no pueden estar vacíos.")
        pausar(); return
    stock  = input_numero("  Stock:    ", int)
    precio = input_numero("  Precio:   ", float)
    db_insertar(producto, categoria, stock, precio)
    print(f"\n  ✅  '{producto}' agregado correctamente.")
    pausar()
 
def actualizar_terminal():
    ver_tabla_terminal()
    print("  [ ACTUALIZAR PRODUCTO ]\n")
    filas = db_leer()
    if not filas:
        pausar(); return
    id_ = input_numero("  ID a actualizar: ", int)
    if not any(f[0] == id_ for f in filas):
        print("  ⚠  ID no encontrado.")
        pausar(); return
    print()
    producto  = input("  Nuevo producto:  ").strip()
    categoria = input("  Nueva categoría: ").strip()
    if not producto or not categoria:
        print("  ⚠  Los campos no pueden estar vacíos.")
        pausar(); return
    stock  = input_numero("  Nuevo stock:    ", int)
    precio = input_numero("  Nuevo precio:   ", float)
    db_actualizar(id_, producto, categoria, stock, precio)
    print(f"\n  ✅  ID {id_} actualizado correctamente.")
    pausar()
 
def eliminar_terminal():
    ver_tabla_terminal()
    print("  [ ELIMINAR PRODUCTO ]\n")
    filas = db_leer()
    if not filas:
        pausar(); return
    id_ = input_numero("  ID a eliminar: ", int)
    if not any(f[0] == id_ for f in filas):
        print("  ⚠  ID no encontrado.")
        pausar(); return
    confirmar = input(f"  ¿Confirmar eliminación del ID {id_}? (s/n): ").strip().lower()
    if confirmar == "s":
        db_eliminar(id_)
        print(f"\n  ✅  ID {id_} eliminado.")
    else:
        print("  Operación cancelada.")
    pausar()
 
def buscar_terminal():
    encabezado()
    print("  [ BUSCAR PRODUCTO ]\n")
    q = input("  Buscar: ").strip().lower()
    filas = [f for f in db_leer() if q in f[1].lower() or q in f[2].lower()]
    if not filas:
        print("\n  Sin resultados.\n")
    else:
        print(f"\n  {'ID':<5} {'Producto':<20} {'Categoría':<15} {'Stock':<8} {'Precio'}")
        print("  " + "─" * 58)
        for f in filas:
            print(f"  {f[0]:<5} {f[1]:<20} {f[2]:<15} {f[3]:<8} ${float(f[4]):,.2f}")
        print()
    pausar()
 
def modo_terminal():
    while True:
        limpiar_pantalla()
        encabezado()
        print("""
  1.  Ver todos los productos
  2.  Agregar producto
  3.  Actualizar producto
  4.  Eliminar producto
  5.  Buscar producto
  0.  Salir
""")
        opcion = input("  Elige una opción: ").strip()
        limpiar_pantalla()
        if   opcion == "1": ver_tabla_terminal(); pausar()
        elif opcion == "2": agregar_terminal()
        elif opcion == "3": actualizar_terminal()
        elif opcion == "4": eliminar_terminal()
        elif opcion == "5": buscar_terminal()
        elif opcion == "0":
            print("\n  Hasta luego 👋\n"); break
        else:
            print("  ⚠  Opción inválida."); pausar()
 
 
# ══════════════════════════════════════════════════════════════════════════════
# MODO GUI (customtkinter)
# ══════════════════════════════════════════════════════════════════════════════
 
def modo_gui():
    try:
        import customtkinter as ctk
        from tkinter import ttk, messagebox
    except ImportError:
        print("\n  ⚠  customtkinter no está instalado.")
        print("  Instálalo con:  pip install customtkinter\n")
        sys.exit(1)
 
    VERDE       = "#1D9E75"
    VERDE_HOVER = "#0F6E56"
    ROJO        = "#A32D2D"
    ROJO_BG     = "#FCEBEB"
    FONDO       = "#F5F5F3"
    PANEL       = "#FFFFFF"
    BORDE       = "#E0E0E0"
    TEXTO       = "#1A1A1A"
    TEXTO_GRIS  = "#888888"
 
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("green")
 
    class App(ctk.CTk):
        def __init__(self):
            super().__init__()
            self.title("Inventario de Tienda")
            self.geometry("980x600")
            self.resizable(True, True)
            self.configure(fg_color=FONDO)
            self.sel_id = None
            self._construir_ui()
            self.cargar_tabla()
 
        def _construir_ui(self):
            self.grid_columnconfigure(0, weight=0)
            self.grid_columnconfigure(1, weight=1)
            self.grid_rowconfigure(2, weight=1)
            self._header()
            self._stats()
            self._panel_form()
            self._panel_tabla()
 
        def _header(self):
            frm = ctk.CTkFrame(self, fg_color=FONDO, corner_radius=0)
            frm.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(20, 0))
            icono = ctk.CTkLabel(frm, text="📦", width=42, height=42,
                                 fg_color=VERDE, corner_radius=10,
                                 font=ctk.CTkFont(size=20), text_color="white")
            icono.pack(side="left", padx=(0, 12))
            info = ctk.CTkFrame(frm, fg_color=FONDO)
            info.pack(side="left")
            ctk.CTkLabel(info, text="Inventario", font=ctk.CTkFont(size=18, weight="bold"),
                         text_color=TEXTO).pack(anchor="w")
            ctk.CTkLabel(info, text="Gestión de productos", font=ctk.CTkFont(size=12),
                         text_color=TEXTO_GRIS).pack(anchor="w")
            sep = ctk.CTkFrame(self, height=1, fg_color=BORDE)
            sep.grid(row=0, column=0, columnspan=2, sticky="sew", padx=24, pady=(60, 0))
 
        def _stats(self):
            frm = ctk.CTkFrame(self, fg_color=FONDO)
            frm.grid(row=1, column=0, columnspan=2, sticky="new", padx=24, pady=(14, 0))
            self.stat_total = self._stat_card(frm, "Productos",  "0")
            self.stat_low   = self._stat_card(frm, "Stock bajo", "0")
            self.stat_empty = self._stat_card(frm, "Sin stock",  "0")
 
        def _stat_card(self, parent, label, valor):
            card = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=10,
                                border_width=1, border_color=BORDE)
            card.pack(side="left", padx=(0, 10), ipadx=16, ipady=10)
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=12),
                         text_color=TEXTO_GRIS).pack(anchor="w", padx=16, pady=(10, 2))
            lbl = ctk.CTkLabel(card, text=valor, font=ctk.CTkFont(size=26, weight="bold"),
                               text_color=TEXTO)
            lbl.pack(anchor="w", padx=16, pady=(0, 10))
            return lbl
 
        def _panel_form(self):
            panel = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=14,
                                 border_width=1, border_color=BORDE)
            panel.grid(row=2, column=0, sticky="nsew", padx=(24, 8), pady=14)
            self.lbl_modo = ctk.CTkLabel(panel, text="NUEVO PRODUCTO",
                                         font=ctk.CTkFont(size=11, weight="bold"),
                                         text_color=TEXTO_GRIS)
            self.lbl_modo.pack(anchor="w", padx=18, pady=(16, 10))
            self.e_producto  = self._campo(panel, "Producto",  "Ej: Camiseta azul")
            self.e_categoria = self._campo(panel, "Categoría", "Ej: Ropa")
            self.e_stock     = self._campo(panel, "Stock",     "0")
            self.e_precio    = self._campo(panel, "Precio",    "0.00")
            btn_frm = ctk.CTkFrame(panel, fg_color=PANEL)
            btn_frm.pack(fill="x", padx=18, pady=(10, 4))
            self.btn_agregar = ctk.CTkButton(
                btn_frm, text="＋  Agregar", fg_color=VERDE, hover_color=VERDE_HOVER,
                corner_radius=8, font=ctk.CTkFont(size=13, weight="bold"),
                command=self.guardar)
            self.btn_agregar.pack(fill="x", pady=(0, 8))
            fila2 = ctk.CTkFrame(btn_frm, fg_color=PANEL)
            fila2.pack(fill="x")
            fila2.columnconfigure(0, weight=1)
            fila2.columnconfigure(1, weight=1)
            ctk.CTkButton(fila2, text="✎  Actualizar", fg_color="transparent",
                          border_width=1, border_color=BORDE, text_color=TEXTO,
                          hover_color="#F5F5F3", corner_radius=8,
                          font=ctk.CTkFont(size=13), command=self.actualizar
                          ).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 8))
            ctk.CTkButton(fila2, text="🗑  Eliminar", fg_color="transparent",
                          border_width=1, border_color="#F7C1C1", text_color=ROJO,
                          hover_color=ROJO_BG, corner_radius=8,
                          font=ctk.CTkFont(size=13), command=self.eliminar
                          ).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 8))
            ctk.CTkButton(fila2, text="✕  Limpiar", fg_color="transparent",
                          border_width=1, border_color=BORDE, text_color=TEXTO_GRIS,
                          hover_color="#F5F5F3", corner_radius=8,
                          font=ctk.CTkFont(size=13), command=self.limpiar
                          ).grid(row=1, column=0, columnspan=2, sticky="ew")
            self.lbl_msg = ctk.CTkLabel(panel, text="", font=ctk.CTkFont(size=12),
                                         corner_radius=8, height=28)
            self.lbl_msg.pack(fill="x", padx=18, pady=(10, 16))
 
        def _campo(self, parent, label, placeholder):
            ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=13),
                         text_color="#555555").pack(anchor="w", padx=18, pady=(8, 2))
            entry = ctk.CTkEntry(parent, placeholder_text=placeholder,
                                 fg_color="#F9F9F7", border_color=BORDE,
                                 text_color=TEXTO, corner_radius=8, height=36)
            entry.pack(fill="x", padx=18)
            return entry
 
        def _panel_tabla(self):
            panel = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=14,
                                 border_width=1, border_color=BORDE)
            panel.grid(row=2, column=1, sticky="nsew", padx=(0, 24), pady=14)
            panel.grid_rowconfigure(1, weight=1)
            panel.grid_columnconfigure(0, weight=1)
            busq_frm = ctk.CTkFrame(panel, fg_color="#F9F9F7", corner_radius=8,
                                    border_width=1, border_color=BORDE)
            busq_frm.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
            ctk.CTkLabel(busq_frm, text="🔍", font=ctk.CTkFont(size=14),
                         text_color=TEXTO_GRIS).pack(side="left", padx=(10, 4))
            self.e_buscar = ctk.CTkEntry(busq_frm, placeholder_text="Buscar producto o categoría...",
                                         fg_color="transparent", border_width=0,
                                         text_color=TEXTO, font=ctk.CTkFont(size=14))
            self.e_buscar.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=4)
            self.e_buscar.bind("<KeyRelease>", lambda e: self.cargar_tabla())
            style = ttk.Style()
            style.theme_use("clam")
            style.configure("Custom.Treeview", background=PANEL, fieldbackground=PANEL,
                            foreground=TEXTO, rowheight=38, font=("Segoe UI", 12), borderwidth=0)
            style.configure("Custom.Treeview.Heading", background=PANEL, foreground=TEXTO_GRIS,
                            font=("Segoe UI", 11, "bold"), borderwidth=0, relief="flat")
            style.map("Custom.Treeview",
                      background=[("selected", "#E1F5EE")],
                      foreground=[("selected", "#0F6E56")])
            style.layout("Custom.Treeview", [("Custom.Treeview.treearea", {"sticky": "nswe"})])
            cols = ("ID", "Producto", "Categoría", "Stock", "Precio")
            self.tabla = ttk.Treeview(panel, columns=cols, show="headings",
                                      style="Custom.Treeview", selectmode="browse")
            anchos = {"ID": 45, "Producto": 200, "Categoría": 140, "Stock": 80, "Precio": 100}
            for col in cols:
                self.tabla.heading(col, text=col)
                self.tabla.column(col, width=anchos[col], anchor="w")
            self.tabla.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
            self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_fila)
            scroll = ctk.CTkScrollbar(panel, command=self.tabla.yview)
            scroll.grid(row=1, column=1, sticky="ns", pady=(0, 8))
            self.tabla.configure(yscrollcommand=scroll.set)
 
        def mostrar_msg(self, texto, tipo="ok"):
            color_bg  = "#E1F5EE" if tipo == "ok" else ROJO_BG
            color_txt = "#0F6E56" if tipo == "ok" else ROJO
            self.lbl_msg.configure(text=texto, fg_color=color_bg, text_color=color_txt)
            self.after(2500, lambda: self.lbl_msg.configure(text="", fg_color="transparent"))
 
        def limpiar(self):
            self.sel_id = None
            for e in [self.e_producto, self.e_categoria, self.e_stock, self.e_precio]:
                e.delete(0, "end")
            self.lbl_modo.configure(text="NUEVO PRODUCTO")
            self.btn_agregar.configure(text="＋  Agregar")
            for item in self.tabla.selection():
                self.tabla.selection_remove(item)
 
        def _get_campos(self):
            return (self.e_producto.get().strip(), self.e_categoria.get().strip(),
                    self.e_stock.get().strip(), self.e_precio.get().strip())
 
        def _validar(self, p, ca, s, pr):
            if not all([p, ca, s, pr]):
                self.mostrar_msg("Completa todos los campos", "err"); return False
            try:
                float(s); float(pr)
            except ValueError:
                self.mostrar_msg("Stock y precio deben ser números", "err"); return False
            return True
 
        def guardar(self):
            p, ca, s, pr = self._get_campos()
            if not self._validar(p, ca, s, pr): return
            db_insertar(p, ca, float(s), float(pr))
            self.limpiar(); self.cargar_tabla()
            self.mostrar_msg("Producto agregado correctamente")
 
        def actualizar(self):
            if not self.sel_id:
                self.mostrar_msg("Selecciona un producto de la tabla", "err"); return
            p, ca, s, pr = self._get_campos()
            if not self._validar(p, ca, s, pr): return
            db_actualizar(self.sel_id, p, ca, float(s), float(pr))
            self.limpiar(); self.cargar_tabla()
            self.mostrar_msg("Producto actualizado correctamente")
 
        def eliminar(self):
            if not self.sel_id:
                self.mostrar_msg("Selecciona un producto de la tabla", "err"); return
            if messagebox.askyesno("Confirmar", "¿Eliminar este producto?"):
                db_eliminar(self.sel_id)
                self.limpiar(); self.cargar_tabla()
                self.mostrar_msg("Producto eliminado")
 
        def seleccionar_fila(self, event):
            sel = self.tabla.focus()
            if not sel: return
            vals = self.tabla.item(sel)["values"]
            self.sel_id = vals[0]
            for entry, val in zip(
            [self.e_producto, self.e_categoria, self.e_stock, self.e_precio],
            [vals[1], vals[2], vals[3], vals[4]]
            ):
                entry.delete(0, "end")

                val_limpio = str(val).replace("$", "").replace(",", "")
                entry.insert(0, val_limpio)
            self.lbl_modo.configure(text="EDITAR PRODUCTO")
            self.btn_agregar.configure(text="＋  Agregar nuevo")
 
        def cargar_tabla(self):
            for fila in self.tabla.get_children():
                self.tabla.delete(fila)
            q = self.e_buscar.get().lower() if hasattr(self, "e_buscar") else ""
            filas = db_leer()
            if q:
                filas = [f for f in filas if q in f[1].lower() or q in f[2].lower()]
            for f in filas:
                stock = f[3]
                tag = "ok" if stock >= 5 else ("low" if stock > 0 else "empty")
                precio_fmt = f"${float(f[4]):,.2f}"
                self.tabla.insert("", "end", values=(f[0], f[1], f[2], f[3], precio_fmt), tags=(tag,))
            self.tabla.tag_configure("ok",    foreground="#0F6E56")
            self.tabla.tag_configure("low",   foreground="#854F0B")
            self.tabla.tag_configure("empty", foreground="#A32D2D")
            todas = db_leer()
            self.stat_total.configure(text=str(len(todas)))
            self.stat_low.configure(text=str(sum(1 for f in todas if 0 < f[3] < 5)))
            self.stat_empty.configure(text=str(sum(1 for f in todas if f[3] <= 0)))
 
    app = App()
    app.mainloop()
 
 
# ══════════════════════════════════════════════════════════════════════════════
# MENÚ DE INICIO
# ══════════════════════════════════════════════════════════════════════════════
 
def menu_inicio():
    print("\n" + "═" * 50)
    print("   📦  INVENTARIO DE TIENDA")
    print("═" * 50)
    print("""
  ¿Cómo deseas ejecutar la aplicación?
 
  1.  Terminal (menú por consola)
  2.  Interfaz gráfica (ventana)
  0.  Salir
""")
    opcion = input("  Elige una opción: ").strip()
    if opcion == "1":
        modo_terminal()
    elif opcion == "2":
        modo_gui()
    elif opcion == "0":
        print("\n  Hasta luego 👋\n")
    else:
        print("\n  Opción inválida.\n")
        menu_inicio()
 
 
if __name__ == "__main__":
    base()
    menu_inicio()
    con.close()