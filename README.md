# Export de atividades do Maestro (Plurall) via GitHub Codespaces

Este projeto roda um script Playwright dentro de um Codespace, com uma
**tela gráfica virtual (noVNC)**, para que você possa logar normalmente
no Plurall (sem passar sua senha para nenhum script ou IA) e extrair a
lista de atividades da aba **Maestro → Alertas** para um CSV/Excel.

## 1. Subir isso como repositório

1. Crie um repositório novo e privado no GitHub (ex.: `plurall-export`).
2. Suba estes arquivos (`.devcontainer/devcontainer.json`, `requirements.txt`,
   `plurall_maestro_export.py`, este `README.md`) para a raiz do repositório.

## 2. Abrir o Codespace

1. No repositório, clique em **Code → Codespaces → Create codespace on main**.
2. Aguarde o build do devcontainer (ele instala Python, Playwright, Chromium
   e o ambiente de desktop virtual). Isso leva alguns minutos na primeira vez.

## 3. Abrir a tela gráfica (desktop virtual)

1. Na aba **Ports** do Codespace (painel inferior do VS Code web), procure a
   porta **6080** e clique no ícone de globo para abrir no navegador.
2. Isso abre um desktop Linux simples dentro da aba do navegador (noVNC). A
   senha, se pedida, é `vscode` (definida no `devcontainer.json` — troque por
   outra antes de usar, se quiser).

## 4. Rodar o script

No terminal do Codespace (não no desktop virtual):

```bash
python plurall_maestro_export.py --xlsx
```

Isso abre uma janela do Chromium **dentro do desktop virtual** (aba da porta
6080). Vá até essa aba:

1. Faça login no Plurall normalmente (usuário/senha, Google, etc. — tudo
   digitado por você, direto na página real do Plurall).
2. Navegue até o menu lateral → **Maestro** → aba **Alertas**.
3. Volte ao terminal e aperte **ENTER** quando a lista de atividades estiver
   visível na tela.

O script extrai o texto da página e gera:

- `atividades_plurall.csv`
- `atividades_plurall.xlsx` (por causa do `--xlsx`)

Baixe esses arquivos pelo explorador de arquivos do Codespace (botão direito
→ Download), ou rode `code atividades_plurall.csv` para abrir no editor.

## Limitações e próximos ajustes

Como ninguém (nem eu, nem o script) tem acesso prévio à sua conta logada,
a extração usa uma heurística baseada no **texto visível** da página e nos
títulos de seção que o Plurall usa ("Atividades que vencem em breve",
"Atividades não realizadas", "Atividades corrigidas", "Atividades vencidas").
Pode não separar perfeitamente disciplina/título/prazo em colunas distintas
na primeira tentativa.

Se a extração não ficar boa:

```bash
python plurall_maestro_export.py --dump-html
```

Isso salva `plurall_maestro_dump.html` com o HTML real da página — envie
esse arquivo (ou um trecho com uma atividade) para refinar os seletores do
script e deixar a extração mais precisa (colunas separadas por disciplina,
título, prazo, status).

## Segurança

- O script nunca lê, armazena ou transmite sua senha — o login é feito por
  você, manualmente, na janela real do navegador.
- A sessão fica isolada dentro do seu próprio Codespace privado.
- Revise o `devcontainer.json` e troque a senha padrão do VNC (`vscode`)
  antes de usar, especialmente se o Codespace ou a porta forem expostos
  publicamente.
