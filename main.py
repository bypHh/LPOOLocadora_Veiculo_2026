import tkinter as tk
import sys
import os

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from view.veiculo_list_view import JanelaListagemVeiculos
from view.locacao_admin_view import JanelaListagemLocacoes
from view.locacao_usuario_view import JanelaLocacaoUsuario

class JanelaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema Locadora de Veículos v2.0")
        self.geometry("500x300")
        self.configurar_menu()
        self.criar_widgets_boas_vindas()

    def configurar_menu(self):
        barra_menus = tk.Menu(self)

        # Menu: Cadastro
        menu_cadastro = tk.Menu(barra_menus, tearoff=0)
        menu_cadastro.add_command(label="Veículo", command=self.abrir_cadastro_veiculos)
        menu_cadastro.add_command(label="Locações (Admin)", command=self.abrir_crud_locacoes_admin)
        barra_menus.add_cascade(label="Cadastro", menu=menu_cadastro)

        # Menu: Ação
        menu_acao = tk.Menu(barra_menus, tearoff=0)
        menu_acao.add_command(label="Locar Veículo", command=self.abrir_locar_veiculo_usuario)
        barra_menus.add_cascade(label="Ação", menu=menu_acao)

        self.config(menu=barra_menus)

    def criar_widgets_boas_vindas(self):
        lbl_msg = tk.Label(self, text="Bem-vindo ao Sistema de Locações", font=("Helvetica", 14, "bold"))
        lbl_msg.pack(expand=True)
        lbl_sub = tk.Label(self, text="Utilize a barra de menus acima para navegar.", font=("Helvetica", 10, "italic"))
        lbl_sub.pack(pady=10)

    def abrir_cadastro_veiculos(self):
        janela = JanelaListagemVeiculos(master=self)
        self.wait_window(janela)

    def abrir_crud_locacoes_admin(self):
        janela = JanelaListagemLocacoes(master=self)
        self.wait_window(janela)

    def abrir_locar_veiculo_usuario(self):
        janela = JanelaLocacaoUsuario(master=self)
        self.wait_window(janela)

if __name__ == "__main__":
    app = JanelaPrincipal()
    app.mainloop()