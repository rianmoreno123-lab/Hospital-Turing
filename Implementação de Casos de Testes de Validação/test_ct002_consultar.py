import unittest
from getpass import getpass

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class TestConsultarPaciente(unittest.TestCase):

    def setUp(self):
        self.email = input("E-mail do administrador: ")
        self.senha = getpass("Senha do administrador: ")
        self.cpf = input("CPF do paciente de teste: ")

        self.driver = webdriver.Chrome()
        self.wait = WebDriverWait(self.driver, 20)

    def tearDown(self):
        self.driver.quit()

    def test_consultar_paciente(self):

        # 1. acessa a página inicial
        self.driver.get("http://127.0.0.1:5500/front/index.html")

        # 2. seleciona o perfil de admin
        perfil = self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, '[data-perfil="administrador"]')
            )
        )
        perfil.click()

        # 3. realiza o login
        self.wait.until(
            EC.visibility_of_element_located((By.ID, "email"))
        ).send_keys(self.email)

        self.driver.find_element(By.ID, "senha").send_keys(self.senha)
        self.driver.find_element(By.CLASS_NAME, "botao-entrar").click()

        # 4. aguarda a abertura da página administrativa
        self.wait.until(EC.url_contains("admin.html"))

        # 5. aguarda a tabela de pacientes carregar
        self.wait.until(
            EC.presence_of_element_located((By.ID, "lista-pacientes"))
        )

        self.wait.until(
            lambda driver: driver.find_element(
                By.ID, "lista-pacientes"
            ).text.strip() != ""
        )

        # 6. aguarda o CPF aparecer na tabela
        self.wait.until(
            lambda driver: self.cpf in driver.find_element(
                By.ID, "lista-pacientes"
            ).text
        )

        # 7. localiza a linha correspondente ao paciente
        linha = self.wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    f"//tbody[@id='lista-pacientes']//tr[contains(., '{self.cpf}')]"
                )
            )
        )

        # 8. verifica se o paciente está visível
        self.assertTrue(linha.is_displayed())

        # 9. obtém os dados do paciente
        dados = self.driver.execute_script("""
            const linha = arguments[0].cloneNode(true);

            linha.querySelectorAll('button, a').forEach(elemento => {
                elemento.remove();
            });

            return linha.innerText.trim();
        """, linha)

        # 10. verifica se o CPF está presente nos dados
        self.assertIn(self.cpf, dados)

        print("\nCT-002 APROVADO!")
        print("Paciente encontrado na listagem.")
        print("Dados do paciente:")
        print(dados)


if __name__ == "__main__":
    unittest.main(verbosity=2)
