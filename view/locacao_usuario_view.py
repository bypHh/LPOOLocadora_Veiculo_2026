import tkinter as tk
from tkinter import ttk, messagebox
from control.locacao_controller import LocacaoController

class JanelaLocacaoUsuario(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Balcão de Atendimento - Locações")
        self.geometry("900x400")
        self.controller = LocacaoController()
        self.criar_widgets()
        self.carregar_dados()

    def criar_widgets(self):
        tk.Label(self, text="Operações de Locação", font=("Helvetica", 14, "bold")).pack(pady=10)
        
        frame_tree = tk.Frame(self)
        frame_tree.pack(expand=True, fill="both", padx=20, pady=5)
        
        scrollbar = ttk.Scrollbar(frame_tree)
        scrollbar.pack(side="right", fill="y")
        
        colunas = ("ID", "Placa", "Início", "Fim Previsto", "Status", "Valor (R$)")
        self.tree = ttk.Treeview(frame_tree, columns=colunas, show="headings", yscrollcommand=scrollbar.set)
        
        for col in colunas:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=130)
            
        self.tree.pack(expand=True, fill="both")
        scrollbar.config(command=self.tree.yview)
        
        self.tree.bind("<<TreeviewSelect>>", self.ajustar_botoes)
        
        frame_btn = tk.Frame(self)
        frame_btn.pack(fill="x", padx=20, pady=15)
        
        self.btn_nova = tk.Button(frame_btn, text="Nova Reserva", width=12, command=self.nova_reserva)
        self.btn_nova.pack(side="left", padx=4)
        
        self.btn_detalhes = tk.Button(frame_btn, text="Ver Detalhes", width=12, command=self.ver_detalhes)
        self.btn_detalhes.pack(side="left", padx=4)
        
        self.btn_locar = tk.Button(frame_btn, text="Locar", width=12, command=self.locar)
        self.btn_locar.pack(side="left", padx=4)
        
        self.btn_devolver = tk.Button(frame_btn, text="Devolver", width=12, command=self.devolver)
        self.btn_devolver.pack(side="left", padx=4)
        
        self.btn_cancelar = tk.Button(frame_btn, text="Cancelar", width=12, command=self.cancelar)
        self.btn_cancelar.pack(side="left", padx=4)
        
        tk.Button(frame_btn, text="Fechar", width=10, command=self.destroy).pack(side="right", padx=4)

    def carregar_dados(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for l in self.controller.listar_locacoes():
            v_exibir = f"R$ {l.valor_total:.2f}" if l.valor_total and l.status.value != "cancelado" else "—"
            self.tree.insert("", "end", values=(l.id, l.veiculo.placa, l.data_inicio, l.data_fim, l.status.value, v_exibir))
        self.ajustar_botoes()

    def ajustar_botoes(self, event=None):
        sel = self.tree.selection()
        if not sel:
            self.btn_locar.config(state="disabled")
            self.btn_devolver.config(state="disabled")
            self.btn_cancelar.config(state="disabled")
            return
            
        status = self.tree.item(sel[0])['values'][4]
        
        self.btn_locar.config(state="normal" if status == "reservado" else "disabled")
        self.btn_cancelar.config(state="normal" if status == "reservado" else "disabled")
        self.btn_devolver.config(state="normal" if status == "locado" else "disabled")

    def nova_reserva(self):
        janela = JanelaNovaReserva(self)
        self.wait_window(janela)
        self.carregar_dados()

    def ver_detalhes(self):
        sel = self.tree.selection()
        if not sel: return
        id_loc = self.tree.item(sel[0])['values'][0]
        l = self.controller.buscar_por_id(id_loc)
        
        if l.status.value == "devolvido":
            dias = (l.data_fim - l.data_inicio).days
            if dias <= 0: dias = 1
            info = f"Data de Início: {l.data_inicio.strftime('%d/%m/%Y')}\nData de Devolução: {l.data_fim.strftime('%d/%m/%Y')}\nNúmero de Diárias: {dias}\nValor Total Pago: R$ {l.valor_total:.2f}"
        elif l.status.value in ["reservado", "locado"]:
            info = f"Data de Início: {l.data_inicio.strftime('%d/%m/%Y')}\nData de Fim Prevista: {l.data_fim.strftime('%d/%m/%Y')}\nValor Estimado: R$ {l.valor_total:.2f}"
        else: 
            info = f"Locação ID {l.id} associada ao veículo {l.veiculo.placa}.\n[STATUS: ESTA RESERVA FOI CANCELADA]"
            
        messagebox.showinfo("Detalhes da Locação", info, parent=self)

    def locar(self):
        sel = self.tree.selection()
        if not sel: return
        id_loc = self.tree.item(sel[0])['values'][0]
        sucesso, msg = self.controller.efetuar_locacao(id_loc)
        if sucesso: messagebox.showinfo("Sucesso", "Status alterado para Locado! Veículo retirado pelo cliente.", parent=self)
        else: messagebox.showerror("Erro", msg, parent=self)
        self.carregar_dados()

    def devolver(self):
        sel = self.tree.selection()
        if not sel: return
        id_loc = self.tree.item(sel[0])['values'][0]
        sucesso, msg, info = self.controller.efetuar_devolucao(id_loc)
        if sucesso:
            res_txt = f"{msg}\n\nResumo financeiro:\n• Data Início: {info['inicio']}\n• Data Fim: {info['fim']}\n• Diárias: {info['diarias']}\n• Total: R$ {info['total']:.2f}"
            messagebox.showinfo("Recibo de Devolução", res_txt, parent=self)
        else:
            messagebox.showerror("Erro", msg, parent=self)
        self.carregar_dados()

    def cancelar(self):
        sel = self.tree.selection()
        if not sel: return
        id_loc = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja cancelar essa reserva?", parent=self):
            sucesso, msg = self.controller.efetuar_cancelamento(id_loc)
            if sucesso: messagebox.showinfo("Sucesso", "Reserva cancelada.", parent=self)
            else: messagebox.showerror("Erro", msg, parent=self)
            self.carregar_dados()


class JanelaNovaReserva(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Criar Nova Reserva")
        self.geometry("450x450")
        self.controller = LocacaoController()
        self.criar_widgets()

    def criar_widgets(self):
        tk.Label(self, text="Solicitação de Reserva", font=("Helvetica", 12, "bold")).pack(pady=10)

        frame_ini = tk.Frame(self)
        frame_ini.pack(pady=4, fill="x", padx=20)
        tk.Label(frame_ini, text="Data Início (AAAA-MM-DD):").pack(side="left")
        self.txt_ini = tk.Entry(frame_ini)
        self.txt_ini.pack(side="right")

        frame_fim = tk.Frame(self)
        frame_fim.pack(pady=4, fill="x", padx=20)
        tk.Label(frame_fim, text="Data Fim (AAAA-MM-DD):").pack(side="left")
        self.txt_fim = tk.Entry(frame_fim)
        self.txt_fim.pack(side="right")

        frame_cat = tk.Frame(self)
        frame_cat.pack(pady=4, fill="x", padx=20)
        tk.Label(frame_cat, text="Categoria Desejada:").pack(side="left")
        self.cb_cat = ttk.Combobox(frame_cat, values=["ECONOMICO", "EXECUTIVO"])
        self.cb_cat.current(0)
        self.cb_cat.pack(side="right")

        tk.Button(self, text="Verificar Veículos Disponíveis", command=self.pesquisar_carros).pack(pady=10)

        frame_v = tk.Frame(self)
        frame_v.pack(fill="both", expand=True, padx=20, pady=5)
        tk.Label(frame_v, text="Selecione o Veículo Livre:").pack(anchor="w")
        self.cb_veiculos = ttk.Combobox(frame_v, state="disabled", width=45)
        self.cb_veiculos.pack(fill="x", pady=2)

        frame_est = tk.Frame(self)
        frame_est.pack(pady=4, fill="x", padx=20)
        tk.Label(frame_est, text="Tipo de Contrato:").pack(side="left")
        self.cb_est = ttk.Combobox(frame_est, values=["PADRAO", "VIP"])
        self.cb_est.current(0)
        self.cb_est.pack(side="right")

        self.var_gps = tk.BooleanVar()
        tk.Checkbutton(self, text="Incluir GPS (+ R$ 35,00 fixo)", variable=self.var_gps).pack(anchor="w", padx=20)

        self.var_seg = tk.BooleanVar()
        tk.Checkbutton(self, text="Incluir Seguro para Terceiros (+ R$ 15,00/dia)", variable=self.var_seg).pack(anchor="w", padx=20)

        self.btn_salvar = tk.Button(self, text="Confirmar Reserva", state="disabled", command=self.finalizar)
        self.btn_salvar.pack(pady=15)

    def pesquisar_carros(self):
        ini = self.txt_ini.get().strip()
        fim = self.txt_fim.get().strip()
        cat = self.cb_cat.get()
        
        veiculos = self.controller.buscar_veiculos_disponiveis(ini, fim, cat)
        if not veiculos:
            messagebox.showwarning("Sem Estoque", "Nenhum veículo livre encontrado nesta categoria para o período.", parent=self)
            self.cb_veiculos.config(values=[], state="disabled")
            self.btn_salvar.config(state="disabled")
            return
            
        lista_formatada = [f"{v.placa} - {v.__class__.__name__} (Diária: R${v.taxa_diaria:.2f})" for v in veiculos]
        self.cb_veiculos.config(values=lista_formatada, state="readonly")
        self.cb_veiculos.current(0)
        self.btn_salvar.config(state="normal")

    def finalizar(self):
        # TRAVA ANTI-CLIQUE DUPLO: Desabilita o botão imediatamente
        self.btn_salvar.config(state="disabled")
        self.update_idletasks() # Força a interface a atualizar visualmente na hora
        
        car_info = self.cb_veiculos.get()
        if not car_info: 
            self.btn_salvar.config(state="normal")
            return
        placa = car_info.split(" - ")[0]
        
        sucesso, msg = self.controller.criar_reserva_usuario(
            placa, self.txt_ini.get().strip(), self.txt_fim.get().strip(),
            self.cb_est.get(), self.var_gps.get(), self.var_seg.get()
        )
        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Erro", msg, parent=self)
            self.btn_salvar.config(state="normal") # Reativa o botão se houver falha de validação