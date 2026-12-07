# PlurallScraper (adaptado para GitHub Codespaces)

Script que entra na aba **Maestro** do Plurall, percorre disciplina por
disciplina, cria uma pasta para cada conteúdo/atividade, baixa arquivos
anexados, tira um screenshot de cada atividade e, ao final, gera uma
**planilha (CSV/Excel) com todas as atividades encontradas**.

Baseado no projeto [StarlightLumia/PlurallScraper](https://github.com/StarlightLumia/PlurallScraper)
(MIT License — veja `LICENSE`). Adaptações feitas nesta cópia:

- Removidos os caminhos absolutos do Windows cravados no script original
  (`C:\Users\stardust\...`), que impediam o código de rodar em qualquer
  outro computador ou sistema operacional. Agora tudo é relativo à pasta
  do projeto (`./downloads`, `./plurallSubjects`).
- Adicionado `exportar_atividades_csv()` em `plurallScraper.py`: depois de
  mapear as disciplinas e conteúdos, gera `atividades_plurall.csv` (e
  `.xlsx`, se `pandas`/`openpyxl` estiverem instalados) com uma linha por
  atividade: disciplina, conteúdo e nome da atividade.
- Credenciais fora do código: ficam em `creds.py` (que está no
  `.gitignore`, nunca vai para o GitHub) ou em variáveis de ambiente.
- Devcontainer com **desktop virtual (noVNC)**, para você ver o Firefox
  abrindo e acompanhar o scraper rodando dentro do Codespace.

## ⚠️ Sobre colocar sua senha no script

Este scraper usa Selenium para **digitar seu usuário e senha automaticamente**
no formulário de login do Plurall — isso é diferente de um login manual.
Pontos importantes antes de usar:

- Suas credenciais ficam só no seu `creds.py` local (git-ignorado) ou em
  variáveis de ambiente da sua própria máquina/Codespace. Elas não passam
  por mim (a IA) em nenhum momento — eu nunca vejo nem armazeno sua senha.
- Automatizar login no Plurall pode não ser exatamente o uso "normal"
  previsto pelos Termos de Uso da plataforma; isso é uma conta sua, uso
  pessoal, mas a responsabilidade por usar é sua.
- Se preferir não guardar a senha em arquivo nenhum, dá para adaptar
  `plurallScraper.py` para fazer login manual (abrir a página e esperar
  você digitar, como no script Playwright que te mandei antes) — é só
  pedir que eu faço essa variação.

## 1. Credenciais

```bash
cp creds_example.py creds.py
```

Edite `creds.py` e preencha `email` e `password` com os seus dados.

(Alternativa sem arquivo: exporte `PLURALL_EMAIL` e `PLURALL_PASSWORD` como
variáveis de ambiente antes de rodar `run.py`.)

## 2. Abrir o Codespace

No GitHub: **Code → Codespaces → Create codespace on main**. O devcontainer
instala Python, Selenium, Firefox, geckodriver e o desktop virtual
automaticamente (demora alguns minutos na primeira vez — acompanhe pela
aba **Terminal** do VS Code, rodando `.devcontainer/setup.sh`).

## 3. Abrir a tela gráfica (para ver o Firefox rodando)

Na aba **Ports**, abra a porta **6080** no navegador (ícone de globo). Isso
mostra um desktop Linux simples dentro do navegador (senha `vscode` — troque
isso em `.devcontainer/devcontainer.json` antes de usar de verdade).

## 4. Rodar

No terminal do Codespace:

```bash
python run.py
```

Uma janela do Firefox abre dentro da tela virtual (porta 6080) e o script:

1. Faz login automaticamente com as credenciais de `creds.py`.
2. Abre o Maestro e entra na aba Disciplinas.
3. Para cada disciplina, mapeia os conteúdos e atividades, cria as pastas
   correspondentes em `./plurallSubjects/`, baixa arquivos anexados e tira
   screenshot de cada atividade.
4. No final, gera `atividades_plurall.csv` (e `.xlsx`) na raiz do projeto
   com a lista de todas as atividades encontradas.

Baixe os arquivos pelo explorador do Codespace (botão direito → Download),
ou copie a pasta `plurallSubjects/` inteira se quiser o backup completo
(com os anexos e screenshots).

## Ajustando parâmetros

Em `run.py`:

- `cut_subjects=10`: no projeto original, os primeiros itens da lista de
  disciplinas eram atalhos/propaganda, não disciplinas de verdade — esse
  número pula esses itens. Ajuste conforme o que aparecer na sua conta.
- `max_number_of_pages=6`: quantas vezes rola a tela para carregar mais
  conteúdo/atividades por disciplina. Aumente se sua lista for longa e
  algumas atividades não aparecerem no CSV final.

## Se os seletores não baterem

O Plurall pode ter mudado o HTML desde que o projeto original foi escrito.
Se o script travar em algum `find_element`, rode manualmente com a tela
virtual aberta, veja em qual tela ele parou, e me mande:

- a mensagem de erro completa, e
- um screenshot ou o HTML daquele trecho da página (clique direito →
  Inspecionar → Copiar → Copiar elemento, no Firefox do desktop virtual).

Assim eu ajusto o seletor CSS correspondente em `plurallScraper.py`.
