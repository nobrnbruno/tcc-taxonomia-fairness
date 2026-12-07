"""Prototipo de deteccao de fairness smells (taxonomia v1.0).

Modulo 1: analisa esquemas SQL (FS01, FS02, FS03).
Modulo 2: analisa codigo Python por meio da arvore sintatica (FS04 a FS09).

Uso:
    python3 detector.py ARQUIVO [ARQUIVO ...] [--gabarito gabarito.md]
"""

import ast
import re
import sys
from pathlib import Path

# Classificacao de cada smell nas tres facetas da taxonomia.
TAXONOMIA = {
    "FS01": ("Binary Gender Field", "Esquema", "Representacao", "Exclusao"),
    "FS02": ("Mandatory Sensitive Attribute", "Esquema", "Medicao",
             "Exclusao"),
    "FS03": ("Missing Social Identity Field", "Esquema", "Representacao",
             "Identidade desrespeitada"),
    "FS04": ("Sensitive Attribute in Decision Logic", "Codigo de decisao",
             "Algoritmico", "Discriminacao nas decisoes"),
    "FS05": ("Unhandled Proxy", "Codigo de decisao", "Medicao",
             "Discriminacao nas decisoes"),
    "FS06": ("Historical Decision Reuse", "Codigo de decisao", "Historico",
             "Discriminacao nas decisoes"),
    "FS07": ("Aggregate-Only Evaluation", "Codigo de verificacao",
             "Avaliacao", "Injustica nao detectada"),
    "FS08": ("Non-Blocking Fairness Check", "Codigo de verificacao",
             "Avaliacao", "Injustica nao detectada"),
    "FS09": ("Faulty Fairness Metric", "Codigo de verificacao", "Avaliacao",
             "Injustica nao detectada"),
}
# Smells cuja deteccao e parcialmente automatica, segundo as fichas.
CONFIRMACAO_MANUAL = {"FS03", "FS05", "FS06", "FS09"}

GENERO = {"sexo", "genero", "gender", "sex"}
SENSIVEIS = {"raca", "raca_cor", "cor", "etnia", "religiao", "deficiencia",
             "orientacao_sexual", "saude"}
SENSIVEIS_CODIGO = SENSIVEIS | GENERO | {"idade"}
PROXIES = {"cep", "bairro", "endereco", "nome", "escola"}
DECISAO_PASSADA = re.compile(r"aprovad|decisao|parecer")
METRICAS = {"acuracia", "accuracy_score", "precision_score", "recall_score",
            "f1_score"}
SALVAR = re.compile(r"salvar|save|dump")
VERIFICACAO = re.compile(r"^(test|testar|checar|verificar)|fairness")


# ------------------------- Modulo 1: esquema -------------------------

def analisar_sql(caminho):
    achados = []
    linhas = Path(caminho).read_text(encoding="utf-8").splitlines()
    tabela, inicio, colunas = None, 0, {}
    for numero, linha in enumerate(linhas, start=1):
        texto = linha.split("--")[0].strip()
        criar = re.match(r"CREATE TABLE (\w+)", texto, re.I)
        if criar:
            tabela, inicio, colunas = criar.group(1), numero, {}
            continue
        if tabela and texto.startswith(")"):
            achados += _checar_tabela(caminho, tabela, inicio, colunas)
            tabela = None
            continue
        coluna = re.match(r"(\w+)\s+(.+?),?$", texto)
        if tabela and coluna:
            colunas[coluna.group(1).lower()] = (numero, coluna.group(2))
    return achados


def _checar_tabela(caminho, tabela, inicio, colunas):
    achados = []
    for nome, (numero, definicao) in colunas.items():
        tipo = definicao.upper()
        opcoes = re.search(r"(CHECK\s*\(.*IN|ENUM)\s*\(([^)]*)\)", tipo)
        binario = "BOOLEAN" in tipo or "BIT" in tipo or (
            opcoes is not None and len(opcoes.group(2).split(",")) == 2)
        if nome in GENERO and binario:
            achados.append(("FS01", caminho, numero, f"coluna {nome}"))
        if nome in SENSIVEIS and "NOT NULL" in tipo:
            achados.append(("FS02", caminho, numero, f"coluna {nome}"))
    pessoa = "cpf" in colunas or "data_nascimento" in colunas
    tem_nome = any(c.startswith("nome") for c in colunas)
    if pessoa and tem_nome and "nome_social" not in colunas:
        achados.append(("FS03", caminho, inicio, f"tabela {tabela}"))
    return achados


# ------------------------- Modulo 2: codigo --------------------------

def _nomes(no):
    """Nomes de atributos citados em um trecho: x["campo"], x.campo e campo."""
    nomes = set()
    for filho in ast.walk(no):
        if isinstance(filho, ast.Constant) and isinstance(filho.value, str):
            nomes.add(filho.value.lower())
        elif isinstance(filho, ast.Attribute):
            nomes.add(filho.attr.lower())
        elif isinstance(filho, ast.Name):
            nomes.add(filho.id.lower())
    return nomes


def _nome_chamada(chamada):
    funcao = chamada.func
    if isinstance(funcao, ast.Name):
        return funcao.id
    if isinstance(funcao, ast.Attribute):
        return funcao.attr
    return ""


def _justificado(linhas, numero):
    anterior = linhas[numero - 2] if numero > 1 else ""
    return "# justificativa:" in anterior or "# justificativa:" in linhas[numero - 1]


def analisar_python(caminho):
    fonte = Path(caminho).read_text(encoding="utf-8")
    linhas = fonte.splitlines()
    arvore = ast.parse(fonte)
    achados = []
    for funcao in ast.walk(arvore):
        if not isinstance(funcao, ast.FunctionDef):
            continue
        if VERIFICACAO.search(funcao.name):
            achados += _checar_verificacao(caminho, funcao)
        else:
            achados += _checar_decisao(caminho, funcao, linhas)
        achados += _checar_metrica(caminho, funcao)
    return achados


def _checar_decisao(caminho, funcao, linhas):
    achados = []
    sensiveis, proxies = [], []
    for no in ast.walk(funcao):
        condicao = isinstance(no, (ast.If, ast.IfExp, ast.While))
        if condicao and not _justificado(linhas, no.lineno):
            nomes = _nomes(no.test)
            if nomes & SENSIVEIS_CODIGO:
                sensiveis.append(no.lineno)
            if nomes & PROXIES:
                proxies.append(no.lineno)
        if isinstance(no, ast.Call) and _nome_chamada(no) == "fit":
            if _nomes(no) & SENSIVEIS_CODIGO:
                sensiveis.append(no.lineno)
        if isinstance(no, ast.Subscript) and isinstance(no.slice, ast.Constant):
            chave = str(no.slice.value).lower()
            if DECISAO_PASSADA.search(chave):
                achados.append(("FS06", caminho, no.lineno,
                                f"{funcao.name}: usa '{chave}'"))
    if sensiveis:
        achados.append(("FS04", caminho, min(sensiveis),
                        f"{funcao.name}: linhas {sorted(set(sensiveis))}"))
    if proxies:
        achados.append(("FS05", caminho, min(proxies),
                        f"{funcao.name}: linhas {sorted(set(proxies))}"))
    return achados


def _checar_verificacao(caminho, funcao):
    achados = []
    chamadas = [no for no in ast.walk(funcao) if isinstance(no, ast.Call)]
    nomes = _nomes(funcao)
    calcula_metrica = any(_nome_chamada(c) in METRICAS for c in chamadas)
    agrupa = bool(nomes & (SENSIVEIS_CODIGO | {"grupo", "grupos", "campo"}))
    if funcao.name.startswith(("test", "testar")) and calcula_metrica \
            and not agrupa:
        achados.append(("FS07", caminho, funcao.lineno, funcao.name))

    compara_limite = any(isinstance(no, ast.Compare)
                         for c in chamadas if _nome_chamada(c) == "print"
                         for no in ast.walk(c))
    tem_raise = any(isinstance(no, ast.Raise) for no in ast.walk(funcao))
    salva_sem_condicao = [s.lineno for s in funcao.body
                          if isinstance(s, ast.Expr)
                          and isinstance(s.value, ast.Call)
                          and SALVAR.search(_nome_chamada(s.value))]
    if compara_limite and salva_sem_condicao and not tem_raise:
        achados.append(("FS08", caminho, salva_sem_condicao[0], funcao.name))
    return achados


def _checar_metrica(caminho, funcao):
    for no in ast.walk(funcao):
        divisao_com_zero = (
            isinstance(no, ast.IfExp)
            and isinstance(no.body, ast.BinOp)
            and isinstance(no.body.op, ast.Div)
            and isinstance(no.orelse, ast.Constant)
            and no.orelse.value == 0)
        if divisao_com_zero:
            return [("FS09", caminho, no.lineno,
                     f"{funcao.name}: divisao por zero vira 0")]
    return []


# --------------------------- Execucao --------------------------------

def ler_gabarito(caminho):
    esperado = set()
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        partes = [p.strip() for p in linha.split("|")]
        if len(partes) > 4 and re.fullmatch(r"FS\d\d", partes[1]):
            esperado.add((partes[1], partes[3]))
    return esperado


def main(argumentos):
    gabarito = None
    if "--gabarito" in argumentos:
        indice = argumentos.index("--gabarito")
        gabarito = ler_gabarito(argumentos[indice + 1])
        argumentos = argumentos[:indice] + argumentos[indice + 2:]

    achados = []
    for arquivo in argumentos:
        if arquivo.endswith(".sql"):
            achados += analisar_sql(arquivo)
        elif arquivo.endswith(".py"):
            achados += analisar_python(arquivo)

    print(f"{len(achados)} smell(s) encontrado(s)\n")
    for ident, arquivo, linha, local in sorted(achados):
        nome, artefato, origem, impacto = TAXONOMIA[ident]
        aviso = " [confirmar manualmente]" if ident in CONFIRMACAO_MANUAL else ""
        print(f"{ident} {nome}{aviso}")
        print(f"     {Path(arquivo).name}, linha {linha}: {local}")
        print(f"     {artefato} | {origem} | {impacto}")

    encontrados = {(i, Path(a).name) for i, a, _, _ in achados}
    if gabarito is not None:
        print("\nComparacao com o gabarito")
        print("  detectados:     ", len(encontrados & gabarito))
        print("  nao detectados: ", sorted(i for i, _ in gabarito - encontrados))
        print("  falsos positivos:", sorted(i for i, _ in encontrados - gabarito))


if __name__ == "__main__":
    main(sys.argv[1:])
