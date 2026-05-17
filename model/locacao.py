from datetime import date, datetime
from enum import Enum
from .veiculo import Veiculo
from .ExcecoesPersonalizadas import DataInvalidaError
from .LocacaoStrategy import *

class StatusLocacao(Enum):
    RESERVADO = "Reservado"
    LOCADO = "Locado"
    DEVOLVIDO = "Devolvido"
    CANCELADO = "Cancelado"

class Locacao:
    def __init__(self, veiculo: Veiculo, data_inicio: date = None, data_fim: date = None, 
                 estrategia: CalculoLocacaoStrategy = None, id_locacao: int = None, 
                 status: StatusLocacao = StatusLocacao.RESERVADO, com_gps: bool = False, 
                 com_seguro_terceiros: bool = False, valor_total: float = None):
        self.__data_inicio = None
        self.__data_fim = None
        
        self.id = id_locacao
        self.veiculo = veiculo
        self.data_inicio = data_inicio if data_inicio else datetime.now().date()
        self.data_fim = data_fim
        self.estrategia = estrategia if estrategia else CalculoPadraoStrategy()
        self.status = status
        self.com_gps = com_gps
        self.com_seguro_terceiros = com_seguro_terceiros
        self.valor_total = valor_total

    @property
    def veiculo(self):
        return self.__veiculo
    
    @veiculo.setter
    def veiculo(self, obj: Veiculo):
        if obj is not None:
            self.__veiculo = obj
        else:
            raise Exception("Objeto Veículo obrigatório!!!")
        
    @property
    def data_inicio(self):
        return self.__data_inicio
    
    @data_inicio.setter
    def data_inicio(self, data_inicio: date):
        if self.data_fim is not None and data_inicio > self.data_fim:
            raise DataInvalidaError("Data de início não pode ser posterior à data de fim.")
        elif data_inicio is None:
            raise DataInvalidaError("Data de início é obrigatória!")
        self.__data_inicio = data_inicio
    
    @property
    def data_fim(self):
        return self.__data_fim
    
    @data_fim.setter
    def data_fim(self, data_fim: date):
        # CORRIGIDO AQUI: Alterado de NULL para None
        if data_fim is not None and self.data_inicio > data_fim:
            raise DataInvalidaError("Data de início não pode ser posterior à data de fim.")
        self.__data_fim = data_fim
        
    def calcular_valor_locacao(self) -> float:
        fim = self.data_fim if self.data_fim else date.today()
        dias = (fim - self.data_inicio).days
        if dias <= 0:
            dias = 1
               
        # Blindagem extra na taxa
        self.veiculo.taxa_diaria = float(self.veiculo.taxa_diaria)
        valor_base = self.estrategia.calcular_diarias(self.veiculo, dias)
        
        from .decoradores import GPSDecorator, SeguroTerceirosDecorator
        
        class WrapperLocacao:
            def __init__(self, d_in, d_out, v_base):
                self.data_inicio = d_in
                self.data_fim = d_out
                self.v_base = v_base
            def calcular_valor_locacao(self):
                return self.v_base

        instancia_decorada = WrapperLocacao(self.data_inicio, fim, valor_base)
        
        if self.com_gps:
            instancia_decorada = GPSDecorator(instancia_decorada)
        if self.com_seguro_terceiros:
            instancia_decorada = SeguroTerceirosDecorator(instancia_decorada)
            
        return float(instancia_decorada.calcular_valor_locacao())