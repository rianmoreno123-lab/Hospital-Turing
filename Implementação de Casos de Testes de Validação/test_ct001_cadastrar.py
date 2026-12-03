import unittest
import time
import random
from getpass import getpass

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class TestCadastrarPaciente(unittest.TestCase):

    def setUp(self):
        self.email = input("E-mail do administrador: ")
        self.senha = getpass("Senha do administrador: ")

        self.driver = webdriver.Chrome()
        self.wait = WebDriverWait(self.driver, 15)

    def tearDown(self):
        self.driver.quit()

    def gerar_cpf_teste(self):
        numeros = [random.randint(0, 9) for _ in range(9)]

        for peso in (10, 11):
            soma = sum(
                numero * (peso - i)
                for i, numero in enumerate(numeros)
            )

            digito = (soma * 10) % 11
            numeros.append(0 if digito == 10 else digito)

        return ''.join(map(str, numeros))

    def test_cadastrar_paciente(self):

        # 1. Acessa a página inicial
        self.driver.get(
            "http://127.0.0.1:5500/front/index.html"
        )

        # 2. Seleciona o perfil de admin
        perfil = self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, '[data-perfil="administrador"]')
            )
        )
        perfil.click()

        # 3. Preenche os dados de login
        self.driver.find_element(By.ID, "email").send_keys(
            self.email
        )

        self.driver.find_element(By.ID, "senha").send_keys(
            self.senha
        )

        self.driver.find_element(
            By.CLASS_NAME, "botao-entrar"
        ).click()

        # 4. Aguarda o acesso ao painel do admin
        self.wait.until(
            EC.url_contains("admin.html")
        )

        # 5. Abre o formulário de cadastro
        botao_novo = self.wait.until(
            EC.element_to_be_clickable(
                (By.ID, "btn-novo-paciente")
            )
        )
        botao_novo.click()

        # 6. Preenche os dados do paciente
        nome = "Paciente Teste Selenium"

        cpf = self.gerar_cpf_teste()

        self.driver.find_element(
            By.ID, "p-nome"
        ).send_keys(nome)

        self.driver.find_element(
            By.ID, "p-cpf"
        ).send_keys(cpf)

        self.driver.find_element(
            By.ID, "p-dataNascimento"
        ).send_keys("2000-05-15")

        self.driver.find_element(
            By.ID, "p-telefone"
        ).send_keys("35999990000")

        self.driver.find_element(
            By.ID, "p-endereco"
        ).send_keys("Rua Teste Selenium")

        # 7. Confirma cadastro
        self.driver.find_element(
            By.CSS_SELECTOR, "#form-paciente button[type='submit']"
        ).click()

        # 8. Verifica a mensagem de sucesso
        alerta = self.wait.until(EC.alert_is_present())

        mensagem = alerta.text

        self.assertEqual(
            mensagem,
            "Paciente salvo com sucesso!"
        )

        alerta.accept()

        # 9. Verifica se o paciente aparece na tabela
        linha = self.wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    f"//tr[contains(., '{nome}') and contains(., '{cpf}')]"
                )
            )
        )

        self.assertTrue(linha.is_displayed())

        print("\nCT-001 APROVADO!")
        print("Paciente cadastrado e exibido na listagem.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
