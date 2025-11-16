import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# BANCO DE DADOS
con = sqlite3.connect("biblioteca.db")
cur = con.cursor()

# Criação das tabelas
cur.execute("""
CREATE TABLE IF NOT EXISTS autores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS livros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    autor_id INTEGER NOT NULL,
    FOREIGN KEY (autor_id) REFERENCES autores(id)
)
""")
con.commit()

# VARIÁVEL GLOBAL PARA EDIÇÃO DE LIVROS
registro_atual_id = None

# CRUD LIVROS
def atualizar_tabela(termo=""):
    tabela.delete(*tabela.get_children())
    cur.execute("""
        SELECT livros.id, livros.titulo, autores.nome
        FROM livros
        JOIN autores ON autores.id = livros.autor_id
        WHERE livros.titulo LIKE ?
        ORDER BY livros.titulo
    """, ('%' + termo + '%',))
    for row in cur.fetchall():
        tabela.insert("", tk.END, values=row)

def carregar_selecionado(event=None):
    global registro_atual_id
    sel = tabela.selection()
    if not sel:
        return
    valores = tabela.item(sel[0], "values")
    registro_atual_id = int(valores[0])
    ent_titulo.delete(0, tk.END)
    ent_titulo.insert(0, valores[1])
    ent_autor.delete(0, tk.END)
    ent_autor.insert(0, valores[2])
    atualizar_botoes()

def novo():
    global registro_atual_id
    registro_atual_id = None
    ent_titulo.delete(0, tk.END)
    ent_autor.delete(0, tk.END)
    atualizar_botoes()

def salvar():
    global registro_atual_id
    titulo = ent_titulo.get().strip()
    autor = ent_autor.get().strip()

    if titulo == "" or autor == "":
        messagebox.showwarning("Erro", "Preencha TÍTULO e AUTOR.")
        return

    # Verifica se autor existe
    cur.execute("SELECT id FROM autores WHERE nome = ?", (autor,))
    row = cur.fetchone()
    if row:
        autor_id = row[0]
    else:
        cur.execute("INSERT INTO autores (nome) VALUES (?)", (autor,))
        autor_id = cur.lastrowid

    if registro_atual_id is None:
        cur.execute("INSERT INTO livros (titulo, autor_id) VALUES (?, ?)", (titulo, autor_id))
        messagebox.showinfo("OK", "Livro cadastrado!")
    else:
        cur.execute("UPDATE livros SET titulo=?, autor_id=? WHERE id=?", (titulo, autor_id, registro_atual_id))
        messagebox.showinfo("OK", "Livro atualizado!")

    con.commit()
    atualizar_tabela()
    novo()

def excluir():
    sel = tabela.selection()
    if not sel:
        messagebox.showinfo("Info", "Selecione um registro para excluir.")
        return
    valores = tabela.item(sel[0], "values")
    _id, titulo = int(valores[0]), valores[1]
    if messagebox.askyesno("Confirmar", f"Deseja excluir o livro '{titulo}'?"):
        cur.execute("DELETE FROM livros WHERE id=?", (_id,))
        con.commit()
        messagebox.showinfo("Sucesso", "Livro excluído.")
        atualizar_tabela()
        novo()

def atualizar_botoes():
    tem_sel = len(tabela.selection()) > 0
    texto = ent_titulo.get().strip()
    btn_salvar.config(state=tk.NORMAL if texto != "" else tk.DISABLED)
    btn_editar.config(state=tk.NORMAL if tem_sel else tk.DISABLED)
    btn_excluir.config(state=tk.NORMAL if tem_sel else tk.DISABLED)

# AJUDA
def abrir_sobre():
    messagebox.showinfo(
        "Sobre o Sistema",
        "Sistema de Biblioteca\n"
        "Cadastro de Livros e Autores\n"
        "Desenvolvido pelo Grupo:\n"
        " - BÁRBARA responsável pela parte do código\n"
        " - LARISSA responsável pela apresentação\n"
        " - CLARA ajudou na parte do código\n"
        " - JARDEL ajudou na correção e andamento do projeto\n"
        "Nessa aplicação, é possível acrescentar livros, excluir, editar e pesquisar. Também é possível verificar pelo autor no módulo autores, quais livros foram escritos por ele"
    )

#  MÓDULO TÍTULOS
def abrir_tela_titulos():
    tela = tk.Toplevel()
    tela.title("Módulo de Títulos")
    tela.geometry("400x400")

    frm_pesquisa = tk.Frame(tela)
    frm_pesquisa.pack(pady=5)
    tk.Label(frm_pesquisa, text="Pesquisar Título:").pack(side="left", padx=5)
    ent_pesquisa = tk.Entry(frm_pesquisa, width=25)
    ent_pesquisa.pack(side="left", padx=5)

    lista_titulos = tk.Listbox(tela, width=50, height=15)
    lista_titulos.pack(pady=10, fill="both", expand=True)

    def carregar_titulos(termo=""):
        lista_titulos.delete(0, tk.END)
        cur.execute("""
            SELECT id, titulo FROM livros
            WHERE titulo LIKE ?
            ORDER BY titulo
        """, ('%' + termo + '%',))
        for row in cur.fetchall():
            lista_titulos.insert(tk.END, f"{row[0]} - {row[1]}")

    ent_pesquisa.bind("<KeyRelease>", lambda e: carregar_titulos(ent_pesquisa.get().strip()))
    carregar_titulos()

# MÓDULO AUTORES COM PESQUISA (SEM ADICIONAR/EXCLUIR)
def abrir_tela_autores():
    tela = tk.Toplevel()
    tela.title("Módulo de Autores")
    tela.geometry("400x400")

    # Campo de pesquisa
    frm_pesquisa = tk.Frame(tela)
    frm_pesquisa.pack(pady=5)
    tk.Label(frm_pesquisa, text="Pesquisar Autor:").pack(side="left", padx=5)
    ent_pesquisa = tk.Entry(frm_pesquisa, width=25)
    ent_pesquisa.pack(side="left", padx=5)

    # Lista de autores
    lista_autores = tk.Listbox(tela, width=50, height=10)
    lista_autores.pack(pady=10, fill="both", expand=True)

    # Lista de livros do autor selecionado
    lbl_obras = tk.Label(tela, text="Obras do autor selecionado:")
    lbl_obras.pack()
    lista_obras = tk.Listbox(tela, width=50, height=8)
    lista_obras.pack(pady=5, fill="both", expand=True)

    def carregar_autores(termo=""):
        lista_autores.delete(0, tk.END)
        cur.execute("SELECT id, nome FROM autores WHERE nome LIKE ? ORDER BY nome", ('%' + termo + '%',))
        for row in cur.fetchall():
            lista_autores.insert(tk.END, f"{row[0]} - {row[1]}")
        lista_obras.delete(0, tk.END)  # limpa lista de obras ao filtrar

    def mostrar_obras(event):
        lista_obras.delete(0, tk.END)
        sel = lista_autores.curselection()
        if not sel:
            return
        autor_id = int(lista_autores.get(sel[0]).split(" - ")[0])
        cur.execute("SELECT id, titulo FROM livros WHERE autor_id=? ORDER BY titulo", (autor_id,))
        for row in cur.fetchall():
            lista_obras.insert(tk.END, f"{row[0]} - {row[1]}")

    lista_autores.bind("<<ListboxSelect>>", mostrar_obras)
    ent_pesquisa.bind("<KeyRelease>", lambda e: carregar_autores(ent_pesquisa.get().strip()))

    # Carrega autores inicialmente
    carregar_autores()

# JANELA PRINCIPAL
janela = tk.Tk()
janela.title("Sistema de Biblioteca")
janela.geometry("700x500")

# Menu
menu_bar = tk.Menu(janela)
janela.config(menu=menu_bar)

menu_nav = tk.Menu(menu_bar, tearoff=0)
menu_nav.add_command(label="Livros", command=lambda: janela.focus_force())
menu_nav.add_command(label="Autores", command=abrir_tela_autores)
menu_nav.add_command(label="Títulos", command=abrir_tela_titulos)
menu_bar.add_cascade(label="Módulos", menu=menu_nav)

menu_ajuda = tk.Menu(menu_bar, tearoff=0)
menu_ajuda.add_command(label="Sobre", command=abrir_sobre)
menu_bar.add_cascade(label="Ajuda", menu=menu_ajuda)

# Pesquisa livros na janela principal
frm_pesquisa = tk.Frame(janela)
frm_pesquisa.pack(pady=5)
tk.Label(frm_pesquisa, text="Pesquisar Livro:").pack(side="left", padx=5)
ent_pesquisa_principal = tk.Entry(frm_pesquisa, width=30)
ent_pesquisa_principal.pack(side="left", padx=5)
ent_pesquisa_principal.bind("<KeyRelease>", lambda e: atualizar_tabela(ent_pesquisa_principal.get().strip()))

# Formulário de livros
frm = tk.Frame(janela)
frm.pack(pady=10)

tk.Label(frm, text="Título do Livro:").grid(row=0, column=0, sticky="w")
ent_titulo = tk.Entry(frm, width=40)
ent_titulo.grid(row=0, column=1)
ent_titulo.bind("<KeyRelease>", lambda e: atualizar_botoes())

tk.Label(frm, text="Autor:").grid(row=1, column=0, sticky="w")
ent_autor = tk.Entry(frm, width=40)
ent_autor.grid(row=1, column=1)
ent_autor.bind("<KeyRelease>", lambda e: atualizar_botoes())

# Botões
frm_btns = tk.Frame(janela)
frm_btns.pack(pady=5)

btn_novo = tk.Button(frm_btns, text="Novo", width=10, command=novo)
btn_salvar = tk.Button(frm_btns, text="Salvar", width=10, command=salvar)
btn_editar = tk.Button(frm_btns, text="Editar", width=10, command=carregar_selecionado)
btn_excluir = tk.Button(frm_btns, text="Excluir", width=10, command=excluir)
btn_fechar = tk.Button(frm_btns, text="Fechar", width=10, command=janela.destroy)

btn_novo.pack(side="left", padx=5)
btn_salvar.pack(side="left", padx=5)
btn_editar.pack(side="left", padx=5)
btn_excluir.pack(side="left", padx=5)
btn_fechar.pack(side="left", padx=5)

# Tabela de livros
tabela = ttk.Treeview(janela, columns=("id", "titulo", "autor"), show="headings", height=12)
tabela.heading("id", text="ID")
tabela.heading("titulo", text="Título")
tabela.heading("autor", text="Autor")
tabela.column("id", width=40, anchor="center")
tabela.column("titulo", width=300, anchor="w")
tabela.column("autor", width=200, anchor="w")
tabela.pack(fill="both", expand=True, pady=10)

# Mostrar autor ao clicar duas vezes
def mostrar_autor(event=None):
    sel = tabela.selection()
    if not sel:
        return
    valores = tabela.item(sel[0], "values")
    messagebox.showinfo("Autor do Livro", f"O autor de '{valores[1]}' é {valores[2]}")

tabela.bind("<<TreeviewSelect>>", lambda e: atualizar_botoes())
tabela.bind("<Double-1>", mostrar_autor)

# Inicializa
atualizar_tabela()
novo()

janela.mainloop()
con.close()
