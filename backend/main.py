from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
from backend.database import conectarBanco
from backend.models import (
    PacienteSchema,
    PacienteResponse,
    ParticipacaoAtendimentoSchema,
    ParticipacaoAtualizarSchema,
    ParticipacaoAtendimentoResponse,
    LoginSchema,
)

app = FastAPI(title="Hospital-Turing API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Funções auxiliares de consulta e verificação

def pacienteExiste(cursor, codigoPaciente: int) -> bool:
    """verifica se o paciente existe no banco"""
    cursor.execute("SELECT Codigo FROM Paciente WHERE Codigo = %s", (codigoPaciente,))
    return cursor.fetchone() is not None


def atendimentoExiste(cursor, codAtendimento: int) -> bool:
    """verifica se o atendimento existe no banco"""
    cursor.execute("SELECT Codigo FROM Atendimento WHERE Codigo = %s", (codAtendimento,))
    return cursor.fetchone() is not None


def funcionarioExiste(cursor, codFuncionario: int) -> bool:
    """verifica se o funcionário existe no banco"""
    cursor.execute("SELECT Codigo FROM Funcionario WHERE Codigo = %s", (codFuncionario,))
    return cursor.fetchone() is not None


def participacaoExiste(cursor, codAtendimento: int, codFuncionario: int) -> bool:
    """verifica se o funcionário já está vinculado ao atendimento"""
    sql = """
        SELECT CodAtendimento
        FROM AtendimentoFuncionario
        WHERE CodAtendimento = %s AND CodFuncionario = %s
    """
    cursor.execute(sql, (codAtendimento, codFuncionario))
    return cursor.fetchone() is not None


def buscarParticipacaoDetalhada(cursor, codAtendimento: int, codFuncionario: int):
    """busca dados combinados de atendimento, participação e funcionário"""
    sql = """
        SELECT
            af.CodAtendimento AS codAtendimento,
            af.CodFuncionario AS codFuncionario,
            af.PapelNoAtendimento AS papelNoAtendimento,
            af.HorasTrabalhadas AS horasTrabalhadas,
            f.Nome AS nomeFuncionario,
            f.Cargo AS cargoFuncionario,
            f.Especialidade AS especialidadeFuncionario,
            a.Status AS statusAtendimento,
            a.Descricao AS descricaoAtendimento
        FROM AtendimentoFuncionario af
        INNER JOIN Atendimento a ON a.Codigo = af.CodAtendimento
        INNER JOIN Funcionario f ON f.Codigo = af.CodFuncionario
        WHERE af.CodAtendimento = %s AND af.CodFuncionario = %s
    """
    cursor.execute(sql, (codAtendimento, codFuncionario))
    return cursor.fetchone()

# Rotas CRUD de Paciente

@app.post("/pacientes", response_model=PacienteResponse, status_code=status.HTTP_201_CREATED)
def cadastrarPaciente(paciente: PacienteSchema):
    """cadastra um novo paciente"""
    conexao = conectarBanco()
    cursor = conexao.cursor()
    try:
        sql = """
            INSERT INTO Paciente (Nome, CPF, DataNascimento, Telefone, Endereco)
            VALUES (%s, %s, %s, %s, %s)
        """
        valores = (
            paciente.nome,
            paciente.cpf,
            paciente.dataNascimento,
            paciente.telefone,
            paciente.endereco
        )
        cursor.execute(sql, valores)
        conexao.commit()

        codigoGerado = cursor.lastrowid
        return {**paciente.model_dump(), "codigo": codigoGerado}
    except mysql.connector.Error as erro:
        conexao.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao cadastrar paciente: {erro}"
        )
    finally:
        cursor.close()
        conexao.close()


@app.get("/pacientes", response_model=list[PacienteResponse])
def listarPacientes():
    """lista todos os pacientes"""
    conexao = conectarBanco()
    cursor = conexao.cursor(dictionary=True)
    try:
        sql = """
            SELECT
                Codigo AS codigo,
                Nome AS nome,
                CPF AS cpf,
                DataNascimento AS dataNascimento,
                Telefone AS telefone,
                Endereco AS endereco
            FROM Paciente
        """
        cursor.execute(sql)
        return cursor.fetchall()
    finally:
        cursor.close()
        conexao.close()


@app.put("/pacientes/{codigoPaciente}", response_model=PacienteResponse)
def alterarPaciente(codigoPaciente: int, paciente: PacienteSchema):
    """atualiza os dados de um paciente"""
    conexao = conectarBanco()
    cursor = conexao.cursor(dictionary=True)
    try:
        if not pacienteExiste(cursor, codigoPaciente):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paciente não encontrado.")

        sql = """
            UPDATE Paciente
            SET Nome = %s, CPF = %s, DataNascimento = %s, Telefone = %s, Endereco = %s
            WHERE Codigo = %s
        """
        valores = (
            paciente.nome,
            paciente.cpf,
            paciente.dataNascimento,
            paciente.telefone,
            paciente.endereco,
            codigoPaciente
        )
        cursor.execute(sql, valores)
        conexao.commit()

        return {**paciente.model_dump(), "codigo": codigoPaciente}
    except HTTPException:
        conexao.rollback()
        raise
    except mysql.connector.Error as erro:
        conexao.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Erro ao atualizar: {erro}")
    finally:
        cursor.close()
        conexao.close()


@app.delete("/pacientes/{codigoPaciente}", status_code=status.HTTP_204_NO_CONTENT)
def excluirPaciente(codigoPaciente: int):
    """remove um paciente pelo código"""
    conexao = conectarBanco()
    cursor = conexao.cursor()
    try:
        if not pacienteExiste(cursor, codigoPaciente):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paciente não encontrado.")

        cursor.execute("DELETE FROM Paciente WHERE Codigo = %s", (codigoPaciente,))
        conexao.commit()
        return None
    except HTTPException:
        conexao.rollback()
        raise
    except mysql.connector.Error as erro:
        conexao.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Erro ao excluir paciente: {erro}")
    finally:
        cursor.close()
        conexao.close()


#rota PARA FAZER LOGINNNN
@app.post("/login")
def login(dados: LoginSchema):
    conexao = conectarBanco()
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT nome, cargo FROM Usuario WHERE email = %s AND senha = %s",
            (dados.email, dados.senha),
        )
        usuario = cursor.fetchone()
        if not usuario:
            raise HTTPException(status_code=401, detail="E-mail ou senha incorretos.")
        if usuario["cargo"] != dados.cargo:
            raise HTTPException(status_code=403, detail="Este usuário não tem acesso a esse perfil.")
        return usuario
    except mysql.connector.Error as erro:
        raise HTTPException(status_code=500, detail=f"Erro no banco: {erro}")
    finally:
        cursor.close()
        conexao.close()


#Rota para conseguir obter o nome do usuario e exibi-lo na tela inicial 
@app.get("/usuarios/{email}")
def buscarUsuario(email: str):
    """retorna nome e cargo de um usuário pelo e-mail"""
    conexao = conectarBanco()
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT nome, cargo FROM Usuario WHERE email = %s",
            (email,),
        )
        usuario = cursor.fetchone()
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuário não encontrado.")
        return usuario
    except mysql.connector.Error as erro:
        raise HTTPException(status_code=500, detail=f"Erro no banco: {erro}")
    finally:
        cursor.close()
        conexao.close()


# Rotas CRUD de Participação no Atendimento (3 tabelas)

@app.post(
    "/participacoes-atendimento",
    response_model=ParticipacaoAtendimentoResponse,
    status_code=status.HTTP_201_CREATED
)
def cadastrarParticipacao(participacao: ParticipacaoAtendimentoSchema):
    """vincula um funcionário a um atendimento"""
    conexao = conectarBanco()
    cursor = conexao.cursor(dictionary=True)
    try:
        if not atendimentoExiste(cursor, participacao.codAtendimento):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Atendimento não encontrado.")

        if not funcionarioExiste(cursor, participacao.codFuncionario):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Funcionário não encontrado.")

        if participacaoExiste(cursor, participacao.codAtendimento, participacao.codFuncionario):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Funcionário já vinculado a este atendimento."
            )

        sqlInsert = """
            INSERT INTO AtendimentoFuncionario
                (CodAtendimento, CodFuncionario, PapelNoAtendimento, HorasTrabalhadas)
            VALUES (%s, %s, %s, %s)
        """
        valores = (
            participacao.codAtendimento,
            participacao.codFuncionario,
            participacao.papelNoAtendimento,
            participacao.horasTrabalhadas
        )
        cursor.execute(sqlInsert, valores)
        conexao.commit()

        return buscarParticipacaoDetalhada(
            cursor,
            participacao.codAtendimento,
            participacao.codFuncionario
        )
    except HTTPException:
        conexao.rollback()
        raise
    except mysql.connector.Error as erro:
        conexao.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao cadastrar participação: {erro}"
        )
    finally:
        cursor.close()
        conexao.close()


@app.get(
    "/participacoes-atendimento",
    response_model=list[ParticipacaoAtendimentoResponse]
)
def listarParticipacoes():
    """lista todas as participações com dados das três tabelas"""
    conexao = conectarBanco()
    cursor = conexao.cursor(dictionary=True)
    try:
        sql = """
            SELECT
                af.CodAtendimento AS codAtendimento,
                af.CodFuncionario AS codFuncionario,
                af.PapelNoAtendimento AS papelNoAtendimento,
                af.HorasTrabalhadas AS horasTrabalhadas,
                f.Nome AS nomeFuncionario,
                f.Cargo AS cargoFuncionario,
                f.Especialidade AS especialidadeFuncionario,
                a.Status AS statusAtendimento,
                a.Descricao AS descricaoAtendimento
            FROM AtendimentoFuncionario af
            INNER JOIN Atendimento a ON a.Codigo = af.CodAtendimento
            INNER JOIN Funcionario f ON f.Codigo = af.CodFuncionario
            ORDER BY af.CodAtendimento DESC, af.CodFuncionario ASC
        """
        cursor.execute(sql)
        return cursor.fetchall()
    finally:
        cursor.close()
        conexao.close()


@app.put(
    "/participacoes-atendimento/{codAtendimento}/{codFuncionario}",
    response_model=ParticipacaoAtendimentoResponse
)
def alterarParticipacao(
    codAtendimento: int,
    codFuncionario: int,
    dadosAtualizados: ParticipacaoAtualizarSchema
):
    """atualiza o papel e as horas trabalhadas da participação"""
    conexao = conectarBanco()
    cursor = conexao.cursor(dictionary=True)
    try:
        if not participacaoExiste(cursor, codAtendimento, codFuncionario):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Participação no atendimento não encontrada."
            )

        sqlUpdate = """
            UPDATE AtendimentoFuncionario
            SET PapelNoAtendimento = %s, HorasTrabalhadas = %s
            WHERE CodAtendimento = %s AND CodFuncionario = %s
        """
        valores = (
            dadosAtualizados.papelNoAtendimento,
            dadosAtualizados.horasTrabalhadas,
            codAtendimento,
            codFuncionario
        )
        cursor.execute(sqlUpdate, valores)
        conexao.commit()

        return buscarParticipacaoDetalhada(cursor, codAtendimento, codFuncionario)
    except HTTPException:
        conexao.rollback()
        raise
    except mysql.connector.Error as erro:
        conexao.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao atualizar participação: {erro}"
        )
    finally:
        cursor.close()
        conexao.close()


@app.delete(
    "/participacoes-atendimento/{codAtendimento}/{codFuncionario}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluirParticipacao(codAtendimento: int, codFuncionario: int):
    """remove o vínculo entre funcionário e atendimento"""
    conexao = conectarBanco()
    cursor = conexao.cursor()
    try:
        if not participacaoExiste(cursor, codAtendimento, codFuncionario):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Participação no atendimento não encontrada."
            )

        sqlDelete = """
            DELETE FROM AtendimentoFuncionario
            WHERE CodAtendimento = %s AND CodFuncionario = %s
        """
        cursor.execute(sqlDelete, (codAtendimento, codFuncionario))
        conexao.commit()
        return None
    except HTTPException:
        conexao.rollback()
        raise
    except mysql.connector.Error as erro:
        conexao.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao excluir participação: {erro}"
        )
    finally:
        cursor.close()
        conexao.close()