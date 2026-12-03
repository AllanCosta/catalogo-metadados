"""Transforma o vocabulario.yml nos vocabulários controlados em SKOS/Turtle.

POR QUE ESTE SCRIPT EXISTE
--------------------------
O catálogo não tem campo de assunto, etapa de ensino nem programa. O trabalho
propõe esses três eixos e, para que tenham valores controlados em vez de texto
livre, define um vocabulário em SKOS — o padrão do W3C para tesauros.

A CLASSIFICAÇÃO DOS CONCEITOS É TRABALHO EDITORIAL DOS AUTORES, feito lendo as
descrições das tabelas. Este script não decide nada: ele só traduz o YAML, que
é fácil de editar à mão, para Turtle, que é difícil. Se alguém perguntar de
onde vêm os conceitos, a resposta é o `vocabulario.yml`, não este arquivo.

O QUE O ANINHAMENTO SIGNIFICA
-----------------------------
No YAML, um conceito listado sob `narrower` de outro vira `skos:broader` para
o pai e `skos:narrower` para o filho. É essa hierarquia que permite à CQ2
perguntar por um assunto de topo e alcançar todos os específicos abaixo dele,
com `skos:broader*`.

O CAMPO `tipo` E POR QUE ELE É ESSENCIAL
----------------------------------------
No modelo, `assunto` é um atributo do tipo `Assunto`, que é um `datatype`.
O Tonto exporta isso como uma propriedade de objeto com
`rdfs:range cat:Assunto`. Para o grafo ficar consistente, cada conceito
precisa ser instância dessa classe — e é isso que o campo `tipo` de cada
esquema no YAML faz. Sem ele, seria preciso um script extra para corrigir o
OWL depois do export; com ele, o export do Tonto serve como está.

ENTRADA  vocabulario/vocabulario.yml
SAÍDA    um arquivo Turtle com os três esquemas de conceitos

USO
    python3 scripts/gerar_vocabulario.py vocabulario/vocabulario.yml \\
            -o grafo/vocabulario_catalogo.ttl

Depende de pyyaml:  pip install pyyaml
"""
import argparse
import yaml


# ---------------------------------------------------------------------------
# BLOCO 1 — Utilitário de texto
# ---------------------------------------------------------------------------

def pt(t):
    """Escreve um literal Turtle com idioma pt-br, escapando aspas.

    Marcar o idioma importa: é o que permite a um vocabulário multilíngue
    conviver no mesmo grafo mais adiante.
    """
    return '"%s"@pt-br' % str(t).replace('"', '\\"')


# ---------------------------------------------------------------------------
# BLOCO 2 — Linha de comando e leitura do YAML
# ---------------------------------------------------------------------------

p = argparse.ArgumentParser()
p.add_argument('entrada')
p.add_argument('-o', '--saida', required=True)
a = p.parse_args()

doc = yaml.safe_load(open(a.entrada, encoding='utf-8'))

# `out` acumula as linhas do Turtle; `w` é só um atalho para não repetir
# out.append() dezenas de vezes.
# `alinhamentos` é separado porque essas triplas vão todas juntas no fim do
# arquivo, depois dos conceitos, para ficarem legíveis em bloco.
out, alinhamentos = [], []
w = out.append


# ---------------------------------------------------------------------------
# BLOCO 3 — Cabeçalho e declaração de prefixos
# ---------------------------------------------------------------------------

w('# Vocabulários controlados para a ontologia catalogo_metadados.')
w('# Gerado por gerar_vocabulario.py a partir de ' + a.entrada + '.')
w('# Os conceitos foram derivados por leitura das descrições das tabelas')
w('# analisadas; nenhum destes metadados existe no padrão atual do catálogo.')
w('')
w('@prefix skos: <http://www.w3.org/2004/02/skos/core#> .')
w('@prefix dct:  <http://purl.org/dc/terms/> .')
w('@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .')
w('@prefix dcat: <http://www.w3.org/ns/dcat#> .')

# Os demais prefixos (cat, voc, prog) vêm do próprio YAML, para que trocar
# o namespace do projeto seja uma edição num lugar só.
for pre, ns in doc['prefixos'].items():
    w('@prefix %-5s <%s> .' % (pre + ':', ns))


# ---------------------------------------------------------------------------
# BLOCO 4 — Emissão de um conceito (e, recursivamente, dos filhos dele)
# ---------------------------------------------------------------------------

def emitir(conceito, pre, esquema_iri, pai, tipo):
    """Escreve um conceito em Turtle e desce para os conceitos sob ele.

    `pai` é None nos conceitos de topo. `tipo` é a classe do modelo
    (Assunto, EtapaDeEnsino ou Programa) e é a mesma para todo o esquema.
    """
    iri = '%s:%s' % (pre, conceito['id'])
    filhos = conceito.get('narrower', [])
    w('')

    # Dois tipos: skos:Concept dá a semântica de vocabulário; cat:<tipo> é o
    # que satisfaz o rdfs:range que o Tonto gerou para o atributo da Tabela.
    w('%s a skos:Concept, cat:%s ;' % (iri, tipo))

    # O componente do tipo de dado. É obrigatório no modelo, então sem esta
    # linha a validação SHACL acusa a falta em cada conceito.
    w('    cat:%s.codigo "%s" ;' % (tipo, conceito['id']))

    w('    skos:inScheme %s ;' % esquema_iri)

    # Conceito de topo se liga ao esquema; os demais se ligam ao pai.
    w('    %s ;' % ('skos:broader %s:%s' % (pre, pai) if pai
                    else 'skos:topConceptOf %s' % esquema_iri))
    w('    skos:prefLabel %s' % pt(conceito['rotulo']))

    # Daqui para baixo, cada campo opcional precisa fechar a linha anterior
    # com ';' antes de acrescentar a sua. Por isso o out[-1] += ' ;'.
    if conceito.get('alt'):
        out[-1] += ' ;'
        w('    skos:altLabel %s' % ', '.join(pt(x) for x in conceito['alt']))
    if filhos:
        out[-1] += ' ;'
        w('    skos:narrower %s' % ', '.join('%s:%s' % (pre, f['id']) for f in filhos))

    # A última linha do bloco termina com ponto final.
    out[-1] += ' .'

    # Alinhamento com outro esquema, quando o YAML declarar um. Guardado
    # para o fim do arquivo em vez de emitido aqui.
    if conceito.get('alinhamento'):
        relacao, destino = conceito['alinhamento'].split()
        alinhamentos.append('%s skos:%s %s .' % (iri, relacao, destino))

    # Recursão: a profundidade da hierarquia é livre.
    for f in filhos:
        emitir(f, pre, esquema_iri, conceito['id'], tipo)


def contar(conceitos):
    """Conta conceitos incluindo todos os níveis abaixo. Só para o relatório."""
    return sum(1 + contar(c.get('narrower', [])) for c in conceitos)


# ---------------------------------------------------------------------------
# BLOCO 5 — Percorre os esquemas do YAML
# ---------------------------------------------------------------------------

for esq in doc['esquemas']:
    pre = esq['prefixo']
    iri = '%s:%s' % (pre, esq['id'])
    topos = esq['conceitos']

    w('')
    w('# =====================================================================')
    w('# %s — %d conceitos, %d de topo' % (esq['rotulo'], contar(topos), len(topos)))
    w('# =====================================================================')
    w('')

    # O esquema em si é um recurso: é ele que dá identidade ao vocabulário
    # e lista seus conceitos de topo.
    w('%s a skos:ConceptScheme ;' % iri)
    w('    skos:prefLabel %s ;' % pt(esq['rotulo']))
    w('    dct:description %s ;' % pt(esq['descricao']))
    w('    skos:hasTopConcept %s .' % ', '.join('%s:%s' % (pre, c['id']) for c in topos))

    for c in topos:
        emitir(c, pre, iri, None, esq['tipo'])

    # Reaproveitamento de vocabulário padrão: `assunto` é declarado como
    # subpropriedade de dcat:theme, o que torna o grafo legível por qualquer
    # ferramenta que entenda DCAT. Tripla aditiva — não altera nada do que o
    # Tonto gerou, só acrescenta.
    if esq.get('superpropriedade'):
        alinhamentos.append('cat:%s rdfs:subPropertyOf %s .'
                            % (esq['atributo'], esq['superpropriedade']))


# ---------------------------------------------------------------------------
# BLOCO 6 — Bloco final de alinhamentos
# ---------------------------------------------------------------------------

if alinhamentos:
    w('')
    w('# ---------------------------------------------------------------------')
    w('# Alinhamento dos atributos a vocabulário padrão, e dos esquemas entre')
    w('# si. A construção do eixo de programa revelou que alguns conceitos do')
    w('# eixo de assunto são, na verdade, programas: a duplicação fica')
    w('# registrada com skos:exactMatch em vez de corrigida, e a consolidação')
    w('# é indicada como trabalho futuro.')
    w('# ---------------------------------------------------------------------')
    w('')
    out.extend(alinhamentos)


# ---------------------------------------------------------------------------
# BLOCO 7 — Grava
# ---------------------------------------------------------------------------

open(a.saida, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('ok: %s — %d conceitos' % (a.saida, sum(contar(e['conceitos']) for e in doc['esquemas'])))
