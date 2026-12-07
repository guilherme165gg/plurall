import os
from plurallScraper import PlurallScraper

# Use argparse later on
# With argparse also let the user setup how many seconds wait between scrolls

# Credenciais: crie um arquivo creds.py (copie creds_example.py) com
#   email = "seu-email-ou-usuario"
#   password = "sua-senha"
# creds.py já está no .gitignore, então ele nunca é commitado.
#
# Se preferir não guardar a senha em arquivo nenhum, defina as variáveis de
# ambiente PLURALL_EMAIL e PLURALL_PASSWORD antes de rodar (ver README).

try:
    from creds import email, password
except ImportError:
    email = os.environ.get("PLURALL_EMAIL")
    password = os.environ.get("PLURALL_PASSWORD")

    if not email or not password:
        raise SystemExit(
            "Nenhuma credencial encontrada. Crie um creds.py (veja creds_example.py) "
            "ou defina PLURALL_EMAIL e PLURALL_PASSWORD como variáveis de ambiente."
        )


def main_func():
    mainScraper = PlurallScraper(email=email, password=password)
    mainScraper.setup()
    mainScraper.login()
    mainScraper.abrir_maestro()
    mainScraper.criar_pastas_materias(cut_subjects=10)
    mainScraper.criar_pastas_conteudos_materias(max_number_of_pages=6)
    mainScraper.exportar_atividades_csv()

    mainScraper.close()


if __name__ == "__main__":
    main_func()
