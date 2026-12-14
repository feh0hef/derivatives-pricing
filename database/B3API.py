import json
from pathlib import Path
import requests
import pandas as pd
from tools.standard import bussiness_days_to_maturity
import pprint

def get_b3_data(derivatives=None):
    """
    Dados da B3 via API.

    Args:
        derivatives (list[str], optional):
            Defaults: ["DI1", "FRC", "DAP"].

    Return:
        list[dict]: JSON
    """

    data = []  
    if derivatives is None:
        derivatives = ["DI1", "FRC", "DAP", "WDO"]
    
    for each in derivatives:

        url = "https://cotacao.b3.com.br/mds/api/v1/DerivativeQuotation/" + each

        try:
            rqts = requests.get(url, timeout=10)
            
        except requests.exceptions.RequestException as e:
            print("Error in request: ", e)
            exit()

        try:
            text = rqts.text
            json_rqts = json.loads(text)
           
        except json.JSONDecodeError as e:
            print("Error decoding JSON: ", e)
            exit()

        data.append(json_rqts)

    with open("database\\DerivativesQuotation.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    return print('[SUCESS] Dados via API B3 salvos em DerivativesQuotation.json')

def ETLFuturos():
    """
    Carrega as cotações salvas e calcula os dias úteis até o vencimento.
    """
    
    dados = pd.read_json(r"database\DerivativesQuotation.json", encoding="utf-8")

    r = []
    col = ["symb", "avgrPric", "mytyyCode", "tradQty"]

    for d in dados.to_dict(orient="records"):
        quote_date = (d.get("Msg") or {}).get("dtTm")

        for security in d.get("Scty") or []:
            
            quotation = security.get("SctyQtn") or {}
            asset = security.get("asset") or {}
            summary = asset.get("AsstSummry") or {}
            average_price = quotation.get("avrgPric")

            if asset.get("code") == "WDO":

                buy_price = (security.get("buyOffer") or {}).get("price")
                sell_price = (security.get("sellOffer") or {}).get("price")
                average_price = None

                if buy_price is not None and sell_price is not None:
                    average_price = (buy_price + sell_price) / 2
            r.append(
                {
                    "symb": security.get("symb"),
                    "avgrPric": average_price,
                    "mytyyCode": summary.get("mtrtyCode"),
                    "tradQty": summary.get("tradQty"),
                    "quote_date": quote_date,
                }
            )

    frame = pd.DataFrame(r, columns=[*col, "quote_date"])
    frame["tradQty"] = frame["tradQty"].astype("Int64")

    quote_dates = pd.to_datetime(frame["quote_date"], errors="coerce")
    maturity_dates = pd.to_datetime(frame["mytyyCode"], errors="coerce")

    valid_dates = quote_dates.notna() & maturity_dates.notna()

    frame["bd"] = pd.Series(pd.NA, index=frame.index, dtype="Int64")

    if valid_dates.any():
        frame.loc[valid_dates, "bd"] = bussiness_days_to_maturity(
            maturity_dates[valid_dates],
            start_date=quote_dates[valid_dates],
            holidays_path=r"database\feriados_nacionais.json",
            _cached_holidays=[None],
        )

    result = frame[[*col, "bd"]]
    result.to_json(r"database\FuturosDados.json", orient="records", force_ascii=False, indent=4)
    print("[SUCESS] Dados dos futuros salvos em FuturosDados.json")
    
    return result

def USDBCB(data: str | None = None):
    """Consulta a cotação do dólar do dia na API do Banco Central."""

    if data is None:
        data = pd.Timestamp.now(tz="America/Sao_Paulo").strftime("%m-%d-%Y")

    link = f"https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao=@dataCotacao)?@dataCotacao='{data}'&$top=100&$format=json&$select=cotacaoCompra,cotacaoVenda,dataHoraCotacao"
    requisicao = requests.get(link, timeout=10)
    requisicao.raise_for_status()

    colunas = ["cotacaoCompra", "cotacaoVenda", "dataHoraCotacao"]
    tabela_informacoes = pd.DataFrame(requisicao.json()["value"], columns=colunas)
    data_hora = tabela_informacoes.pop("dataHoraCotacao")
    tabela_informacoes["dataCotacao"] = data_hora.str.split(" ", n=1).str[0]

    tabela_informacoes.to_json(
        "database/USDBCB.json", orient="records", force_ascii=False, indent=4)
    
    print("[SUCESS] Dados da cotação via BC salvos em USDBCB.json")
    return tabela_informacoes
