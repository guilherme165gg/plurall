#!/usr/bin/env python3
"""
plurall_maestro_export.py

Exporta para CSV/Excel a lista de atividades da aba "Maestro" do Plurall
(https://plurall.net), a partir da aba "Alertas", que é onde o Plurall
mostra todas as atividades agrupadas por status:
  - Atividades que vencem em breve
  - Atividades não realizadas
  - Atividades corrigidas
  - Atividades vencidas

COMO FUNCIONA
-------------
1. O script abre uma janela real do Chromium (via Playwright) e navega até
   o Plurall.
2. VOCÊ faz login manualmente nessa janela (usuário/senha, Google, etc).
   O script nunca vê nem armazena sua senha.
3. Depois que você estiver logado e dentro do Maestro > Alertas, volte ao
   terminal e aperte ENTER. O script então lê a página e extrai as
   atividades.
4. O resultado é salvo em "atividades_plurall.csv" (e opcionalmente .xlsx).

REQUISITOS
----------
    pip install playwright pandas openpyxl
    playwright install chromium

USO
---
    python plurall_maestro_export.py

OBSERVAÇÃO IMPORTANTE
---------------------
Eu (o assistente) não tenho como abrir sua conta logada para inspecionar o
HTML real da página e cravar os seletores CSS exatos. Por isso este script
usa uma estratégia "baseada em texto": ele lê o texto visível da página e
tenta separar as atividades usando os títulos de seção que o Plurall usa
("Atividades que vencem em breve", "Atividades não realizadas", etc.) e
heurísticas de linha (disciplina, título da atividade, prazo).

Se a extração não ficar perfeita na primeira tentativa, duas opções:
  (a) rode com --dump-html para salvar o HTML bruto da página e me envie um
      trecho (ex.: de uma única atividade) para eu ajustar os seletores; ou
  (b) me chame numa sessão com o navegador conectado (Claude in Chrome) e eu
      inspeciono a página junto com você, ao vivo.
"""

import argparse
import csv
import re
import sys
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright não está instalado. Rode: pip install playwright && playwright install chromium")
    sys.exit(1)

PLURALL_URL = "https://plurall.net"

# Títulos de seção usados pelo Maestro dentro da aba Alertas.
SECTION_TITLES = [
    "Atividades que vencem em breve",
    "Atividades não realizadas",
    "Atividades corrigidas",
    "Atividades vencidas",
]


def extract_activities_from_text(full_text: str):
    """
    Estratégia baseada em texto: localiza cada título de seção conhecido e
    captura o bloco de texto até a próxima seção, depois quebra esse bloco
    em "atividades" usando heurísticas simples de linha.

    Isso é propositalmente tolerante: prefere capturar texto "cru" demais a
    perder atividades. Você pode refinar depois olhando o CSV gerado.
    """
    results = []

    # Monta um índice de onde cada seção aparece no texto.
    positions = []
    for title in SECTION_TITLES:
        for m in re.finditer(re.escape(title), full_text):
            positions.append((m.start(), title))
    positions.sort()

    if not positions:
        return results

    for i, (start, title) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(full_text)
        block = full_text[start + len(title) : end].strip()

        # Quebra o bloco em linhas não vazias.
        lines = [l.strip() for l in block.splitlines() if l.strip()]

        # Heurística: agrupa linhas em "cards" de atividade. Como não sei a
        # estrutura exata do DOM, assumo que cada atividade ocupa de 2 a 5
        # linhas curtas (disciplina / título / prazo / status) até a próxima
        # ocorrência de um padrão de disciplina ou data.
        buffer = []
        for line in lines:
            buffer.append(line)
            # Um prazo tipo "até 10/12" ou "Venceu em 10/12" costuma fechar o card.
            if re.search(r"\d{1,2}/\d{1,2}(/\d{2,4})?", line) or re.search(
                r"\bvenceu\b|\bvence\b|\bentregue\b|\bcorrigid", line, re.I
            ):
                results.append(
                    {
                        "status": title,
                        "texto_bruto": " | ".join(buffer),
                    }
                )
                buffer = []
        if buffer:
            results.append({"status": title, "texto_bruto": " | ".join(buffer)})

    return results


def main():
    parser = argparse.ArgumentParser(description="Exporta atividades do Maestro (Plurall) para CSV.")
    parser.add_argument("--output", default="atividades_plurall.csv", help="Caminho do CSV de saída.")
    parser.add_argument("--xlsx", action="store_true", help="Também salva uma cópia em .xlsx.")
    parser.add_argument("--dump-html", action="store_true", help="Salva o HTML bruto da página (debug).")
    parser.add_argument("--headless", action="store_true", help="Roda sem abrir janela visível (não recomendado para o login).")
    args = parser.parse_args()

    with sync_playwright() as p:
        # --no-sandbox é necessário porque o Codespace roda o Chromium como
        # root dentro do contêiner; --start-maximized ajuda a enxergar tudo
        # na tela do desktop virtual (VNC).
        browser = p.chromium.launch(
            headless=args.headless,
            args=["--no-sandbox", "--start-maximized"],
        )
        context = browser.new_context(no_viewport=True)
        page = context.new_page()
        page.goto(PLURALL_URL)

        print("\n== Ação necessária ==")
        print("1) Faça login normalmente na janela do navegador que abriu.")
        print("2) Entre no menu lateral > Maestro > aba Alertas (é lá que o Plurall lista todas as atividades).")
        print("3) Quando a lista de atividades estiver visível na tela, volte aqui e aperte ENTER.\n")
        input("Pressione ENTER para continuar depois de estar logado e na tela do Maestro/Alertas... ")

        # Dá um tempinho para qualquer carregamento assíncrono terminar.
        page.wait_for_timeout(2000)

        if args.dump_html:
            html_path = Path("plurall_maestro_dump.html")
            html_path.write_text(page.content(), encoding="utf-8")
            print(f"HTML salvo em {html_path.resolve()} — me envie esse arquivo (ou um trecho dele) para eu refinar os seletores.")

        full_text = page.inner_text("body")
        activities = extract_activities_from_text(full_text)

        if not activities:
            print("\nNão encontrei as seções esperadas no texto da página.")
            print("Rode novamente com --dump-html e me envie o arquivo gerado para eu ajustar o script.")
        else:
            out_path = Path(args.output)
            with out_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["status", "texto_bruto"])
                writer.writeheader()
                writer.writerows(activities)
            print(f"\n{len(activities)} atividades exportadas para {out_path.resolve()}")

            if args.xlsx:
                try:
                    import pandas as pd

                    df = pd.DataFrame(activities)
                    xlsx_path = out_path.with_suffix(".xlsx")
                    df.to_excel(xlsx_path, index=False)
                    print(f"Também salvo em {xlsx_path.resolve()}")
                except ImportError:
                    print("pandas/openpyxl não instalados — pulei a exportação em .xlsx. Rode: pip install pandas openpyxl")

        browser.close()


if __name__ == "__main__":
    main()
