import re
import os
import csv
import time
import shutil
import pathlib
import requests
import unicodedata
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.common.action_chains import ActionChains

# ID --> #
# Class --> .
#
# Baseado em StarlightLumia/PlurallScraper (MIT License).
# Adaptações feitas aqui, para rodar em Linux/Codespaces e exportar um
# resumo de atividades em CSV/Excel:
#   - Removidos os caminhos absolutos do Windows cravados no código original
#     (usa-se ./downloads e ./plurallSubjects, relativos à pasta do projeto).
#   - Adicionado exportar_atividades_csv(), que varre as pastas criadas
#     (disciplina/conteúdo/atividade) e gera uma planilha com todas as
#     atividades encontradas.


class PlurallScraper():
    def __init__(self, email: str, password: str):
        self.DRIVER = None
        self.email = email
        self.password = password
        self.URL = "https://login.plurall.net/"

        self.subjects_names = []
        self.subjects_num = 0
        self.subjects_css_selector = []

        self.contents_css_selectors = []

        self.subjects_dict = {}

        self.current_page_content_names = []

        self.file_path = os.path.realpath(__file__)
        self.folder_path = pathlib.Path(__file__).parent.resolve()

        self.downloads_path = os.path.join(self.folder_path, "downloads")
        self.subjects_path = os.path.join(self.folder_path, "plurallSubjects")

    def setup(self, headless: bool = False):
        # Pasta de downloads, relativa ao projeto (funciona em qualquer SO).
        if not os.path.exists(self.downloads_path):
            os.mkdir(self.downloads_path)

        options = FirefoxOptions()
        options.log.level = "trace"

        if headless:
            options.add_argument("--headless")

        # Garante que o Firefox não abra os PDFs em modo preview e salve
        # direto na pasta de downloads do projeto.
        options.set_preference("browser.download.folderList", 2)
        options.set_preference("browser.download.dir", self.downloads_path)
        options.set_preference("browser.download.useDownloadDir", True)
        options.set_preference("pdfjs.disabled", True)
        options.set_preference("browser.helperApps.neverAsk.saveToDisk", "application/pdf")

        self.DRIVER = webdriver.Firefox(options=options)
        self.DRIVER.get(self.URL)
        self.DRIVER.implicitly_wait(10)

    def zoom_out(self, times):
        # A WORKING WAY TO ZOOM OUT WITH SELENIUM :D
        self.DRIVER.set_context("chrome")
        win = self.DRIVER.find_element(By.CSS_SELECTOR, "html")
        for i in range(times):
            win.send_keys(Keys.CONTROL + "-")
        self.DRIVER.set_context("content")

    def zoom_in(self, times):
        self.DRIVER.set_context("chrome")
        win = self.DRIVER.find_element(By.CSS_SELECTOR, "html")
        for i in range(times):
            win.send_keys(Keys.CONTROL + "+")
        self.DRIVER.set_context("content")

    def zoom_default(self):
        self.DRIVER.set_context("chrome")
        win = self.DRIVER.find_element(By.CSS_SELECTOR, "html")
        win.send_keys(Keys.CONTROL + "0")
        self.DRIVER.set_context("content")

    def login(self):
        """
        Preenche o formulário de login do Plurall com as credenciais
        fornecidas ao construtor (self.email / self.password).

        As credenciais nunca passam por mim (o assistente) — elas ficam só
        no seu arquivo local creds.py (fora do git, veja .gitignore) ou nas
        variáveis de ambiente que você mesmo definir.
        """
        try:
            enable_cookies_button = self.DRIVER.find_element(By.CSS_SELECTOR, 'button[class="css-14echvp exvnh5m0"]')
            enable_cookies_button.click()
        except Exception as E:
            print(E)

        email_input_field = self.DRIVER.find_element(
            By.CSS_SELECTOR, 'input.css-13hzf48[type="text"][placeholder="Nome de usuário, e-mail ou celular"]'
        )
        email_input_field.send_keys(self.email)

        password_input_field = self.DRIVER.find_element(
            By.CSS_SELECTOR, 'input.css-11qryxn[type="password"][placeholder="Digite sua senha"]'
        )
        password_input_field.send_keys(self.password)

        login_button = self.DRIVER.find_element(By.CSS_SELECTOR, 'button[class="css-3x3axm exvnh5m0"]')
        login_button.click()

        try:
            fechar_informe_email_popup = self.DRIVER.find_element(By.CSS_SELECTOR, 'button[class="css-1h90763 exvnh5m0"]')
            fechar_informe_email_popup.click()
        except Exception as E:
            print(E)

        time.sleep(5)

    def abrir_maestro(self):
        self.DRIVER.get("https://maestro.plurall.net/?utm_source=home&utm_medium=card-activities&utm_campaign=default")

        # Abrir aba disciplinas
        disciplinas = self.DRIVER.find_element(By.CSS_SELECTOR, '.tab-subjects')
        disciplinas.click()

    def name_sanitizer(self, name):
        # Django slugify function
        name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode('ascii')
        name = re.sub(r'[^\w\s-]', '', name.lower())
        return re.sub(r'[-\s]+', '-', name).strip('-_')

    def criar_pastas_materias(self, cut_subjects):
        html_element = self.DRIVER.find_element(By.CSS_SELECTOR, "html")
        subjects_list = self.DRIVER.find_element(By.CSS_SELECTOR, "div.adp-list-container")

        subjects = []

        for i in range(3):
            scroll_items = subjects_list.find_elements(By.CSS_SELECTOR, 'span[class="adp-subject-name adp-text ng-binding ng-scope"]')
            for scroll_item in scroll_items:
                if scroll_item.text not in subjects:
                    subjects.append(scroll_item.text)

            html_element.send_keys(Keys.PAGE_DOWN)
            time.sleep(2)
            # Try tweaking the sleep number if things don't go as planned

        subjects = [s for s in subjects if s != '']

        if cut_subjects > 0:
            for i in range(cut_subjects - 1):
                del (subjects[0])

        for i in range(len(subjects)):
            subjects[i] = self.name_sanitizer(subjects[i])

        self.subjects_names = subjects
        self.subjects_num = len(subjects)
        for subject_i in range(len(subjects)):
            if cut_subjects > 0:
                self.subjects_css_selector.append(f"div.adp-list-item:nth-child({cut_subjects + subject_i + 2})")
            else:
                self.subjects_css_selector.append(f"div.adp-list-item:nth-child({subject_i + 2})")

        if not os.path.exists(self.subjects_path):
            os.mkdir(self.subjects_path)

        for subject in subjects:
            subject_dir = os.path.join(self.subjects_path, subject)
            if not os.path.exists(subject_dir):
                os.mkdir(subject_dir)

        # Go back up
        for i in range(5):
            html_element.send_keys(Keys.PAGE_UP)

    def scroll_e_carregar(self, html_element, detect_load_button: bool):
        html_element.send_keys(Keys.PAGE_DOWN)
        time.sleep(1)

        if detect_load_button:
            try:
                load_more_button = self.DRIVER.find_element(By.CSS_SELECTOR, "div.layout-align-end-center:nth-child(1) > button:nth-child(1)")
                load_more_button.click()
                time.sleep(1)
            except Exception as E:
                print(E)
                print("No load button")

    def download_mp4(self, URL: str, videoname: str, path):
        file_to_save_as = os.path.join(path, f"{videoname}.mp4")
        resp = requests.get(URL)
        with open(file_to_save_as, "wb") as f:
            f.write(resp.content)

    def esperar_download(self):
        seconds = 0
        timeout = 20
        dl_wait = True
        while dl_wait and seconds < timeout:
            time.sleep(1)
            dl_wait = False
            for fname in os.listdir(self.downloads_path):
                if fname.endswith('.crdownload') or fname.endswith('.part'):
                    dl_wait = True
            seconds += 1
        return seconds

    def criar_pastas_conteudos_materias(self, max_number_of_pages):
        self.current_page_content_names = []

        for i in range(self.subjects_num):
            self.current_page_content_names = []
            current_subject = self.DRIVER.find_element(By.CSS_SELECTOR, self.subjects_css_selector[i])
            current_subject_name = self.subjects_names[i]
            current_subject.click()

            contents_num = 0
            html_element = self.DRIVER.find_element(By.CSS_SELECTOR, 'html')
            for i in range(max_number_of_pages):
                contents_titles_divs = self.DRIVER.find_elements(By.CSS_SELECTOR, 'div[class="list-title layout-column flex-auto"]')
                for content_title in contents_titles_divs:
                    content_name = content_title.find_element(By.CSS_SELECTOR, 'div[class="ng-binding"]').text
                    content_name = self.name_sanitizer(content_name)
                    if content_name not in self.current_page_content_names:
                        self.current_page_content_names.append(content_name)

                self.scroll_e_carregar(html_element=html_element, detect_load_button=True)

            self.current_page_content_names = [name for name in self.current_page_content_names if name != '']
            contents_num = len(self.current_page_content_names)

            for content_name in self.current_page_content_names:
                content_dir = os.path.join(self.subjects_path, current_subject_name, content_name)
                if not os.path.exists(content_dir):
                    os.mkdir(content_dir)

            contents_css_selector = []
            for i in range(contents_num):
                contents_css_selector.append(f'.adp-list-container > div:nth-child({i + 3})')

            for content_i in range(contents_num):
                current_content_selector = contents_css_selector[content_i]
                current_content_name = self.current_page_content_names[content_i]

                content_button = self.DRIVER.find_element(By.CSS_SELECTOR, current_content_selector)
                content_button.click()

                sub_contents_names = []

                for page in range(max_number_of_pages):
                    html_element = self.DRIVER.find_element(By.CSS_SELECTOR, 'html')

                    sub_contents = self.DRIVER.find_elements(By.CSS_SELECTOR, 'div.cm-box-activity-student')
                    for s_c in sub_contents:
                        sub_contents_name = s_c.find_element(By.CSS_SELECTOR, 'div[class="cm-activity-title ng-binding"]').text
                        if self.name_sanitizer(sub_contents_name) not in sub_contents_names:
                            sub_contents_names.append(self.name_sanitizer(sub_contents_name))

                    self.scroll_e_carregar(html_element=html_element, detect_load_button=False)

                sub_contents_names = [s_c for s_c in sub_contents_names if s_c != '']
                sub_contents_num = len(sub_contents_names)

                for s_c_i in range(sub_contents_num):
                    sub_contents_names[s_c_i] = self.name_sanitizer(sub_contents_names[s_c_i])

                for s_c in sub_contents_names:
                    sub_dir = os.path.join(self.subjects_path, current_subject_name, current_content_name, s_c)
                    if not os.path.exists(sub_dir):
                        os.mkdir(sub_dir)

                sub_contents_selector = []
                for i in range(sub_contents_num):
                    sub_contents_selector.append(f'div.cm-box-activity-student:nth-child({i + 2})')

                for i in range(sub_contents_num):
                    self.DRIVER.find_element(By.CSS_SELECTOR, sub_contents_selector[i]).click()
                    current_subcontent_name = sub_contents_names[i]
                    time.sleep(2)
                    self.DRIVER.refresh()
                    time.sleep(5)
                    print(f"clicked on --> {current_subcontent_name}")

                    subcontent_dir = os.path.join(self.subjects_path, current_subject_name, current_content_name, current_subcontent_name)
                    screenshot_path = os.path.join(subcontent_dir, f"{self.name_sanitizer(current_content_name)}.png")

                    if not os.path.exists(screenshot_path):
                        print("Going to take screenshot")
                        self.zoom_out(4)
                        time.sleep(1)
                        self.DRIVER.save_full_page_screenshot(screenshot_path)
                        print(f"TOOK SCREENSHOT OF {self.name_sanitizer(current_subcontent_name)}")
                        self.zoom_default()
                        time.sleep(1)
                    else:
                        print("DID NOT TAKE SCREENSHOT")

                    self.zoom_default()

                    # Get any downloadable files from page
                    subcontent_files = []
                    try:
                        self.DRIVER.switch_to.frame(self.DRIVER.find_element(By.CSS_SELECTOR, '#activityTemplate'))
                        self.zoom_out(6)
                        subcontent_files = self.DRIVER.find_elements(By.CSS_SELECTOR, 'a[class="text_link ng-binding"]')
                        true_file_names = []
                        for file in subcontent_files:
                            if file.get_attribute('download') != '':
                                if file.get_attribute('download').endswith("mp4"):
                                    self.download_mp4(
                                        URL=file.get_attribute('href'),
                                        videoname=self.name_sanitizer(file.text),
                                        path=subcontent_dir,
                                    )
                                else:
                                    true_file_names.append(file.get_attribute('download'))
                                    file.click()

                        self.esperar_download()
                        for file_i in range(len(subcontent_files)):
                            filename, file_extension = os.path.splitext(str(true_file_names[file_i]))
                            actual_file = os.path.join(self.downloads_path, f"{filename}{file_extension}")
                            actual_dst = os.path.join(
                                subcontent_dir,
                                f"{self.name_sanitizer(subcontent_files[file_i].text)}{file_extension}",
                            )
                            print(f"FILE --> {actual_file}")
                            print(f"DST --> {actual_dst}")

                            if os.path.exists(actual_file) and not os.path.exists(actual_dst):
                                shutil.copy(actual_file, actual_dst)

                        self.zoom_default()
                        self.DRIVER.switch_to.default_content()

                        try:
                            time.sleep(1)
                            for i in range(5):
                                self.DRIVER.switch_to.window(self.DRIVER.window_handles[1])
                                self.DRIVER.close()
                            self.DRIVER.switch_to.window(self.DRIVER.window_handles[0])
                        except Exception as E:
                            print(E)

                    except Exception as E:
                        self.DRIVER.switch_to.default_content()
                        self.zoom_default()
                        print(E)

                    go_back_button = self.DRIVER.find_element(By.CSS_SELECTOR, '.md-icon-button')
                    go_back_button.click()
                    time.sleep(1)

                time.sleep(1)
                go_back_button = self.DRIVER.find_element(By.CSS_SELECTOR, '.md-icon-button')
                go_back_button.click()
                time.sleep(1)

            go_back_button = self.DRIVER.find_element(By.CSS_SELECTOR, '.md-icon-button')
            go_back_button.click()
            time.sleep(1)

    def filtrar_todas(self):
        filtro_button = self.DRIVER.find_element(By.CSS_SELECTOR, '.activity-status')
        filtro_button.click()

        opcao_todas = self.DRIVER.find_element(By.CSS_SELECTOR, '#select_option_4')
        opcao_todas.click()

    def exportar_atividades_csv(self, output_name: str = "atividades_plurall"):
        """
        Varre a árvore de pastas criada por criar_pastas_materias() e
        criar_pastas_conteudos_materias() (disciplina/conteúdo/atividade) e
        gera uma planilha (CSV e, se pandas/openpyxl estiverem disponíveis,
        também .xlsx) com uma linha por atividade encontrada.
        """
        rows = []

        if not os.path.exists(self.subjects_path):
            print(f"Pasta {self.subjects_path} não existe — rode criar_pastas_materias() e "
                  f"criar_pastas_conteudos_materias() antes de exportar.")
            return

        for subject in sorted(os.listdir(self.subjects_path)):
            subject_dir = os.path.join(self.subjects_path, subject)
            if not os.path.isdir(subject_dir):
                continue

            contents = sorted(os.listdir(subject_dir))
            if not contents:
                rows.append({"disciplina": subject, "conteudo": "", "atividade": ""})
                continue

            for content in contents:
                content_dir = os.path.join(subject_dir, content)
                if not os.path.isdir(content_dir):
                    continue

                activities = sorted(os.listdir(content_dir))
                if not activities:
                    rows.append({"disciplina": subject, "conteudo": content, "atividade": ""})
                    continue

                for activity in activities:
                    activity_dir = os.path.join(content_dir, activity)
                    if os.path.isdir(activity_dir):
                        rows.append({"disciplina": subject, "conteudo": content, "atividade": activity})

        csv_path = os.path.join(self.folder_path, f"{output_name}.csv")
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["disciplina", "conteudo", "atividade"])
            writer.writeheader()
            writer.writerows(rows)
        print(f"{len(rows)} atividades exportadas para {csv_path}")

        try:
            import pandas as pd

            df = pd.DataFrame(rows)
            xlsx_path = os.path.join(self.folder_path, f"{output_name}.xlsx")
            df.to_excel(xlsx_path, index=False)
            print(f"Também salvo em {xlsx_path}")
        except ImportError:
            print("pandas/openpyxl não instalados — pulei a exportação em .xlsx. "
                  "Rode: pip install pandas openpyxl")

    def close(self):
        self.DRIVER.close()


if __name__ == "__main__":
    pass
