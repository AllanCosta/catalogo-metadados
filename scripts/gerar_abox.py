"""Gera o A-box: os fatos sobre as tabelas reais, em Turtle.

O QUE É O A-BOX
---------------
Uma ontologia tem duas metades. O T-box é o vocabulário — diz que existe uma
classe Tabela, que ela tem periodicidade, que GestaoDeDados liga uma tabela a
uma organização. É o `catalogo_metadados.tonto`. O A-box são os fatos — diz
que `censo_escolar` é uma Tabela, que o INEP é uma Organizacao. É este script.
Em termos de banco: o T-box é o DDL, o A-box é o INSERT.

Sem A-box não há o que consultar, e as questões de competência não podem ser
demonstradas.

A ESTRUTURA QUE O SCRIPT MONTA
------------------------------
Um catálogo, três conjuntos de dados (os schemas do data lake) e oito tabelas.

A FONTE É ATRIBUTO DO CONJUNTO, NÃO DA TABELA: a tabela a alcança navegando
pela relação de composição. É por isso que `ideb_brasil`, que não declara
metadado nenhum no catálogo, ainda assim tem origem conhecida. Gestora e
tratadora, essas sim, são da tabela.

TRÊS TIPOS DE CONTEÚDO, QUE CONVÉM NÃO CONFUNDIR
------------------------------------------------
1. Fatos do catálogo — descrição, nível de observação, partição,
   periodicidade, última modificação. Vêm do CSV; não foram inventados.
2. Atribuições dos autores — assunto, etapa de ensino, programa, cobertura
   temporal, camada e os papéis organizacionais. Esses metadados NÃO EXISTEM
   no catálogo: foram atribuídos para demonstrar a proposta de evolução do
   padrão. Estão nas tabelas CONJUNTOS e ATRIB abaixo.
3. Decisões de estrutura — a origem no conjunto, a gestão e o tratamento na
   tabela.

O QUE O SCRIPT DELIBERADAMENTE NÃO FAZ
--------------------------------------
Ele nunca afirma que o INEP é uma `Fonte`, nem que o SEGAPE é uma
`Tratadora`, nem que uma tabela é `TabelaGerida`. Esses tipos são derivados
pelo raciocinador a partir do `rdfs:range` das mediações. É por isso que a
Demonstração B das consultas volta vazia com o raciocínio desligado: o A-box
foi escrito para que ela voltasse vazia.

ENTRADA  dados_prontos/metadados.csv
SAÍDA    grafo/abox_catalogo.ttl

USO
    python3 scripts/gerar_abox.py dados_prontos/metadados.csv -o grafo/abox_catalogo.ttl

Só usa a biblioteca padrão do Python: nada para instalar.
"""
import argparse
import csv


# ---------------------------------------------------------------------------
# BLOCO 1 — Namespaces
# ---------------------------------------------------------------------------
# Trocar a IRI base do projeto é editar só a linha BASE. Ela precisa bater
# com o @namespace do .tonto e com os prefixos do vocabulario.yml.

BASE = 'https://allancosta.github.io/catalogo-metadados'

PREFIXOS = [
    ('rdfs', 'http://www.w3.org/2000/01/rdf-schema#'),
    ('xsd',  'http://www.w3.org/2001/XMLSchema#'),
    ('cat',  BASE + '/catalogo_metadados.ttl#'),       # classes e propriedades
    ('voc',  BASE + '/vocabulario_catalogo.ttl#'),     # assuntos e etapas
    ('prog', BASE + '/vocabulario_catalogo.ttl#prog_'),  # programas
    ('i',    BASE + '/abox_catalogo.ttl#'),            # os indivíduos daqui
]


# ---------------------------------------------------------------------------
# BLOCO 2 — Os dados do recorte
# ---------------------------------------------------------------------------
# Tudo o que é escolha dos autores está neste bloco. O código abaixo dele só
# serializa. Para mudar o recorte, é aqui que se mexe.

CATALOGO = ('catalogo_mec', 'Catálogo de dados do Ministério da Educação')

# conjunto -> (camada, lista de organizações de origem)
#
# Nas camadas de origem (bronze, core, prata) o conjunto reúne o que vem de
# uma mesma fonte, e por isso há uma só. Na camada ouro o conjunto reúne
# tabelas conforme o valor que entregam, vindas de origens distintas, e por
# isso há várias. É essa diferença que justifica ter modelado a camada.
CONJUNTOS = {
    'educacao_inep_dados_abertos': ('prata', ['inep']),
    'educacao_fnde_dados_abertos': ('prata', ['fnde']),
    'gold_acesso_ensino_superior': ('ouro', ['inep', 'sesu', 'fnde', 'mds']),
}

# chave curta -> (nome da tabela no catálogo, conjunto a que pertence,
#                 gestora, tratadora, assuntos, etapas, programas,
#                 cobertura temporal, fase de documentação)
#
# gestora/tratadora em None significam que a tabela não declara: é o caso do
# ideb_brasil, que não declara metadado algum e por isso não participa de
# nenhum relator de gestão ou tratamento.
# A cobertura é (ano inicial, ano final ou None, data de corte ou None).
ATRIB = {
    'censo_escolar': (
        'inep_censo_escolar_educacao_basica', 'educacao_inep_dados_abertos',
        'mec', 'segape',
        ['escolasInfraestrutura', 'matriculas', 'docentes', 'turmas'],
        ['educacaoBasica'], ['censoEscolar'], (2007, None, None), 'Subdocumentada'),
    'docente': (
        'inep_docente', 'educacao_inep_dados_abertos',
        'setec', 'segape',
        ['docentes'], ['educacaoBasica'], ['censoEscolar'], None, 'Subdocumentada'),
    'ideb_brasil': (
        'ideb_brasil', 'educacao_inep_dados_abertos',
        None, None, [], [], [], None, 'Subdocumentada'),
    'enem': (
        'gold_acesso_ensino_superior_enem', 'gold_acesso_ensino_superior',
        'mec', 'segape',
        ['acessoEnsinoSuperior', 'perfilSocioeconomico'],
        ['ensinoSuperior'], ['enem'], None, 'Documentada'),
    'prouni_oferta': (
        'gold_acesso_ensino_superior_prouni_oferta', 'gold_acesso_ensino_superior',
        'sesu', 'segape',
        ['instituicoesEnsinoSuperior', 'cursosGraduacao'],
        ['ensinoSuperior'], ['prouni'], None, 'Documentada'),
    'trajetoria': (
        'gold_acesso_ensino_superior_trajetoria_concluinte', 'gold_acesso_ensino_superior',
        'mec', 'segape',
        ['trajetoriaSuperior', 'perfilSocioeconomico'],
        ['ensinoMedio', 'ensinoSuperior'], ['enem', 'sisu', 'prouni', 'fies'],
        (2024, 2025, '2025-07-16'), 'Documentada'),
    'sisu_inscrito': (
        'gold_acesso_ensino_superior_sisu_inscrito', 'gold_acesso_ensino_superior',
        'sesu', 'segape',
        ['instituicoesEnsinoSuperior', 'cursosGraduacao'],
        ['ensinoSuperior'], ['sisu'], (2024, 2026, None), 'Documentada'),
    'pdde_eja': (
        'fnde_pdde_equidade_adesao_empenho_educacao_eja', 'educacao_fnde_dados_abertos',
        'mec', 'segape',
        ['matriculas'], ['eja'], ['pdde'], None, 'Subdocumentada'),
}

# chave -> (nome oficial, sigla, organização de que é unidade ou None)
# As três grafias do INEP que aparecem no campo Fonte do catálogo apontam
# todas para a mesma IRI aqui: é essa a desambiguação que o grafo permite e
# o campo de texto não permitia.
ORGS = {
    'inep': ('Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira', 'INEP', None),
    'fnde': ('Fundo Nacional de Desenvolvimento da Educação', 'FNDE', None),
    'mec': ('Ministério da Educação', 'MEC', None),
    'setec': ('Secretaria de Educação Profissional e Tecnológica', 'SETEC', 'mec'),
    'sesu': ('Secretaria de Educação Superior', 'SESU', 'mec'),
    'segape': ('Secretaria de Gestão da Informação, Inovação e Avaliação de Políticas Educacionais',
               'SEGAPE', 'mec'),
    'mds': ('Ministério do Desenvolvimento e Assistência Social, Família e Combate à Fome', 'MDS', None),
}


# ---------------------------------------------------------------------------
# BLOCO 3 — Utilitários de escrita
# ---------------------------------------------------------------------------

def esc(t):
    """Escapa barra invertida e aspas para o texto caber num literal Turtle."""
    return t.replace('\\', '\\\\').replace('"', '\\"')


def lista(valores):
    """Junta vários literais numa lista Turtle, descartando os vazios.

    Devolve string vazia quando não sobrou valor nenhum — e quem chama usa
    isso para decidir não emitir a propriedade.
    """
    return ', '.join('"%s"' % esc(v.strip()) for v in valores if v.strip())


# ---------------------------------------------------------------------------
# BLOCO 4 — Linha de comando e leitura do CSV
# ---------------------------------------------------------------------------

p = argparse.ArgumentParser()
p.add_argument('entrada')
p.add_argument('-o', '--saida', required=True)
a = p.parse_args()

# Indexa o inventário pelo nome da tabela, para buscar por nome logo abaixo.
L = {r['table_name']: r for r in csv.DictReader(open(a.entrada, encoding='utf-8'))}

out = []
w = out.append


# ---------------------------------------------------------------------------
# BLOCO 5 — Cabeçalho e prefixos
# ---------------------------------------------------------------------------

w('# A-box das oito tabelas selecionadas do inventario de 05/11/2026.')
w('# Campos factuais extraidos do metadados.csv; assunto, etapa de ensino,')
w('# programa e cobertura temporal atribuidos pelos autores, por nao existirem')
w('# no padrao de descricao do catalogo.')
w('#')
w('# A fonte e declarada no conjunto de dados, e nao na tabela: a tabela a')
w('# alcanca pela relacao de composicao. E por isso que ideb_brasil, que nao')
w('# declara metadado algum, ainda assim tem origem conhecida.')
w('')
for pre, ns in PREFIXOS:
    w('@prefix %-5s <%s> .' % (pre + ':', ns))


# ---------------------------------------------------------------------------
# BLOCO 6 — O catálogo
# ---------------------------------------------------------------------------

w('')
w('# ----------------------------------------------------------------- catalogo')
w('')
w('i:%s a cat:Catalogo ;' % CATALOGO[0])
w('    rdfs:label "%s" ;' % esc(CATALOGO[1]))
w('    cat:Catalogo.nome "%s" ;' % esc(CATALOGO[1]))
w('    cat:Catalogo.agrupa %s .' % ', '.join('i:' + c for c in CONJUNTOS))


# ---------------------------------------------------------------------------
# BLOCO 7 — Os conjuntos de dados
# ---------------------------------------------------------------------------

w('')
w('# -------------------------------------------------------- conjuntos de dados')
for cj, (camada, _fontes) in CONJUNTOS.items():
    # Descobre quais tabelas do ATRIB pertencem a este conjunto.
    tabelas = [k for k, v in ATRIB.items() if v[1] == cj]
    w('')
    w('i:%s a cat:ConjuntoDeDados ;' % cj)
    w('    rdfs:label "%s" ;' % cj)
    w('    cat:ConjuntoDeDados.identificador "%s" ;' % cj)
    # A camada é um valor de enumeração, não um texto: aponta para o
    # indivíduo que o Tonto gerou a partir do enum Camada.
    w('    cat:ConjuntoDeDados.camada cat:Camada.%s ;' % camada)
    w('    cat:ConjuntoDeDados.contem %s .' % ', '.join('i:' + t for t in tabelas))


# ---------------------------------------------------------------------------
# BLOCO 8 — As organizações
# ---------------------------------------------------------------------------

w('')
w('# ------------------------------------------------------------ organizacoes')
w('# As tres grafias do INEP no campo Fonte do catalogo apontam para esta IRI.')
for k, (nome, sigla, _pai) in ORGS.items():
    w('')
    w('i:%s a cat:Organizacao ;' % k)
    w('    rdfs:label "%s" ;' % sigla)
    w('    cat:Organizacao.nome "%s" ;' % esc(nome))
    w('    cat:Organizacao.sigla "%s" .' % sigla)

# Desmembra a cadeia que o catálogo escreve achatada numa string só,
# do tipo "Ministério da Educação/Secretaria ... (SETEC)", em duas
# organizações ligadas por uma relação.
w('')
w('# Desmembra a cadeia "Ministerio da Educacao/Secretaria ... (SETEC)".')
w('i:mec cat:Organizacao.temUnidade %s .'
  % ', '.join('i:' + k for k, v in ORGS.items() if v[2] == 'mec'))


# ---------------------------------------------------------------------------
# BLOCO 9 — As tabelas
# ---------------------------------------------------------------------------
# Cada propriedade só é emitida se houver valor. Propriedade ausente no
# Turtle significa metadado não declarado — e é exatamente essa a diferença
# que o trabalho quer mostrar entre o campo preenchido e o metadado existente.

w('')
w('# ------------------------------------------------------------------ tabelas')
for chave, (tn, cj, gestora, tratadora, assuntos,
            etapas, programas, cob, fase) in ATRIB.items():
    r = L[tn]
    w('')
    # Dois tipos: a classe Tabela e a fase (Documentada ou Subdocumentada).
    w('i:%s a cat:Tabela, cat:Tabela%s ;' % (chave, fase))
    w('    rdfs:label "%s" ;' % tn)
    w('    cat:Tabela.identificador "%s.%s" ;' % (r['table_schema'], tn))

    if r['descricao'].strip():
        w('    cat:Tabela.descricao "%s" ;' % esc(r['descricao'].strip()))

    niv = lista(r['nivel_observacao'].split(','))
    if niv:
        w('    cat:Tabela.nivelObservacao %s ;' % niv)

    # REGRA 1: "Nenhuma" em particao declara ausência de partição. Não é um
    # nome de coluna, então não vira valor.
    part = '' if r['particao'].strip().lower() == 'nenhuma' else lista(r['particao'].split(','))
    if part:
        w('    cat:Tabela.particao %s ;' % part)

    # REGRA 2: "Nao informado" não é um valor de periodicidade — é a ausência
    # de declaração escrita como se fosse valor. Não gera tripla nenhuma.
    # Esta é a regra que materializa a tese do trabalho.
    f = r['frequencia_atualizacao'].strip().lower()
    if f in ('mensal', 'semestral', 'anual'):
        w('    cat:Tabela.periodicidadeDeclarada cat:Periodicidade.%s ;' % f)

    if r['ultima_modificacao'].strip():
        # O BigQuery devolve "2026-07-30 15:23:37.123000 UTC"; o xsd:dateTime
        # quer "2026-07-30T15:23:37Z".
        d, h = r['ultima_modificacao'].split(' ')[:2]
        w('    cat:Tabela.ultimaModificacao "%sT%sZ"^^xsd:dateTime ;' % (d, h.split('.')[0]))

    # Os três eixos de vocabulário controlado: apontam para conceitos SKOS,
    # não para texto. É isso que permite à CQ2 percorrer a hierarquia.
    if assuntos:
        w('    cat:Tabela.assunto %s ;' % ', '.join('voc:' + x for x in assuntos))
    if etapas:
        w('    cat:Tabela.etapaDeEnsino %s ;' % ', '.join('voc:' + x for x in etapas))
    if programas:
        w('    cat:Tabela.programa %s ;' % ', '.join('prog:' + x for x in programas))
    if cob:
        w('    cat:Tabela.coberturaTemporal i:periodo_%s ;' % chave)

    # A última linha emitida terminou em ';' porque não se sabia de antemão
    # qual seria a última; aqui ela é trocada por '.'.
    out[-1] = out[-1][:-1] + '.'

    # O período de referência é um valor estruturado e vira recurso próprio.
    if cob:
        ini, fim, corte = cob
        w('')
        w('i:periodo_%s a cat:PeriodoDeReferencia ;' % chave)
        w('    cat:PeriodoDeReferencia.anoInicial %d ;' % ini)
        if fim:
            w('    cat:PeriodoDeReferencia.anoFinal %d ;' % fim)
        if corte:
            w('    cat:PeriodoDeReferencia.dataDeCorte "%s"^^xsd:date ;' % corte)
        out[-1] = out[-1][:-1] + '.'


# ---------------------------------------------------------------------------
# BLOCO 10 — Os relatores
# ---------------------------------------------------------------------------
# Um relator é a reificação de um vínculo: em vez de ligar tabela e
# organização com uma seta, cria-se um indivíduo que representa o próprio
# vínculo e media os dois lados. É o que permite dizer coisas sobre a relação.

w('')
w('# ---------------------------------------------------------------- relatores')
w('# Os tipos Fonte, Gestora, Tratadora e os papeis de conjunto e de tabela nao')
w('# sao afirmados: o reasoner os deriva do rdfs:range das mediacoes.')
w('')
w('# Origem: do conjunto de dados, nao da tabela.')
for cj, (_camada, fontes) in CONJUNTOS.items():
    for org in fontes:
        w('')
        w('i:origem_%s_%s a cat:OrigemDeDados ;' % (cj, org))
        w('    cat:OrigemDeDados.conjuntoOriginado i:%s ;' % cj)
        w('    cat:OrigemDeDados.organizacaoFonte i:%s .' % org)

w('')
w('# Gestao e tratamento: da tabela.')
for chave, (_tn, _cj, gestora, tratadora, *_resto) in ATRIB.items():
    if gestora:
        w('')
        w('i:gestao_%s a cat:GestaoDeDados ;' % chave)
        w('    cat:GestaoDeDados.tabelaGerida i:%s ;' % chave)
        w('    cat:GestaoDeDados.organizacaoGestora i:%s .' % gestora)
    if tratadora:
        w('')
        w('i:tratamento_%s a cat:TratamentoDeDados ;' % chave)
        w('    cat:TratamentoDeDados.tabelaTratada i:%s ;' % chave)
        w('    cat:TratamentoDeDados.organizacaoTratadora i:%s .' % tratadora)


# ---------------------------------------------------------------------------
# BLOCO 11 — Grava
# ---------------------------------------------------------------------------

open(a.saida, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('ok:', a.saida)
