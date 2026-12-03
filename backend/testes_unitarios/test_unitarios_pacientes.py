import unittest
from unittest.mock import MagicMock, patch
from datetime import date
from fastapi import HTTPException
import mysql.connector

from main import cadastrarPaciente, listarPacientes, excluirPaciente
from backend.models import PacienteSchema

class TestPacientesUnitarios(unittest.TestCase):

    def setUp(self):
        self.conexao = MagicMock()
        self.cursor = MagicMock()

        self.conexao.cursor.return_value = self.cursor

    # TU-001 - teste unitário para o cadastro do paciente
    @patch("main.conectarBanco")
    def test_cadastrar_paciente(self, mock_conectar):
        mock_conectar.return_value = self.conexao
        self.cursor.lastrowid = 101

        paciente = PacienteSchema(
            nome="Paciente Teste",
            cpf="12345678901",
            dataNascimento=date(2000, 1, 1),
            telefone="35999990000",
            endereco="Rua Teste"
        )

        resultado = cadastrarPaciente(paciente)

        esperado = {
            **paciente.model_dump(),
            "codigo": 101
        }

        self.assertEqual(resultado, esperado)
        self.cursor.execute.assert_called_once()
        self.conexao.commit.assert_called_once()
        self.cursor.close.assert_called_once()
        self.conexao.close.assert_called_once()

    # TU-002 - teste unitário para listagem dos pacientes
    @patch("main.conectarBanco")
    def test_listar_pacientes(self, mock_conectar):
        mock_conectar.return_value = self.conexao

        pacientes = [
            {
                "codigo": 101,
                "nome": "Paciente Teste",
                "cpf": "12345678901",
                "dataNascimento": date(2000, 1, 1),
                "telefone": "35999990000",
                "endereco": "Rua Teste"
            }
        ]

        self.cursor.fetchall.return_value = pacientes

        resultado = listarPacientes()

        self.assertEqual(resultado, pacientes)
        self.conexao.cursor.assert_called_once_with(dictionary=True)
        self.cursor.execute.assert_called_once()
        self.cursor.close.assert_called_once()
        self.conexao.close.assert_called_once()

    # TU-003 - teste unitário para exclusão do paciente
    @patch("main.pacienteExiste")
    @patch("main.conectarBanco")
    def test_excluir_paciente(self, mock_conectar, mock_paciente_existe):
        mock_conectar.return_value = self.conexao
        mock_paciente_existe.return_value = True

        resultado = excluirPaciente(101)

        self.assertIsNone(resultado)
        mock_paciente_existe.assert_called_once_with(self.cursor, 101)
        self.cursor.execute.assert_called_once()

        parametros = self.cursor.execute.call_args[0][1]
        self.assertEqual(parametros, (101,))

        self.conexao.commit.assert_called_once()
        self.cursor.close.assert_called_once()
        self.conexao.close.assert_called_once()

    # TU-004 - teste unitário para exclusão de paciente inexistente
    @patch("main.pacienteExiste")
    @patch("main.conectarBanco")
    def test_excluir_paciente_inexistente(self, mock_conectar, mock_paciente_existe):
        mock_conectar.return_value = self.conexao
        mock_paciente_existe.return_value = False

        with self.assertRaises(HTTPException) as erro:
            excluirPaciente(999)

        self.assertEqual(erro.exception.status_code, 404)
        self.conexao.rollback.assert_called_once()
        self.cursor.close.assert_called_once()
        self.conexao.close.assert_called_once()

    # TU-005 - teste unitário para falha de comunicação com o BD durante a exclusão do paciente
    @patch("main.pacienteExiste")
    @patch("main.conectarBanco")
    def test_erro_ao_excluir_paciente(self, mock_conectar, mock_paciente_existe):
        mock_conectar.return_value = self.conexao
        mock_paciente_existe.return_value = True

        self.cursor.execute.side_effect = mysql.connector.Error(
            "Falha simulada no banco de dados"
        )

        with self.assertRaises(HTTPException) as erro:
            excluirPaciente(101)

        self.assertEqual(erro.exception.status_code, 400)
        self.conexao.rollback.assert_called_once()
        self.cursor.close.assert_called_once()
        self.conexao.close.assert_called_once()    


if __name__ == "__main__":
    unittest.main()
