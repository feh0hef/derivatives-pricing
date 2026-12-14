from database.B3API import get_b3_data, ETLFuturos, USDBCB

def main():
    "Para atualizar os dados e gerar Dataframe com itens essenciais"

    try:
        get_b3_data() 
        ETLFuturos()    
        USDBCB()
       
    except Exception as e:
        print("Error: ", e)

    return

if __name__ == "__main__":
    main()
