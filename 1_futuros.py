import pandas as pd

dataFuturos = pd.read_json(r"database\DerivativesQuotation.json", encoding="utf-8")

#O uso de inteligencia artificial, não é recomendado. Uma vez que estaremos avaliando a construção lógica e não o resultado.
#Além disso, seu código será reaproveitado por você em exercicios futuros.

def DIFuturo(taxa: float, bd: int):
    "[Atividade] Crie uma função que retorne para o DI Futuro: O PU, o Dv01 (via derivada), Carry de 1 dia"

    return PU, DV01, Carry
    
def Interpolação(taxas: list, bd: list, bdref: int):
    "[Atividade] Interpole os contratos de DI Futuro (deixe explicito qual conveção usou)"
    "Plote o grafico e retorne a taxa de refencia para 20/08/2033"
    #Dica: Utilize a função em 'tools' para calcular os dias uteis ate o data de referencia

    return plot, taxaref