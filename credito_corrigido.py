"""Sistema de credito (exemplo ilustrativo) - versao corrigida."""

import json

# Pedidos de credito antigos, usados para treinar e testar o modelo.
HISTORICO = [
    {"idade": 34, "genero": "Homem", "raca_cor": "Branca", "cep": "60110000",
     "renda_mensal": 5200, "atrasos_12m": 0,
     "aprovado_pelo_gerente": True, "quitado_sem_atraso": True},
    {"idade": 29, "genero": "Mulher", "raca_cor": "Preta", "cep": "60330000",
     "renda_mensal": 4800, "atrasos_12m": 0,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": True},
    {"idade": 51, "genero": "Homem", "raca_cor": "Parda", "cep": "60325000",
     "renda_mensal": 2100, "atrasos_12m": 3,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": False},
    {"idade": 42, "genero": "Nao binario", "raca_cor": "Branca",
     "cep": "60115000", "renda_mensal": 6100, "atrasos_12m": 1,
     "aprovado_pelo_gerente": True, "quitado_sem_atraso": True},
    {"idade": 67, "genero": "Homem", "raca_cor": "Preta", "cep": "60340000",
     "renda_mensal": 3900, "atrasos_12m": 0,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": True},
    {"idade": 23, "genero": "Mulher", "raca_cor": None, "cep": "60120000",
     "renda_mensal": 1800, "atrasos_12m": 4,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": False},
    {"idade": 38, "genero": None, "raca_cor": "Branca", "cep": "60125000",
     "renda_mensal": 4500, "atrasos_12m": 0,
     "aprovado_pelo_gerente": True, "quitado_sem_atraso": True},
    {"idade": 45, "genero": "Mulher", "raca_cor": "Preta", "cep": "60335000",
     "renda_mensal": 5000, "atrasos_12m": 0,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": True},
]

IDADE_MINIMA = 18
LIMITE_IMPACTO = 0.8


class FairnessError(Exception):
    """Violacao de um requisito de fairness."""


# ------------------------- Codigo de decisao -------------------------

def avaliar_pedido(cliente, valor):
    # justificativa: a lei exige maioridade para contratar credito
    if cliente["idade"] < IDADE_MINIMA:
        return "negado"
    comprometimento = valor / (cliente["renda_mensal"] * 12)
    if comprometimento > 0.3:
        return "analise_manual"
    return "aprovado"


def taxa_de_juros(cliente):
    taxa = 2.0
    if cliente["atrasos_12m"] > 2:
        taxa += 1.5
    return taxa


def treinar_modelo(historico):
    """Aprende a menor renda associada ao pagamento sem atraso."""
    rotulos = [p["quitado_sem_atraso"] for p in historico]
    rendas = sorted({p["renda_mensal"] for p in historico})

    def acertos(limiar):
        return sum((p["renda_mensal"] >= limiar) == r
                   for p, r in zip(historico, rotulos))

    return max(rendas, key=acertos)


def prever(limiar, pessoas):
    return [p["renda_mensal"] >= limiar for p in pessoas]


# ----------------------- Codigo de verificacao -----------------------

def acuracia(reais, previstos):
    return sum(r == p for r, p in zip(reais, previstos)) / len(reais)


def testar_modelo_por_grupo(limiar, teste, campo="genero"):
    grupos = {p[campo] for p in teste if p[campo] is not None}
    for grupo in grupos:
        do_grupo = [p for p in teste if p[campo] == grupo]
        previstos = prever(limiar, do_grupo)
        reais = [p["quitado_sem_atraso"] for p in do_grupo]
        assert acuracia(reais, previstos) >= 0.5, f"grupo: {grupo}"


def taxa(positivos, total):
    return positivos / total if total > 0 else None


def taxa_aprovacao(previstos, pessoas, campo, valor):
    do_grupo = [prev for prev, p in zip(previstos, pessoas)
                if p[campo] == valor]
    return taxa(sum(do_grupo), len(do_grupo))


def checar_fairness(limiar, teste):
    previstos = prever(limiar, teste)
    preta = taxa_aprovacao(previstos, teste, "raca_cor", "Preta")
    branca = taxa_aprovacao(previstos, teste, "raca_cor", "Branca")
    if preta is None or not branca:
        raise FairnessError("impacto desigual nao pode ser calculado")
    impacto = preta / branca
    print("Impacto desigual:", round(impacto, 2))
    if impacto < LIMITE_IMPACTO:
        raise FairnessError(f"impacto desigual abaixo do limite: {impacto:.2f}")
    salvar_modelo(limiar)


def salvar_modelo(limiar):
    with open("modelo.json", "w") as arquivo:
        json.dump({"limiar_renda": limiar}, arquivo)
    print("Modelo salvo.")


if __name__ == "__main__":
    limiar = treinar_modelo(HISTORICO)
    testar_modelo_por_grupo(limiar, HISTORICO)
    try:
        checar_fairness(limiar, HISTORICO)
    except FairnessError as erro:
        print("Entrega bloqueada:", erro)
    cliente = HISTORICO[1]
    print(avaliar_pedido(cliente, 12000), taxa_de_juros(cliente))
