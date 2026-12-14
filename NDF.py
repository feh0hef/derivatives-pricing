import pandas as pd

dataFuturos = pd.read_json(r"database\DerivativesQuotation.json", encoding="utf-8")

#talvez seja necessario criar outras funções ou re-utilizar funções já criadas para terminar essa atividade.

def Cupom_Curve():
    "[Atividade] Construa a curva de Cupom Limpo e plote a mesma interpolada."
    #DICAS: 
    # 1. Lembre-se que o contrato de FRC é um forward, enquanto o de DI um contrato spot.
    # 2. Utilize o primeiro vcto do dolar futuro atual como base

    return