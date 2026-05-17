import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dao.db_config import DatabaseConfig
from dao.generic_dao import GenericDAO
from dao.veiculo_dao import VeiculoDAO
from model.locacao import Locacao, StatusLocacao
from model.LocacaoStrategy import CalculoPadraoStrategy, CalculoVIPStrategy
from model.veiculo import VeiculoFactory, Categoria

class LocacaoDAO(GenericDAO):
    def __init__(self):
        self.conexao = DatabaseConfig.get_connection()
        self.veiculo_dao = VeiculoDAO()

    def salvar(self, objeto_locacao: Locacao):
        if not self.conexao:
            return False, "Sem conexão com o BD"
        try:
            cursor = self.conexao.cursor()
            query = """INSERT INTO tb_locacoes 
            (loc_vei_placa, loc_data_inicio, loc_data_fim, loc_status, loc_estrategia, loc_com_gps, loc_com_seguro_terceiros, loc_valor_total) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING loc_id"""
            
            est_str = "VIP" if isinstance(objeto_locacao.estrategia, CalculoVIPStrategy) else "PADRAO"
            
            cursor.execute(query, (
                objeto_locacao.veiculo.placa,
                objeto_locacao.data_inicio,
                objeto_locacao.data_fim,
                objeto_locacao.status.value,
                est_str,
                objeto_locacao.com_gps,
                objeto_locacao.com_seguro_terceiros,
                objeto_locacao.valor_total
            ))
            objeto_locacao.id = cursor.fetchone()[0]
            self.conexao.commit()
            return True, "Locação registrada com sucesso!"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao registrar locação: {e}"
        finally:
            if cursor: cursor.close()

    def listar_todos(self):
        if not self.conexao: return []
        try:
            cursor = self.conexao.cursor()
            query = "SELECT loc_id, loc_vei_placa, loc_data_inicio, loc_data_fim, loc_status, loc_estrategia, loc_com_gps, loc_com_seguro_terceiros, loc_valor_total FROM tb_locacoes ORDER BY loc_id DESC"
            cursor.execute(query)
            linhas = cursor.fetchall()
            locacoes = []
            for r in linhas:
                v = self.veiculo_dao.buscar_por_placa(r[1])
                est = CalculoVIPStrategy() if r[5] == "VIP" else CalculoPadraoStrategy()
                loc = Locacao(
                    veiculo=v, data_inicio=r[2], data_fim=r[3], estrategia=est,
                    id_locacao=r[0], status=StatusLocacao(r[4]), com_gps=r[6],
                    com_seguro_terceiros=r[7], valor_total=float(r[8]) if r[8] else None
                )
                locacoes.append(loc)
            return locacoes
        except Exception as e:
            print(f"Erro ao listar locações: {e}")
            return []
        finally:
            if cursor: cursor.close()

    def buscar_por_id(self, id_locacao: int):
        if not self.conexao: return None
        try:
            cursor = self.conexao.cursor()
            query = "SELECT loc_id, loc_vei_placa, loc_data_inicio, loc_data_fim, loc_status, loc_estrategia, loc_com_gps, loc_com_seguro_terceiros, loc_valor_total FROM tb_locacoes WHERE loc_id = %s"
            cursor.execute(query, (id_locacao,))
            r = cursor.fetchone()
            if r:
                v = self.veiculo_dao.buscar_por_placa(r[1])
                est = CalculoVIPStrategy() if r[5] == "VIP" else CalculoPadraoStrategy()
                return Locacao(
                    veiculo=v, data_inicio=r[2], data_fim=r[3], estrategia=est,
                    id_locacao=r[0], status=StatusLocacao(r[4]), com_gps=r[6],
                    com_seguro_terceiros=r[7], valor_total=float(r[8]) if r[8] else None
                )
            return None
        except Exception as e:
            print(f"Erro ao buscar locação por ID: {e}")
            return None
        finally:
            if cursor: cursor.close()

    def remover(self, id_objeto: int):
        if not self.conexao: return False, "Sem conexão com o BD"
        try:
            cursor = self.conexao.cursor()
            query = "DELETE FROM tb_locacoes WHERE loc_id = %s"
            cursor.execute(query, (id_objeto,))
            self.conexao.commit()
            return True, "Locação removida com sucesso!"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao remover locação: {e}"
        finally:
            if cursor: cursor.close()

    def atualizar(self, objeto_locacao: Locacao):
        if not self.conexao: return False, "Sem conexão com o BD"
        try:
            cursor = self.conexao.cursor()
            query = """UPDATE tb_locacoes SET 
            loc_vei_placa=%s, loc_data_inicio=%s, loc_data_fim=%s, loc_status=%s, 
            loc_estrategia=%s, loc_com_gps=%s, loc_com_seguro_terceiros=%s, loc_valor_total=%s 
            WHERE loc_id=%s"""
            est_str = "VIP" if isinstance(objeto_locacao.estrategia, CalculoVIPStrategy) else "PADRAO"
            cursor.execute(query, (
                objeto_locacao.veiculo.placa,
                objeto_locacao.data_inicio,
                objeto_locacao.data_fim,
                objeto_locacao.status.value,
                est_str,
                objeto_locacao.com_gps,
                objeto_locacao.com_seguro_terceiros,
                objeto_locacao.valor_total,
                objeto_locacao.id
            ))
            self.conexao.commit()
            return True, "Locação atualizada com sucesso!"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao atualizar locação: {e}"
        finally:
            if cursor: cursor.close()

    def buscar_veiculos_disponiveis(self, data_inicio, data_fim, categoria_str):
        if not self.conexao: return []
        try:
            cursor = self.conexao.cursor()
            query = """
                SELECT vei_tipo, vei_placa, vei_categoria, vei_taxa_diaria 
                FROM tb_veiculos 
                WHERE vei_categoria = %s 
                AND vei_placa NOT IN (
                    SELECT loc_vei_placa 
                    FROM tb_locacoes 
                    WHERE loc_status IN ('reservado', 'locado') 
                    AND NOT (loc_data_fim < %s OR loc_data_inicio > %s)
                )
            """
            cursor.execute(query, (categoria_str, data_inicio, data_fim))
            linhas = cursor.fetchall()
            veiculos = []
            for r in linhas:
                veiculos.append(VeiculoFactory.criar_veiculo(r[0], r[1], Categoria[r[2]], float(r[3])))
            return veiculos
        except Exception as e:
            print(f"Erro ao buscar veículos disponíveis: {e}")
            return []
        finally:
            if cursor: cursor.close()