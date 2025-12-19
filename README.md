**Visão Geral**

- Projeto de geração de gráficos a partir de planilhas Excel (`.xlsx`).
- Cada gráfico tem seu próprio `main.py` e salva imagens em `graficos/<NOME>/imagens`.
- O `iniciador.py` detecta os gráficos e permite escolher qual executar via menu.

**Pré‑requisitos**

- `Python 3.10+` instalado e disponível no `PATH`.
- PowerShell com permissão para ativar ambientes (`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).

**Passo a Passo (Windows)**

- Abra o PowerShell na pasta do projeto.
- Crie o ambiente: `python -m venv .venv`.
- Ative: `\.venv\Scripts\Activate.ps1`.
- Atualize `pip`: `python -m pip install --upgrade pip`.
- Instale dependências: `pip install pandas numpy matplotlib openpyxl`.
- Coloque os dados: copie seus `.xlsx` para `data` e mantenha `data/cidades_regioes.xlsx` com as colunas `Cidade` e `Regiao`.
- Execute pelo menu: `python iniciador.py`.
- Ou execute direto um gráfico: `python graficos/GRAFICO 10/main.py` (troque pelo desejado).

**Dependências necessárias**

- `pandas`, `numpy`, `matplotlib`, `openpyxl`.
- Instalação recomendada: `pip install pandas numpy matplotlib openpyxl`.

**Estrutura do Projeto**

- `data`: arquivos `.xlsx` e `cidades_regioes.xlsx` (mapeia cidade → região).
- `graficos/<NOME>`: `main.py` do gráfico e pasta `imagens` com as saídas geradas.
- `iniciador.py`: script que lista e executa os gráficos disponíveis.

**Primeira Execução (Checklist)**

- `python --version` retorna `3.10+`.
- Ambiente virtual ativado (`(.venv)` aparece no prompt).
- `pip install pandas numpy matplotlib openpyxl` concluído sem erros.
- Existe ao menos um arquivo de dados `.xlsx` em `data` (além de `cidades_regioes.xlsx`).
- `data/cidades_regioes.xlsx` existe e tem colunas `Cidade` e `Regiao`.

**Solução de Problemas**

- Leitura de `.xlsx` falhou: instale `openpyxl` (`pip install openpyxl`).
- Erro de permissão ao ativar `venv`: rode `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` no PowerShell e tente novamente.
- Dados faltando: verifique se há `.xlsx` em `data` e se as colunas esperadas pelos gráficos existem na planilha.
- Teste rápido de dependências: `python -c "import pandas, numpy, matplotlib, openpyxl; print('ok')"`.

**Observações**

- Alguns gráficos assumem colunas específicas por índice da planilha (ex.: cidade, categorias). Garanta que seu `.xlsx` segue a estrutura esperada para resultados corretos.

**Usando no VS Code (Windows)**

- Instale o VS Code e a extensão `Python` (Microsoft) e `Pylance`.
- Abra a pasta do projeto: `File → Open Folder...` e selecione a raiz do repositório.
- Crie o ambiente virtual no terminal integrado (`Terminal → New Terminal`): `python -m venv .venv`.
- Selecione o interpretador: `Ctrl+Shift+P → Python: Select Interpreter → .venv`.
- Ative o ambiente no terminal integrado: `\.venv\Scripts\Activate.ps1`.
- Atualize e instale dependências: `python -m pip install --upgrade pip` e `pip install pandas numpy matplotlib openpyxl`.
- Prepare os dados: coloque os `.xlsx` em `data` e garanta `data/cidades_regioes.xlsx`.
- Rode pelo menu: abra `iniciador.py` e clique em `Run Python File` (ou `F5 → Python File`).
- Rode um gráfico específico: abra `graficos/GRAFICO 10/main.py` (ou outro) e clique em `Run Python File`.
- Saídas: verifique imagens em `graficos/<NOME>/imagens`.

Observações VS Code:

- Se o `F5` pedir configuração, escolha `Python File` para executar o arquivo aberto.
- O interpretador selecionado aparece na barra de status do VS Code; garanta que é o `.venv`.
- Se a ativação do `.venv` falhar no terminal do VS Code, rode `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` em um PowerShell do Windows e reabra o VS Code.
