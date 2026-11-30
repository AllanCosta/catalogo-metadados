"""Converte a descrição em texto livre das tabelas do catálogo em colunas.

POR QUE ESTE SCRIPT EXISTE
--------------------------
O padrão de metadados do catálogo não é um esquema: é uma convenção escrita
dentro do campo `description` da tabela, em texto corrido, assim:

    Dados do censo escolar. // Frequência de atualização: Anual // Partição:
    id_estado // Nível da observação: ano, id_escola // Fonte: INEP

Este script quebra esse texto em colunas de verdade. Mas o resultado mais
importante dele não é o que ele extrai, e sim o que ele REGISTRA como fora do
padrão — são as colunas `texto_fora_do_padrao`, `campos_nao_previstos`,
`variantes_campo`, `estruturada` e `n_campos`. É com elas que o trabalho mede
o quanto a convenção é de fato seguida.

ENTRADA  um ou mais CSVs exportados do BigQuery, com as colunas
         table_schema, table_name, description, ultima_modificacao
SAÍDA    um CSV com uma linha por tabela e as colunas listadas em SAIDA

USO
    python3 scripts/parse_metadados.py dados_brutos/*.csv -o dados_prontos/metadados.csv

Só usa a biblioteca padrão do Python: nada para instalar.
"""
import csv
import re
import sys


# ---------------------------------------------------------------------------
# BLOCO 1 — As três tabelas de configuração
# ---------------------------------------------------------------------------

# CAMPOS mapeia o rótulo que aparece escrito na descrição (já normalizado,
# ver BLOCO 2) para o nome da coluna de saída. Há duas entradas apontando
# para 'frequencia_atualizacao' porque o catálogo usa as duas grafias: é
# justamente esse tipo de variação que o trabalho quer medir.
# Para tratar uma grafia nova, basta acrescentar uma linha aqui.
CAMPOS = {
    'frequencia de atualizacao': 'frequencia_atualizacao',
    'frequencia': 'frequencia_atualizacao',
    'particao': 'particao',
    'nivel da observacao': 'nivel_observacao',
    'fonte': 'fonte',
    'gestora dos dados': 'gestora',
    'tratamento dos dados': 'tratamento',
    'observacao': 'observacao',
    'cluster': 'cluster',
}

# SAIDA é a ordem das colunas no CSV gerado. As cinco últimas antes de
# ultima_modificacao não vêm do catálogo: são medições feitas por este script.
SAIDA = ['table_schema', 'table_name', 'descricao', 'frequencia_atualizacao',
         'particao', 'nivel_observacao', 'fonte', 'gestora', 'tratamento',
         'observacao', 'cluster', 'texto_fora_do_padrao',
         'campos_nao_previstos', 'variantes_campo',
         'estruturada', 'n_campos', 'ultima_modificacao']

# CANONICO é o caminho inverso de CAMPOS: dado o nome da coluna, qual é a
# grafia oficial do campo. Serve para detectar quando a tabela usou uma
# grafia diferente da oficial e registrar isso em `variantes_campo`.
CANONICO = {
    'frequencia_atualizacao': 'Frequência de atualização',
    'particao': 'Partição', 'nivel_observacao': 'Nível da observação',
    'fonte': 'Fonte', 'gestora': 'Gestora dos dados',
    'tratamento': 'Tratamento dos dados', 'observacao': 'Observação',
    'cluster': 'Cluster',
}


# ---------------------------------------------------------------------------
# BLOCO 2 — Normalização dos rótulos
# ---------------------------------------------------------------------------

def normaliza(s):
    """Põe o rótulo em minúsculas e sem acento, para comparar com CAMPOS.

    "Frequência de Atualização" e "frequencia de atualizacao" precisam cair
    na mesma chave; sem isso, cada variação de caixa ou acento viraria um
    campo não previsto e a medição ficaria errada.
    """
    s = s.strip().lower()
    for a, b in zip('áàâãéêíóôõúç', 'aaaaeeiooouc'):
        s = s.replace(a, b)
    return s


# ---------------------------------------------------------------------------
# BLOCO 3 — O parser de uma descrição
# ---------------------------------------------------------------------------

def parse(desc):
    """Quebra uma descrição em (campos, texto livre, quantos campos achou).

    O formato é: um texto livre inicial, e depois pares `Rótulo: valor`
    separados por `//`. Nem toda tabela segue isso, e o que não seguir é
    registrado em vez de descartado.
    """
    # Começa com todas as colunas vazias. Coluna vazia no final significa
    # que aquele campo não foi declarado por esta tabela.
    out = {c: '' for c in CAMPOS.values()}
    out['campos_nao_previstos'] = ''
    out['variantes_campo'] = ''
    out['texto_fora_do_padrao'] = ''

    # O BigQuery devolve o valor da opção `description` já entre aspas,
    # por isso o strip('"') antes de qualquer coisa.
    desc = (desc or '').strip().strip('"').strip()

    # Separa os pedaços. Tabela sem descrição nenhuma sai com tudo vazio.
    partes = [p.strip() for p in desc.split('//') if p.strip()]
    if not partes:
        return out, '', 0

    # O primeiro pedaço é sempre o texto livre; os demais deveriam ser
    # pares `Rótulo: valor`.
    livre, extras, variantes, solto = partes[0], [], [], []

    for p in partes[1:]:
        # Um par válido tem um rótulo curto (até 40 caracteres) antes do
        # primeiro `:`. O re.S faz o valor poder conter quebras de linha.
        m = re.match(r'^([^:]{1,40}):\s*(.*)$', p, re.S)
        if not m:
            # Não é par: é texto solto no meio da parte estruturada.
            solto.append(p)
            continue

        chave = CAMPOS.get(normaliza(m.group(1)))
        # Remove ponto final e apóstrofo do fim do valor ("Mensal." -> "Mensal").
        valor = m.group(2).strip().rstrip(".'").strip()

        if chave:
            out[chave] = valor
            # Se o rótulo escrito difere da grafia oficial, registra a variante.
            bruto = m.group(1).strip()
            if bruto != CANONICO[chave]:
                variantes.append(f'{bruto} -> {CANONICO[chave]}')
        else:
            # Rótulo que não existe no padrão: registra como campo não previsto.
            extras.append(m.group(1).strip())

    out['campos_nao_previstos'] = '; '.join(extras)
    out['variantes_campo'] = '; '.join(variantes)
    out['texto_fora_do_padrao'] = ' // '.join(solto)

    # n_campos é quantos campos do padrão esta tabela de fato preencheu.
    # Zero significa que a descrição é só texto livre.
    n = sum(1 for c in CAMPOS.values() if out[c])
    return out, livre.strip(), n


# ---------------------------------------------------------------------------
# BLOCO 4 — Percorre os CSVs de entrada e escreve o CSV de saída
# ---------------------------------------------------------------------------

def main(entradas, saida):
    linhas = []
    for caminho in entradas:
        # utf-8-sig descarta o BOM que o export do BigQuery costuma pôr
        # no começo do arquivo e que, sem isso, grudaria na primeira coluna.
        with open(caminho, encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                campos, livre, n = parse(row.get('description'))
                campos.update(
                    table_schema=row['table_schema'],
                    table_name=row['table_name'],
                    descricao=livre,
                    # 'sim' quando a tabela preencheu ao menos um campo
                    # do padrão; 'nao' quando a descrição é só texto livre.
                    estruturada='sim' if n else 'nao',
                    n_campos=n,
                    ultima_modificacao=row.get('ultima_modificacao', ''),
                )
                linhas.append(campos)

    with open(saida, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=SAIDA)
        w.writeheader()
        w.writerows(linhas)
    return linhas


# ---------------------------------------------------------------------------
# BLOCO 5 — Linha de comando
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    # Aceita vários arquivos de entrada e um `-o saida.csv` em qualquer
    # posição. Sem `-o`, grava em metadados.csv no diretório atual.
    args = sys.argv[1:]
    saida = 'metadados.csv'
    if '-o' in args:
        i = args.index('-o')
        saida = args[i + 1]
        args = args[:i] + args[i + 2:]
    linhas = main(args, saida)
    print(f'{len(linhas)} tabelas -> {saida}')
