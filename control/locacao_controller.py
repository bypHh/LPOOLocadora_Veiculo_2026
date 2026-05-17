from datetime import datetime, date
from dao.locacao_dao import LocacaoDAO
from dao.veiculo_dao import VeiculoDAO
from model.locacao import Locacao, StatusLocacao
from model.LocacaoStrategy import CalculoPadraoStrategy, CalculoVIPStrategy

class LocacaoController:
    def __init__(self):
        self.locacao_dao = LocacaoDAO()
        self.veiculo_dao = VeiculoDAO()

    def listar_locacoes(self):
        return self.locacao_dao.listar_todos()

    def buscar_por_id(self, id_locacao: int):
        return self.locacao_dao.buscar_por_id(id_locacao)

    def buscar_veiculos_disponiveis(self, data_ini_str: str, data_fim_str: str, category: str):
        try:
            d_ini = datetime.strptime(data_ini_str, "%Y-%m-%d").date()
            d_fim = datetime.strptime(data_fim_str, "%Y-%m-%d").date()
            if d_ini > d_fim: 
                return []
            return self.locacao_dao.buscar_veiculos_disponiveis(d_ini, d_fim, category)
        except:
            return []

    def salvar_locacao_admin(self, placa, d_ini_str, d_fim_str, status_str, est_str, gps, seguro, valor_total_str):
        try:
            d_ini = datetime.strptime(d_ini_str, "%Y-%m-%d").date()
            d_fim = datetime.strptime(d_fim_str, "%Y-%m-%d").date()
            if d_ini > d_fim:
                return False, "A data de início deve ser anterior ou igual à data de fim."
            
            veiculo = self.veiculo_dao.buscar_por_placa(placa)
            if not veiculo: 
                return False, "Veículo inválido."
            
            est = CalculoVIPStrategy() if est_str == "VIP" else CalculoPadraoStrategy()
            v_tot = float(valor_total_str) if valor_total_str else None
            
            nova_loc = Locacao(
                veiculo=veiculo, data_inicio=d_ini, data_fim=d_fim, estrategia=est,
                status=StatusLocacao(status_str), com_gps=gps, com_seguro_terceiros=seguro, valor_total=v_tot
            )
            if v_tot is None:
                nova_loc.valor_total = nova_loc.calcular_valor_locacao()
                
            return self.locacao_dao.salvar(nova_loc)
        except Exception as e:
            return False, f"Erro: {e}"

    def atualizar_locacao_admin(self, id_loc, placa, d_ini_str, d_fim_str, status_str, est_str, gps, seguro, valor_total_str):
        try:
            d_ini = datetime.strptime(d_ini_str, "%Y-%m-%d").date()
            d_fim = datetime.strptime(d_fim_str, "%Y-%m-%d").date()
            if d_ini > d_fim:
                return False, "A data de início deve ser anterior ou igual à data de fim."
            
            veiculo = self.veiculo_dao.buscar_por_placa(placa)
            if not veiculo: 
                return False, "Veículo inválido."
            
            est = CalculoVIPStrategy() if est_str == "VIP" else CalculoPadraoStrategy()
            v_tot = float(valor_total_str) if valor_total_str else None
            
            loc = Locacao(
                veiculo=veiculo, data_inicio=d_ini, data_fim=d_fim, estrategia=est,
                id_locacao=id_loc, status=StatusLocacao(status_str), com_gps=gps,
                com_seguro_terceiros=seguro, valor_total=v_tot
            )
            if v_tot is None:
                loc.valor_total = loc.calcular_valor_locacao()
                
            return self.locacao_dao.atualizar(loc)
        except Exception as e:
            return False, f"Erro: {e}"

    def remover_locacao(self, id_loc: int):
        return self.locacao_dao.remover(id_loc)

    # Lógica de Negócio para o Usuário Comum (Balcão)
    def criar_reserva_usuario(self, placa, data_ini_str, data_fim_str, est_str, gps, seguro):
        try:
            d_ini = datetime.strptime(data_ini_str, "%Y-%m-%d").date()
            d_fim = datetime.strptime(data_fim_str, "%Y-%m-%d").date()
            if d_ini < date.today():
                return False, "Não é possível criar reservas para datas passadas."
            if d_ini > d_fim:
                return False, "Data inicial superior à data final."
                
            veiculo = self.veiculo_dao.buscar_por_placa(placa)
            est = CalculoVIPStrategy() if est_str == "VIP" else CalculoPadraoStrategy()
            
            reserva = Locacao(veiculo=veiculo, data_inicio=d_ini, data_fim=d_fim, estrategia=est,
                              status=StatusLocacao.RESERVADO, com_gps=gps, com_seguro_terceiros=seguro)
            reserva.valor_total = reserva.calcular_valor_locacao()
            
            return self.locacao_dao.salvar(reserva)
        except Exception as e:
            return False, f"Falha na reserva: {e}"

    def efetuar_locacao(self, id_loc: int):
        loc = self.locacao_dao.buscar_por_id(id_loc)
        if not loc: 
            return False, "Locação não encontrada"
        if loc.status != StatusLocacao.RESERVADO:
            return False, "Apenas locações no status 'reservado' podem ser efetivadas."
        
        hoje = date.today()
        if loc.data_inicio != hoje:
            loc.data_inicio = hoje
            
        loc.status = StatusLocacao.LOCADO
        loc.valor_total = loc.calcular_valor_locacao()
        return self.locacao_dao.atualizar(loc)

    def efetuar_devolucao(self, id_loc: int):
        loc = self.locacao_dao.buscar_por_id(id_loc)
        if not loc: 
            return False, "Locação não encontrada.", None
        if loc.status != StatusLocacao.LOCADO:
            return False, "Só é possível devolver veículos com status 'locado'.", None
            
        hoje = date.today()
        if loc.data_inicio > hoje:
            return False, "Erro: Data de início é posterior ao dia de hoje.", None
            
        loc.data_fim = hoje
        loc.status = StatusLocacao.DEVOLVIDO
        loc.valor_total = loc.calcular_valor_locacao()
        
        sucesso, msg = self.locacao_dao.atualizar(loc)
        if sucesso:
            dias = (loc.data_fim - loc.data_inicio).days
            if dias <= 0: 
                dias = 1
            info_dev = {
                "inicio": loc.data_inicio.strftime("%d/%m/%Y"),
                "fim": loc.data_fim.strftime("%d/%m/%Y"),
                "diarias": dias,
                "total": loc.valor_total
            }
            return True, "Devolução registrada com sucesso!", info_dev
        return False, msg, None

    def efetuar_cancelamento(self, id_loc: int):
        loc = self.locacao_dao.buscar_por_id(id_loc)
        if not loc: 
            return False, "Locação não encontrada"
        if loc.status != StatusLocacao.RESERVADO:
            return False, "Somente reservas pendentes ('reservado') podem ser canceladas."
            
        loc.status = StatusLocacao.CANCELADO
        return self.locacao_dao.atualizar(loc)