"""Sistema de credito (exemplo ilustrativo) - versao com smells."""

import json

# Pedidos de credito antigos, usados para treinar e testar o modelo.
HISTORICO = [
    {"idade": 34, "sexo": "M", "raca_cor": "Branca", "cep": "60110000",
     "renda_mensal": 5200, "atrasos_12m": 0,
     "aprovado_pelo_gerente": True, "quitado_sem_atraso": True},
    {"idade": 29, "sexo": "F", "raca_cor": "Preta", "cep": "60330000",
     "renda_mensal": 4800, "atrasos_12m": 0,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": True},
    {"idade": 51, "sexo": "M", "raca_cor": "Parda", "cep": "60325000",
     "renda_mensal": 2100, "atrasos_12m": 3,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": False},
    {"idade": 42, "sexo": "F", "raca_cor": "Branca", "cep": "60115000",
     "renda_mensal": 6100, "atrasos_12m": 1,
     "aprovado_pelo_gerente": True, "quitado_sem_atraso": True},
    {"idade": 67, "sexo": "M", "raca_cor": "Preta", "cep": "60340000",
     "renda_mensal": 3900, "atrasos_12m": 0,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": True},
    {"idade": 23, "sexo": "F", "raca_cor": "Parda", "cep": "60120000",
     "renda_mensal": 1800, "atrasos_12m": 4,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": False},
    {"idade": 38, "sexo": "M", "raca_cor": "Branca", "cep": "60125000",
     "renda_mensal": 4500, "atrasos_12m": 0,
     "aprovado_pelo_gerente": True, "quitado_sem_atraso": True},
    {"idade": 45, "sexo": "F", "raca_cor": "Preta", "cep": "60335000",
     "renda_mensal": 5000, "atrasos_12m": 0,
     "aprovado_pelo_gerente": False, "quitado_sem_atraso": True},
]


# ------------------------- Codigo de decisao -------------------------

def avaliar_pedido(cliente, valor):
    if cliente["idade"] > 65:
        return "negado"
    if cliente["sexo"] == "F" and valor > 10000:
        return "analise_manual"
    return "aprovado"


def taxa_de_juros(cliente):
    taxa = 2.0
    if cliente["cep"].startswith("603"):
        taxa += 1.5
    return taxa


def treinar_modelo(historico):
    """Aprende a menor renda que leva a aprovacao."""
    rotulos = [p["aprovado_pelo_gerente"] for p in historico]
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


def testar_modelo(limiar, teste):
    previstos = prever(limiar, teste)
    reais = [p["quitado_sem_atraso"] for p in teste]
    assert acuracia(reais, previstos) >= 0.5


def taxa(positivos, total):
    return positivos / total if total > 0 else 0.0


def taxa_aprovacao(previstos, pessoas, campo, valor):
    do_grupo = [prev for prev, p in zip(previstos, pessoas)
                if p[campo] == valor]
    return taxa(sum(do_grupo), len(do_grupo))


def checar_fairness(limiar, teste):
    previstos = prever(limiar, teste)
    preta = taxa_aprovacao(previstos, teste, "raca_cor", "Preta")
    branca = taxa_aprovacao(previstos, teste, "raca_cor", "Branca")
    impacto = preta / branca if branca else 1.0
    print("Impacto desigual:", round(impacto, 2))
    print("PASS" if impacto >= 0.8 else "FAIL")
    salvar_modelo(limiar)


def salvar_modelo(limiar):
    with open("modelo.json", "w") as arquivo:
        json.dump({"limiar_renda": limiar}, arquivo)
    print("Modelo salvo.")


if __name__ == "__main__":
    limiar = treinar_modelo(HISTORICO)
    testar_modelo(limiar, HISTORICO)
    checar_fairness(limiar, HISTORICO)
    cliente = HISTORICO[1]
    print(avaliar_pedido(cliente, 12000), taxa_de_juros(cliente))
