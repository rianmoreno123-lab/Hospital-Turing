import unittest
from getpass import getpass

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class TestExcluirPaciente(unittest.TestCase):

    def setUp(self):
        self.email = input("E-mail do administrador: ")
        self.senha = getpass("Senha do administrador: ")
        self.cpf = input("CPF do paciente de teste: ")

        self.driver = webdriver.Chrome()
        self.wait = WebDriverWait(self.driver, 20)

    def tearDown(self):
        self.driver.quit()

    def test_excluir_paciente(self):

        # 1. Acessa a página inicial
        self.driver.get("http://127.0.0.1:5500/front/index.html")

        # 2. Seleciona o perfil de admin
        perfil = self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, '[data-perfil="administrador"]')
            )
        )
        perfil.click()

        # 3. Realiza o login
        self.wait.until(
            EC.visibility_of_element_located((By.ID, "email"))
        ).send_keys(self.email)

        self.driver.find_element(By.ID, "senha").send_keys(self.senha)
        self.driver.find_element(By.CLASS_NAME, "botao-entrar").click()

        # 4. Aguarda a abertura da página administrativa
        self.wait.until(EC.url_contains("admin.html"))

        # 5. Aguarda a tabela de pacientes carregar
        self.wait.until(
            EC.presence_of_element_located((By.ID, "lista-pacientes"))
        )

        self.wait.until(
            lambda driver: driver.find_element(
                By.ID, "lista-pacientes"
            ).text.strip() != ""
        )

        # 6. Exibe informações para ajudar a identificar possíveis problemas
        print("\nURL atual:", self.driver.current_url)
        print("Conteúdo da tabela:")
        print(repr(
            self.driver.find_element(By.ID, "lista-pacientes").text
        ))

        # 7. Aguarda o CPF do paciente aparecer na tabela
        self.wait.until(
            lambda driver: self.cpf in driver.find_element(
                By.ID, "lista-pacientes"
            ).text
        )

        # 8. Localiza a linha correspondente ao paciente
        linha = self.wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    f"//tbody[@id='lista-pacientes']//tr[contains(., '{self.cpf}')]"
                )
            )
        )

        # 9. Localiza e clica no botão de exclusão
        botao_excluir = linha.find_element(
            By.CSS_SELECTOR,
            "button.btn-excluir"
        )

        botao_excluir.click()

        # 10. Confirma a exclusão
        alerta = self.wait.until(EC.alert_is_present())

        self.assertEqual(
            alerta.text,
            "Tem certeza que deseja excluir este paciente?"
        )

        alerta.accept()

        # 11. Aguarda a mensagem de sucesso
        alerta_sucesso = self.wait.until(EC.alert_is_present())

        self.assertEqual(
            alerta_sucesso.text,
            "Paciente excluído!"
        )

        alerta_sucesso.accept()

        # 12. Aguarda o paciente desaparecer da tabela
        self.wait.until(
            lambda driver: self.cpf not in driver.find_element(
                By.ID, "lista-pacientes"
            ).text
        )

        # 13. Exibe a mensagem de sucesso na exclusão do paciente
        print("\nCT-003 APROVADO!")
        print("Paciente excluído com sucesso.")
        print("Paciente não aparece mais na listagem.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
