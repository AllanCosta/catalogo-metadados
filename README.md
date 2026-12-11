# Ontologia de metadados de catálogo de dados

Ontologia de domínio sobre os metadados de tabelas publicadas em catálogo de
dados — os conjuntos que as agrupam, as organizações responsáveis por elas e a
completude dos metadados declarados —, aplicada ao catálogo de um data lake
governamental de educação.

**Recorte.** O inventário analisado cobre **três conjuntos de dados** desse
data lake, e não o data lake inteiro: `educacao_inep_dados_abertos` e
`educacao_fnde_dados_abertos`, na camada prata, e
`gold_acesso_ensino_superior`, na camada ouro — 105 tabelas ao todo. Os
números do diagnóstico valem para esse recorte. O método não depende dele:
estender a análise aos demais conjuntos é rodar o passo 1 mais vezes.

Trabalho da disciplina **Ontologias e Grafos de Conhecimento**, PPGI/UFES.
Autores: Allan de Oliveira Costa e Jussara Teixeira.

A ontologia é modelada em **OntoUML** com a sintaxe textual **Tonto**,
exportada automaticamente para **gUFO/OWL**, e implementada em base de triplas
com importação de A-box e consultas SPARQL.

Relatório completo: <https://allancosta.github.io/catalogo-metadados/relatorio_catalogo_metadados.pdf>

Documentação navegável: <https://allancosta.github.io/catalogo-metadados/>

Licença: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

---

## O relatório

O relatório completo do trabalho está em
[`docs/relatorio_catalogo_metadados.pdf`](https://allancosta.github.io/catalogo-metadados/relatorio_catalogo_metadados.pdf).

Ele traz o diagnóstico dos metadados das 105 tabelas, a ontologia de referência
com a justificativa de cada escolha de modelagem, o que a geração para gUFO
preserva e o que não preserva, as nove consultas executadas no Stardog com seus
resultados, a avaliação de completude e a proposta de evolução do padrão de
descrição.

Este README cobre a reprodução; o relatório cobre o porquê.

---

## Este repositório contém apenas as fontes

Nada aqui é derivado de outra coisa. Todo artefato do trabalho — a ontologia
em OWL, os vocabulários em SKOS, o A-box, a documentação HTML, as figuras — é
**gerado** seguindo as instruções abaixo, e nenhum deles é editado à mão.

Seguindo este README de cima a baixo, qualquer pessoa reproduz o trabalho de
ponta a ponta a partir do que está versionado aqui.

### As fontes

| Arquivo | O que é |
|---|---|
| `modelo/catalogo_metadados.tonto` | A ontologia de referência. Única fonte do modelo. |
| `modelo/cabecalho.ttl` | Metadados de publicação: autoria, versão, licença, citação. |
| `vocabulario/vocabulario.yml` | Os 45 conceitos dos três vocabulários controlados. |
| `dados_brutos/consulta_inventario.sql` | A consulta que extrai o inventário de um conjunto de dados. |
| `dados_brutos/inventario_*.csv` | O inventário dos três conjuntos, exportado em 05/11/2026. |
| `consultas/consultas_catalogo.sparql` | As cinco questões de competência e quatro demonstrações. |
| `consultas/CQ*.sparql`, `consultas/DEMONSTRACAO_*.sparql` | As mesmas nove consultas, uma por arquivo. |
| `diagramas/figura2_instancias.puml` | Fonte da figura de instâncias do relatório. |
| `relatorio/relatorio_catalogo_metadados.pdf` | O relatório do trabalho, escrito pelos autores. |
| `scripts/*.py` | Os três geradores. |

### O que cada passo gera

| Artefato | Gerado no passo |
|---|---|
| `dados_prontos/metadados.csv` | 2 |
| `grafo/vocabulario_catalogo.ttl` | 3 |
| `grafo/abox_catalogo.ttl` | 4 |
| `ontologia/catalogo_metadados.ttl` | 5 |
| `ontologia/catalogo_metadados.snapshot.ttl` | 5 |
| `ontologia/catalogo_metadados.shapes.ttl` | 5 |
| `docs/catalogo_metadados.ttl` | 6 |
| `docs/catalogo_metadados.snapshot.ttl` | 6 |
| `docs/vocabulario_catalogo.ttl` | 6 |
| `docs/abox_catalogo.ttl` | 6 |
| `docs/relatorio_catalogo_metadados.pdf` | 6 |
| `docs/1.0.0/catalogo_metadados.ttl` | 6 |
| `docs/index.html` | 6 |
| `diagramas/figura1_modelo.svg` | 9 |
| `diagramas/figura2_instancias.svg` | 9 |

Cada artefato gerado tem exatamente uma fonte e exatamente um gerador:

| Fonte | Gerador | Artefato |
|---|---|---|
| `dados_brutos/inventario_*.csv` | `scripts/parse_metadados.py` (passo 2) | `dados_prontos/metadados.csv` |
| `dados_prontos/metadados.csv` | `scripts/gerar_abox.py` (passo 4) | `grafo/abox_catalogo.ttl` |
| `vocabulario/vocabulario.yml` | `scripts/gerar_vocabulario.py` (passo 3) | `grafo/vocabulario_catalogo.ttl` |
| `modelo/catalogo_metadados.tonto` | extensão Tonto do VS Code (passo 5) | `ontologia/*.ttl` |

As três últimas linhas são conversões diretas: uma fonte entra, um artefato
sai. A única cadeia de dois passos é a dos CSVs — o inventário exportado do
BigQuery passa primeiro pelo parser, que o normaliza em um único CSV
estruturado, e é esse CSV, não os brutos, que alimenta o A-box.

---

## Antes de começar

```bash
pip install pyyaml          # passo 3
pip install pylode==3.3.4   # passo 6
pip install pyshacl         # passo 8, opcional
```

A versão do pyLODE é fixada de propósito. A 3.4.1 tenta ler um
`pyproject.toml` de dentro do `site-packages` e falha com `FileNotFoundError`
em instalação por wheel; da 3.4.2 em diante isso está corrigido, mas passou a
exigir Python 3.12 ou superior. A 3.3.4 não tem o defeito e roda a partir do
Python 3.8, então é a que funciona em qualquer ambiente.

`parse_metadados.py` e `gerar_abox.py` usam apenas a biblioteca padrão do
Python 3.

Fora do Python:

- **VS Code** com a extensão **`nemo-ufes.tonto-vscode`**. Atenção: existe
  outra extensão chamada `Lenke.tonto`, cujo título é "Tonto (Legacy)". Ela
  usa uma sintaxe antiga e falha neste modelo com o erro
  `Expecting token of type 'EOF' but found 'ontology'`. É preciso a primeira.
- A extensão **`Tonto Visualizer`**, para o passo 9.
- Uma base de triplas com reasoning OWL. O trabalho usou o **Stardog**.

---

## Passo 1 — Exportar o inventário dos três conjuntos

O recorte do trabalho são os três conjuntos abaixo, não o data lake inteiro.
Abra `dados_brutos/consulta_inventario.sql`, substitua `<projeto>` e
`<dataset>` e rode a consulta **uma vez para cada conjunto de dados**,
salvando o resultado como CSV em `dados_brutos/`:

| dataset | arquivo |
|---|---|
| `educacao_inep_dados_abertos` | `inventario_inep.csv` |
| `educacao_fnde_dados_abertos` | `inventario_fnde.csv` |
| `gold_acesso_ensino_superior` | `inventario_gold.csv` |

A consulta devolve quatro colunas: `table_schema`, `table_name`,
`description` e `ultima_modificacao`. A descrição vem entre aspas porque no
BigQuery ela é uma *opção* da tabela, não uma coluna — o parser já trata isso.

O nome `dataset` que o BigQuery dá ao schema é mera coincidência: no modelo,
conjunto de dados é o agrupamento de tabelas, e a unidade descrita no catálogo
é a tabela.

Os CSVs de 05/11/2026 estão versionados aqui, então **este passo só é
necessário para atualizar o inventário**. Para reproduzir o trabalho como
publicado, siga direto para o passo 2.

## Passo 2 — Estruturar o inventário

```bash
python3 scripts/parse_metadados.py \
    dados_brutos/inventario_inep.csv \
    dados_brutos/inventario_fnde.csv \
    dados_brutos/inventario_gold.csv \
    -o dados_prontos/metadados.csv
```

Deve imprimir `105 tabelas -> dados_prontos/metadados.csv`.

Confira o resultado contra os números abaixo. São eles que sustentam a
análise do artigo, e qualquer divergência significa que o catálogo mudou
desde 05/11/2026.

| | |
|---|---|
| tabelas | 105 |
| com descrição no padrão estruturado | 57 |
| só texto livre, sem nenhum campo | 48 |
| campo "Frequência de atualização" preenchido | 57 de 57 |
| desses, dizendo "Não informado" | 48 |
| tabelas que declaram periodicidade real | 9 |
| variantes de grafia de campo | 6 |
| campos fora do padrão previsto | 0 |

A distribuição por conjunto de dados:

| conjunto de dados | camada | tabelas |
|---|---|---|
| `educacao_inep_dados_abertos` | prata | 90 |
| `educacao_fnde_dados_abertos` | prata | 6 |
| `gold_acesso_ensino_superior` | ouro | 9 |

Para conferir esses números a partir do CSV gerado:

```bash
python3 - <<'EOF'
import csv
L = list(csv.DictReader(open('dados_prontos/metadados.csv', encoding='utf-8')))
e = [r for r in L if r['estruturada'] == 'sim']
print('tabelas                ', len(L))
print('estruturadas           ', len(e))
print('so texto livre         ', len(L) - len(e))
print('com periodicidade      ', sum(1 for r in e if r['frequencia_atualizacao']))
print('  dizendo Nao informado', sum(1 for r in e
      if r['frequencia_atualizacao'].strip().lower() == 'não informado'))
print('com variantes de grafia', sum(1 for r in L if r['variantes_campo']))
print('com campo nao previsto ', sum(1 for r in L if r['campos_nao_previstos']))
EOF
```

## Passo 3 — Gerar os vocabulários controlados

```bash
python3 scripts/gerar_vocabulario.py vocabulario/vocabulario.yml \
    -o grafo/vocabulario_catalogo.ttl
```

Deve imprimir `45 conceitos` — 30 de assunto, 8 de etapa de ensino e 7 de
programa. O arquivo sai com 348 triplas.

## Passo 4 — Gerar o A-box

```bash
python3 scripts/gerar_abox.py dados_prontos/metadados.csv \
    -o grafo/abox_catalogo.ttl
```

São **278 triplas**: 1 catálogo, 3 conjuntos de dados, 8 tabelas (4
documentadas e 4 subdocumentadas), 7 organizações, 3 períodos de referência e
20 relators: 6 de origem, 7 de gestão e 7 de tratamento.

## Passo 5 — Exportar a ontologia

No VS Code, abra `modelo/catalogo_metadados.tonto` e confira que o painel
*Problems* está limpo. Depois rode, pela *Command Palette*
(`Ctrl+Shift+P` / `Cmd+Shift+P`):

- `Tonto: Export to gUFO...` → gera `catalogo_metadados.ttl`
- `Tonto: Export to gUFO with Snapshot Layer...` → gera `catalogo_metadados.snapshot.ttl` e `catalogo_metadados.shapes.ttl`

A extensão grava os arquivos **na mesma pasta do modelo**, sem perguntar. Mova
os três para `ontologia/`, que é de onde o passo 6 lê:

```bash
mv modelo/*.ttl ontologia/
mv ontologia/cabecalho.ttl modelo/
```

A segunda linha devolve o `cabecalho.ttl` para o lugar, já que o `mv` leva
todos os `.ttl` da pasta junto. Onde o arquivo fica no disco não altera nada
do conteúdo: um `.ttl` só contém IRIs, nunca caminhos de arquivo.

Não deve haver mais de um arquivo `.tonto` na pasta aberta no VS Code: o Tonto
varre o diretório inteiro, e dois modelos com o mesmo nome de ontologia
produzem os erros `ontology-namespace-conflict` e `ontology-name-clash`.

### Por que são duas exportações

A primeira é a ontologia. A segunda acrescenta as restrições que a ontologia
base deliberadamente omite — cardinalidade máxima e disjunção —, nas duas
sintaxes: OWL no `.snapshot.ttl` e SHACL no `.shapes.ttl`. O generalization
set que separa as phases da tabela é `disjoint` e `complete` no modelo, e é a
disjunção que a ontologia base perde.

A distinção tem razão de ser. A multiplicidade da OntoUML vale **num
instante**; a cardinalidade do OWL vale **ao longo de toda a existência** do
indivíduo. Uma tabela pertence a um conjunto por vez, mas pode ter pertencido
a outro antes, e por isso o limite superior não cabe na ontologia base. A
camada de snapshot é onde ele cabe, e serve a grafos de estado corrente —
que é o caso deste.

É também por isso que não há SHACL escrito à mão no projeto: as restrições
não são um artefato mantido em paralelo ao modelo, são derivadas dele pela
própria exportação.

## Passo 6 — Montar o que vai ser publicado

```bash
cat ontologia/catalogo_metadados.ttl modelo/cabecalho.ttl > docs/catalogo_metadados.ttl
cp docs/catalogo_metadados.ttl docs/1.0.0/catalogo_metadados.ttl
cp ontologia/catalogo_metadados.snapshot.ttl docs/
cp grafo/vocabulario_catalogo.ttl grafo/abox_catalogo.ttl docs/
cp relatorio/relatorio_catalogo_metadados.pdf docs/
pylode docs/catalogo_metadados.ttl -o docs/index.html
```

A concatenação acrescenta à exportação os metadados de publicação. Em Turtle é
legítimo repetir declarações de prefixo e voltar a falar do mesmo sujeito mais
adiante, então os dois blocos simplesmente se somam. A cópia para
`docs/1.0.0/` é o que torna a `owl:versionIRI` resolvível. O relatório é
copiado junto para que tenha endereço próprio, como os demais artefatos
publicados.

### Por que `docs/`, e por que os namespaces não espelham as pastas

Um namespace é um identificador, não um caminho de disco: `catalogo_metadados:Tabela`
precisa apenas ser uma IRI única e estável, e nenhum `.ttl` do projeto
referencia arquivo local.

O que ela precisa é **resolver**, e é o que a pasta `docs/` garante, porque o
GitHub Pages a publica como raiz do site:

| arquivo no repositório | URL publicada |
|---|---|
| `docs/index.html` | `https://allancosta.github.io/catalogo-metadados/` |
| `docs/catalogo_metadados.ttl` | `.../catalogo_metadados.ttl` |
| `docs/catalogo_metadados.snapshot.ttl` | `.../catalogo_metadados.snapshot.ttl` |
| `docs/vocabulario_catalogo.ttl` | `.../vocabulario_catalogo.ttl` |
| `docs/abox_catalogo.ttl` | `.../abox_catalogo.ttl` |
| `docs/relatorio_catalogo_metadados.pdf` | `.../relatorio_catalogo_metadados.pdf` |
| `docs/1.0.0/catalogo_metadados.ttl` | `.../1.0.0/catalogo_metadados.ttl` |

É assim que cada prefixo do projeto passa a apontar para um arquivo que
existe de verdade: `catalogo_metadados.ttl#` para as classes, 
`vocabulario_catalogo.ttl#` para os conceitos, `abox_catalogo.ttl#` para as
instâncias. A pasta `ontologia/` guarda a exportação bruta do Tonto; quem vai
ao ar é a cópia em `docs/`.

### Conferência de tudo o que foi gerado

Este comando conta as triplas de cada artefato produzido até aqui. Serve
também para verificar que todos os arquivos estão no lugar certo — um
caminho errado aparece como arquivo faltando na listagem.

```bash
python3 - <<'EOF'
import rdflib, glob
tot = rdflib.Graph()
for f in sorted(glob.glob('ontologia/*.ttl') + glob.glob('grafo/*.ttl') + glob.glob('docs/*.ttl')):
    g = rdflib.Graph(); g.parse(f)
    print('%5d  %s' % (len(g), f))
for f in ['ontologia/catalogo_metadados.ttl', 'ontologia/catalogo_metadados.snapshot.ttl',
          'grafo/vocabulario_catalogo.ttl', 'grafo/abox_catalogo.ttl']:
    tot.parse(f)
print('%5d  TOTAL que vai para a base de triplas, sem a gUFO importada' % len(tot))
EOF
```

Resultado esperado:

```
  278  docs/abox_catalogo.ttl
   78  docs/catalogo_metadados.snapshot.ttl
  599  docs/catalogo_metadados.ttl
  348  docs/vocabulario_catalogo.ttl
  278  grafo/abox_catalogo.ttl
  348  grafo/vocabulario_catalogo.ttl
  283  ontologia/catalogo_metadados.shapes.ttl
   78  ontologia/catalogo_metadados.snapshot.ttl
  584  ontologia/catalogo_metadados.ttl
 1287  TOTAL que vai para a base de triplas, sem a gUFO importada
```

`docs/catalogo_metadados.ttl` tem 15 triplas a mais que a exportação em
`ontologia/`: são as anotações de publicação que a concatenação acrescentou.
O `.shapes.ttl` não entra no total porque é SHACL, usado na validação do
passo 8, e não conhecimento a ser carregado.

O total é 1.287 e não 1.288 porque o script conta triplas **distintas**: a
tripla `dcterms:description a owl:AnnotationProperty` é emitida tanto na
exportação da ontologia quanto na da camada de snapshot, e ao unir os grafos
ela vira uma só.

## Passo 7 — Carregar na base de triplas

A ferramenta usada no trabalho é o **Stardog**, pela interface web **Stardog
Studio**, em <https://cloud.stardog.com> (há plano gratuito). Os rótulos dos
botões variam entre versões do Studio; o que importa é a função de cada um,
descrita abaixo.

O grafo de esquema usado é `tag:stardog:api:context:schema`. Esse é o valor
padrão da propriedade `reasoning.schema.graphs` do Stardog, e por isso
**nenhuma configuração precisa ser alterada**: basta carregar o esquema nesse
grafo e o raciocinador o encontra. Ele nasce vazio.

### 7.1 Baixar a gUFO

A ontologia importa a gUFO, e o Stardog não resolve `owl:imports` sozinho —
o arquivo precisa ser carregado junto.

```bash
curl -L -H "Accept: text/turtle" https://purl.org/nemo/gufo -o ontologia/gufo.ttl
python3 -c "import rdflib; g=rdflib.Graph(); g.parse('ontologia/gufo.ttl'); print(len(g),'triplas')"
```

Se o que vier não for Turtle, pegue o arquivo direto do repositório
<https://github.com/nemo-ufes/gufo>.

Sem a gUFO, as consultas deste trabalho ainda funcionam — as inferências que
elas demonstram vêm de `rdfs:range` e `rdfs:subClassOf` declarados na própria
ontologia. A gUFO é necessária para consultar as categorias dela, como
`gufo:Relator` ou `gufo:Kind`.

### 7.2 Criar o banco, ou limpar o que já existe

**Se o banco ainda não existe:** no Studio, abra a seção de bancos de dados,
crie um novo e dê o nome `catalogo`. As opções padrão servem.

**Se já existe e você quer recarregar do zero:** abra o editor de consultas,
selecione o banco `catalogo` e execute esta atualização, que apaga todos os
grafos, inclusive o de esquema e o padrão:

```sparql
DROP ALL
```

Confirme que ficou vazio:

```sparql
SELECT (COUNT(*) AS ?triplas) WHERE { { ?s ?p ?o } UNION { GRAPH ?g { ?s ?p ?o } } }
```

Deve devolver `0`.

### 7.3 Carregar o esquema

Três arquivos, todos no grafo `tag:stardog:api:context:schema`:

| arquivo |
|---|
| `ontologia/gufo.ttl` |
| `ontologia/catalogo_metadados.ttl` |
| `ontologia/catalogo_metadados.snapshot.ttl` |

No Studio, use a função de carregar dados do banco, selecione o arquivo e
informe `tag:stardog:api:context:schema` no campo de grafo de destino. Repita
para os três. Se o campo de grafo não for preenchido, o arquivo vai para o
grafo padrão e o raciocinador não o enxerga.

Não carregue o `catalogo_metadados.shapes.ttl` aqui: ele é SHACL, usado na
validação do passo 8, e não conhecimento a ser raciocinado.

### 7.4 Carregar o A-box

Dois arquivos, no grafo de dados
`https://allancosta.github.io/catalogo-metadados/grafo`:

| arquivo |
|---|
| `grafo/abox_catalogo.ttl` |
| `grafo/vocabulario_catalogo.ttl` |

O vocabulário vai aqui, e não no grafo de esquema, porque seus conceitos são
indivíduos, e não axiomas: as consultas os percorrem lado a lado com o A-box.
Carregado no grafo de esquema, ele fica fora do alcance do `FROM` das
consultas, e a CQ2 e a CQ4 voltam vazias.

Separar os dados do esquema é o que permite recarregar só os dados depois, com
um `DROP GRAPH <https://allancosta.github.io/catalogo-metadados/grafo>`, sem
mexer na ontologia.

### 7.5 Conferir o que entrou

```sparql
SELECT ?g (COUNT(*) AS ?triplas)
WHERE { GRAPH ?g { ?s ?p ?o } }
GROUP BY ?g
```

Devem aparecer dois grafos: `stardog:context:schema`, com a gUFO, a ontologia
e a camada de snapshot; e
`https://allancosta.github.io/catalogo-metadados/grafo`, com o A-box e o
vocabulário.

A soma do grafo de dados tem de bater com a soma dos dois arquivos que você
carregou nele, conferida no passo 6. A do esquema depende da versão da gUFO.

### 7.6 Ligar o reasoning

No editor de consultas há um interruptor rotulado *Reasoning*. Ele precisa
estar **ligado** para o passo 8: é o que faz a Demonstração B devolver
resultado.

## Passo 8 — Rodar as consultas

`consultas/consultas_catalogo.sparql` tem as cinco questões de competência e
quatro demonstrações. Rode com o **reasoning ligado**.

A Demonstração B só devolve resultado com o reasoning ligado, e é essa a
razão de ela existir: o A-box não afirma que organização alguma é `Fonte`,
`Gestora` ou `Tratadora`, nem que tabela alguma é `TabelaGerida`. Esses tipos
são derivados do `rdfs:range` das mediations.

No Stardog, a visualização do resultado exige que haja uma IRI selecionada —
consulta que devolve só literais deixa o botão *Visualize* desabilitado.

### Validar o A-box contra as shapes SHACL (opcional)

```bash
pyshacl -s ontologia/catalogo_metadados.shapes.ttl -i rdfs -a \
        -e ontologia/catalogo_metadados.ttl \
        grafo/abox_catalogo.ttl
```

Deve responder `Conforms: True`.

## Passo 9 — Gerar as figuras

### Figura 1 — a ontologia de referência

Com a extensão **Tonto Visualizer** instalada, abra
`modelo/catalogo_metadados.tonto` e rode o comando de visualização; o painel
oferece exportar em SVG, que é o formato editável a entregar. Salve como
`diagramas/figura1_modelo.svg`.

O visualizador adota as cores do tema do VS Code. Para a figura sair clara,
**troque o tema antes de exportar**: `Ctrl+K Ctrl+T` / `Cmd+K Cmd+T` e
escolha um tema claro, como *Light+*. Exportado sob um tema escuro, o SVG sai
com fundo `#1e1e1e` e texto claro, impróprio para impressão.

### Figura 2 — o recorte de instâncias

A fonte é `diagramas/figura2_instancias.puml`, em PlantUML. Cole o conteúdo
do arquivo no servidor público <https://www.plantuml.com/plantuml> e baixe o
resultado em SVG.

---

## Os três scripts

**`parse_metadados.py`** — o padrão de metadados do catálogo não é um esquema:
é uma convenção escrita dentro do campo `description`, em texto livre. Este
script o converte em colunas e, principalmente, registra o que **não coube**
no padrão. É o instrumento de medição do trabalho.

**`gerar_vocabulario.py`** — serializa o YAML em SKOS. A classificação dos
conceitos é trabalho editorial dos autores; o script não decide nada. O
aninhamento sob `narrower` vira `skos:broader`/`skos:narrower`, e o campo
`tipo` de cada esquema é o que faz cada conceito satisfazer o `rdfs:range`
que o Tonto gera — é ele que dispensa qualquer ajuste no OWL exportado.

**`gerar_abox.py`** — mapeia o inventário para a ontologia. Duas regras nele
carregam a tese do trabalho: `"Não informado"` não gera tripla, porque é
ausência de declaração escrita como se fosse valor; e `"Nenhuma"` em partição
não gera valores. O script também não afirma nenhum role organizacional:
isso é derivado pelo raciocinador.

Os três têm comentário bloco a bloco explicando o que cada parte faz e por
quê.

---

## Boas práticas de publicação

O repositório segue
[ontology-pub-bp](https://github.com/jpalmeida/ontology-pub-bp):

| Prática | Onde |
|---|---|
| README e LICENSE na raiz | este arquivo e `LICENSE` |
| Namespace com `#`, resolvível | `https://allancosta.github.io/catalogo-metadados/catalogo_metadados.ttl#` |
| `owl:versionIRI` e `owl:versionInfo` | `modelo/cabecalho.ttl`, versionamento semântico |
| Versão resolvível | `docs/1.0.0/catalogo_metadados.ttl` |
| `rdfs:label` e `rdfs:comment` em tudo | gerados pelo Tonto a partir dos comentários `///` do modelo |
| `rdfs:isDefinedBy` nos elementos | gerado pelo Tonto |
| Título, autoria, datas, idioma, licença, citação | `modelo/cabecalho.ttl` |
| `vann:preferredNamespacePrefix` / `Uri` | gerado pelo Tonto e reafirmado no cabeçalho |
| Documentação HTML com pyLODE | `docs/index.html` |
| Publicação em GitHub Pages | branch `main`, pasta `/docs` |

A IRI inclui o nome do arquivo (`catalogo_metadados.ttl#`) porque o GitHub
Pages serve arquivos literalmente, sem negociação de conteúdo: sem a extensão,
a IRI não resolveria. O guia recomenda registrar uma PURL e redirecioná-la
para cá — se isso for feito depois, basta trocar o namespace em três lugares
e regerar:

- o `@namespace` em `modelo/catalogo_metadados.tonto`
- os prefixos em `vocabulario/vocabulario.yml`
- a constante `BASE` em `scripts/gerar_abox.py`

### Para publicar

**1. Baixar a licença.** Precisa ser a mesma declarada em `dcterms:license`
no `modelo/cabecalho.ttl`, que é a CC BY 4.0. O seletor de licenças do GitHub
não a oferece — só CC0, que dispensa atribuição e portanto não serve. Baixe o
texto oficial:

```bash
curl -L https://creativecommons.org/licenses/by/4.0/legalcode.txt -o LICENSE
head -3 LICENSE
```

O `head` deve mostrar "Attribution 4.0 International". Com o texto íntegro, o
GitHub reconhece a licença sozinho e exibe o selo no repositório.

**2. Subir tudo.**

```bash
git add -A
git commit -m "Artefatos gerados, documentação publicada e licença"
git push
```

**3. Tornar o repositório público.** O GitHub Pages só publica de repositório
privado em plano pago. Em *Settings → General → Danger Zone → Change
repository visibility → Public*.

**4. Ligar o Pages.** Em *Settings → Pages → Source: Deploy from a branch*,
escolha a branch onde está o `docs/` — a mesma em que você commitou no passo
2 — e a pasta `/docs`.

**5. Conferir.** A primeira publicação leva um ou dois minutos. Depois, estas
quatro URLs devem abrir:

- <https://allancosta.github.io/catalogo-metadados/> — a documentação
- <https://allancosta.github.io/catalogo-metadados/catalogo_metadados.ttl> — a ontologia
- <https://allancosta.github.io/catalogo-metadados/1.0.0/catalogo_metadados.ttl> — a versão
- <https://allancosta.github.io/catalogo-metadados/relatorio_catalogo_metadados.pdf> — o relatório

Se a primeira abrir e as outras derem 404, o `docs/` subiu sem os `.ttl` e sem
o PDF. Confira com `git ls-files docs/`.

---

## Ao final, o repositório deve conter

```
catalogo-metadados/
├── README.md
├── LICENSE                                      (passo 3 da publicação)
├── modelo/
│   ├── catalogo_metadados.tonto                 fonte
│   ├── cabecalho.ttl                            fonte
│   └── views/catalogo_metadados.tontoview       fonte (layout da figura 1)
├── vocabulario/
│   └── vocabulario.yml                          fonte
├── dados_brutos/
│   ├── consulta_inventario.sql                  fonte
│   └── inventario_{inep,fnde,gold}.csv          fonte
├── dados_prontos/
│   └── metadados.csv                            passo 2
├── relatorio/
│   └── relatorio_catalogo_metadados.pdf         fonte
├── scripts/
│   ├── parse_metadados.py                       fonte
│   ├── gerar_vocabulario.py                     fonte
│   └── gerar_abox.py                            fonte
├── ontologia/
│   ├── catalogo_metadados.ttl                   passo 5
│   ├── catalogo_metadados.snapshot.ttl          passo 5
│   ├── catalogo_metadados.shapes.ttl            passo 5
│   └── gufo.ttl                                 passo 7.1
├── grafo/
│   ├── vocabulario_catalogo.ttl                 passo 3
│   └── abox_catalogo.ttl                        passo 4
├── consultas/
│   ├── consultas_catalogo.sparql                fonte
│   ├── CQ1..CQ5.sparql                          fonte
│   ├── DEMONSTRACAO_A..D.sparql                 fonte
│   └── resultado_consultas/*.png                evidência da execução
├── diagramas/
│   ├── figura1_modelo.svg                       passo 9
│   ├── figura2_instancias.puml                  fonte
│   └── figura2_instancias.svg                   passo 9
└── docs/
    ├── index.html                               passo 6
    ├── catalogo_metadados.ttl                   passo 6
    ├── catalogo_metadados.snapshot.ttl          passo 6
    ├── vocabulario_catalogo.ttl                 passo 6
    ├── abox_catalogo.ttl                        passo 6
    ├── relatorio_catalogo_metadados.pdf         passo 6
    └── 1.0.0/catalogo_metadados.ttl             passo 6
```
