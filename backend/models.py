from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class PacienteSchema(BaseModel):
    """dados de entrada pra criar ou atualizar um paciente"""
    nome: str = Field(..., max_length=100)
    cpf: str = Field(..., min_length=11, max_length=11)
    dataNascimento: date
    telefone: Optional[str] = Field(None, max_length=15)
    endereco: Optional[str] = Field(None, max_length=200)


class PacienteResponse(PacienteSchema):
    """dados retornados pela API ao consultar ou salvar um paciente"""
    codigo: int

    class Config:
        from_attributes = True


class ParticipacaoAtendimentoSchema(BaseModel):
    """dados de entrada pra vincular um funcionário a um atendimento"""
    codAtendimento: int = Field(..., gt=0)
    codFuncionario: int = Field(..., gt=0)
    papelNoAtendimento: str = Field(..., min_length=2, max_length=80)
    horasTrabalhadas: float = Field(..., ge=0)


class ParticipacaoAtualizarSchema(BaseModel):
    """dados editáveis da participação na tabela associativa"""
    papelNoAtendimento: str = Field(..., min_length=2, max_length=80)
    horasTrabalhadas: float = Field(..., ge=0)


class ParticipacaoAtendimentoResponse(ParticipacaoAtendimentoSchema):
    """retorno reunindo dados de Atendimento, AtendimentoFuncionario e Funcionario"""
    nomeFuncionario: str
    cargoFuncionario: str
    especialidadeFuncionario: Optional[str] = None
    statusAtendimento: str
    descricaoAtendimento: Optional[str] = None


    class Config:
        from_attributes = True



class LoginSchema(BaseModel):
    email: str
    senha: str
    cargo: str