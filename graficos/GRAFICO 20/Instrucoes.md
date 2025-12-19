
---

### Estrutura do Processo de Geração - Gráfico 20 (Perfil de Transformação e Agroindústria)

**1. Lógica de Agrupamento e Pré-processamento (ETL):**

* **Mapeamento:** Cruza a **Coluna G** (Cidade) com a Tabela de Regiões.
* **Tratamento de Multi-valorados (Split):**
* **Coluna FO:** Contém listas como *"Farinhas, Chá, ervas e condimentos, Sucos e polpas"*. O sistema **DEVE** quebrar a string na vírgula e contar cada item separadamente.
* **Coluna FR:** Contém listas como *"Produção Própria, Compra de vizinhos"*. Também exige função **Split**.


* **Tratamento de Nulos/Vazios:**
* A Coluna FR possui muitos vazios (quando não há produção). O gráfico deve ignorar as células vazias para não gerar uma fatia gigante de "Sem dados".



**2. Estrutura do Objeto (Layout da Imagem):**
A imagem será um painel contendo **3 Gráficos de Pizza** lado a lado (ou dispostos em grade), pois todos representam partes de um todo.

* **Título Geral:** Nome da Região - "Processamento e Agroindústria".

#### **Painel A: Categorias de Processamento (O Que Produz?)**

* **Fonte de Dados:** **Coluna FO**.
* **Lógica de Leitura:**
1. Ler o conteúdo da célula.
2. Se for "Não realiza", conta como categoria "Não realiza".
3. Se houver vírgula (ex: "Massas, Panificados"), separar os itens.
4. Normalizar texto (remover espaços extras no início/fim).
5. Contar frequência de cada item.


* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Visualização:** Provavelmente terá uma fatia grande de "Não realiza" e várias fatias menores com os produtos (Queijos, Doces, etc.).

#### **Painel B: Formalização da Atividade (É Agroindústria?)**

* **Fonte de Dados:** **Coluna FP**.
* **Lógica de Leitura:** Binário Simples ("Sim" / "Não").
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Função:** Mostra quantos consideram sua atividade como agroindústria de fato versus apenas processamento caseiro/informal.

#### **Painel C: Origem da Matéria-Prima (De onde vem?)**

* **Fonte de Dados:** **Coluna FR**.
* **Lógica de Leitura:**
1. **Filtro:** Ignorar células vazias ou em branco.
2. Aplicar **Split** nas vírgulas (ex: quem produz e também compra do vizinho conta +1 para cada).
3. Contar frequência das origens ("Produção Própria", "Compra de vizinhos", etc.).


* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Nota Importante:** Este gráfico representará apenas o universo dos produtores (quem respondeu "Sim" ou listou produtos), excluindo a massa de "Não realiza".

---

**Resumo do Fluxo Técnico:**

1. Lê Região (Col G).
2. **Painel FO:** Aplica Split nas vírgulas  Conta categorias  Plota Pizza (incluindo "Não realiza").
3. **Painel FP:** Conta Sim/Não  Plota Pizza.
4. **Painel FR:** Descarta Vazios  Aplica Split  Conta Origens  Plota Pizza.
5. Gera Imagem Consolidada.