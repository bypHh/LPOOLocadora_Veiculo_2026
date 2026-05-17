import tkinter as tk
from tkinter import ttk, messagebox
from control.locacao_controller import LocacaoController
from model.LocacaoStrategy import CalculoVIPStrategy

class JanelaListagemLocacoes(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Gerenciamento de Locações (ADMIN)")
        self.geometry("900x450")
        self.controller = LocacaoController()
        self.criar_widgets()
        self.carregar_dados()

    def criar_widgets(self):
        tk.Label(self, text="Painel Administrativo - Locações", font=("Helvetica", 16, "bold")).pack(pady=10)
        
        frame_tree = tk.Frame(self)
        frame_tree.pack(expand=True, fill="both", padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(frame_tree)
        scrollbar.pack(side="right", fill="y")
        
        colunas = ("ID", "Placa", "Início", "Fim", "Status", "Estratégia", "Valor Total (R$)")
        self.tree = ttk.Treeview(frame_tree, columns=colunas, show="headings", yscrollcommand=scrollbar.set)
        
        for col in colunas:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=110)
            
        self.tree.pack(expand=True, fill="both")
        scrollbar.config(command=self.tree.yview)
        
        frame_btn = tk.Frame(self)
        frame_btn.pack(fill="x", padx=20, pady=10)
        
        tk.Button(frame_btn, text="Adicionar", width=12, command=self.abrir_adicionar).pack(side="left", padx=5)
        tk.Button(frame_btn, text="Editar", width=12, command=self.abrir_editar).pack(side="left", padx=5)
        tk.Button(frame_btn, text="Visualizar", width=12, command=self.visualizar).pack(side="left", padx=5)
        tk.Button(frame_btn, text="Remover", width=12, command=self.remover).pack(side="left", padx=5)
        tk.Button(frame_btn, text="Fechar", width=12, command=self.destroy).pack(side="right", padx=5)

    def carregar_dados(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for l in self.controller.listar_locacoes():
            v_tot = f"R$ {l.valor_total:.2f}" if l.valor_total is not None else "N/A"
            self.tree.insert("", "end", values=(l.id, l.veiculo.placa, l.data_inicio, l.data_fim, l.status.value, l.estrategia.__class__.__name__.replace("Calculo","").replace("Strategy",""), v_tot))

    def abrir_adicionar(self):
        janela = JanelaCadastroLocacao(self)
        self.wait_window(janela)
        self.carregar_dados()

    def abrir_editar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma locação.", parent=self)
            return
        id_loc = self.tree.item(sel[0])['values'][0]
        locacao = self.controller.buscar_por_id(id_loc)
        janela = JanelaCadastroLocacao(self, locacao_existente=locacao)
        self.wait_window(janela)
        self.carregar_dados()

    def visualizar(self):
        sel = self.tree.selection()
        if not sel: return
        id_loc = self.tree.item(sel[0])['values'][0]
        l = self.controller.buscar_por_id(id_loc)
        info = f"ID: {l.id}\nPlaca: {l.veiculo.placa}\nInício: {l.data_inicio}\nFim: {l.data_fim}\nStatus: {l.status.value}\nGPS: {'Sim' if l.com_gps else 'Não'}\nSeguro Terceiros: {'Sim' if l.com_seguro_terceiros else 'Não'}\nValor: R$ {l.valor_total}"
        messagebox.showinfo("Detalhes Completos (ADMIN)", info, parent=self)

    def remover(self):
        sel = self.tree.selection()
        if not sel: return
        id_loc = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmação", "Excluir definitivamente esta locação?", parent=self):
            sucesso, msg = self.controller.remover_locacao(id_loc)
            if sucesso: messagebox.showinfo("Sucesso", msg, parent=self)
            else: messagebox.showerror("Erro", msg, parent=self)
            self.carregar_dados()


class JanelaCadastroLocacao(tk.Toplevel):
    def __init__(self, master=None, locacao_existente=None):
        super().__init__(master)
        self.locacao_existente = locacao_existente
        self.title("Formulário de Locação (ADMIN)")
        self.geometry("400x450")
        self.controller = LocacaoController()
        self.criar_widgets()
        
    def criar_widgets(self):
        tk.Label(self, text="Cadastro/Edição - Modo Admin", font=("Helvetica", 12, "bold")).pack(pady=10)
        
        fields = [("Placa do Veículo:", "txt_placa"), ("Data Início (AAAA-MM-DD):", "txt_ini"), 
                  ("Data Fim (AAAA-MM-DD):", "txt_fim"), ("Valor Total (Deixe vazio p/ auto):", "txt_valor")]
        
        self.entries = {}
        for label_text, var_name in fields:
            frame = tk.Frame(self)
            frame.pack(pady=4, fill="x", padx=20)
            tk.Label(frame, text=label_text, width=25, anchor="w").pack(side="left")
            entry = tk.Entry(frame)
            entry.pack(side="right", expand=True, fill="x")
            self.entries[var_name] = entry

        frame_status = tk.Frame(self)
        frame_status.pack(pady=4, fill="x", padx=20)
        tk.Label(frame_status, text="Status:", width=25, anchor="w").pack(side="left")
        self.cb_status = ttk.Combobox(frame_status, values=["reservado", "locado", "devolvido", "cancelado"])
        self.cb_status.current(0)
        self.cb_status.pack(side="right", expand=True, fill="x")

        frame_est = tk.Frame(self)
        frame_est.pack(pady=4, fill="x", padx=20)
        tk.Label(frame_est, text="Estratégia:", width=25, anchor="w").pack(side="left")
        self.cb_est = ttk.Combobox(frame_est, values=["PADRAO", "VIP"])
        self.cb_est.current(0)
        self.cb_est.pack(side="right", expand=True, fill="x")

        self.var_gps = tk.BooleanVar()
        tk.Checkbutton(self, text="Adicionar GPS", variable=self.var_gps).pack(anchor="w", padx=20)

        self.var_seg = tk.BooleanVar()
        tk.Checkbutton(self, text="Adicionar Seguro Terceiros", variable=self.var_seg).pack(anchor="w", padx=20)

        tk.Button(self, text="Salvar Registro", command=self.salvar).pack(pady=15)

        if self.locacao_existente:
            self.entries["txt_placa"].insert(0, self.locacao_existente.veiculo.placa)
            self.entries["txt_ini"].insert(0, str(self.locacao_existente.data_inicio))
            self.entries["txt_fim"].insert(0, str(self.locacao_existente.data_fim))
            if self.locacao_existente.valor_total:
                self.entries["txt_valor"].insert(0, str(self.locacao_existente.valor_total))
            self.cb_status.set(self.locacao_existente.status.value)
            self.cb_est.set("VIP" if isinstance(self.locacao_existente.estrategia, CalculoVIPStrategy) else "PADRAO")
            self.var_gps.set(self.locacao_existente.com_gps)
            self.var_seg.set(self.locacao_existente.com_seguro_terceiros)

    def salvar(self):
        p = self.entries["txt_placa"].get().strip().upper()
        ini = self.entries["txt_ini"].get().strip()
        fim = self.entries["txt_fim"].get().strip()
        val = self.entries["txt_valor"].get().strip()
        st = self.cb_status.get()
        est = self.cb_est.get()
        g = self.var_gps.get()
        s = self.var_seg.get()
        
        val = val if val != "" else None
        
        if self.locacao_existente:
            sucesso, msg = self.controller.atualizar_locacao_admin(self.locacao_existente.id, p, ini, fim, st, est, g, s, val)
        else:
            sucesso, msg = self.controller.salvar_locacao_admin(p, ini, fim, st, est, g, s, val)
            
        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Erro", msg, parent=self)