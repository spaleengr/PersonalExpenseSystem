import sqlite3
from pathlib import Path

# definizione della funzione per inizializzare il database ed eseguire lo script SQL
def inizializza_database():

    cartella_progetto = Path(__file__).parent.parent

    percorso_db = cartella_progetto / "spese_personali_budget.db"
    percorso_sql = cartella_progetto / "sql" / "database.sql"

    conn = sqlite3.connect("spese_personali_budget.db")

    conn.execute("PRAGMA foreign_keys = ON")

    with open(percorso_sql, "r") as file: 
        script_sql = file.read()

    conn.executescript(script_sql)

    return conn


# definizione della funzione per la gestione delle categorie
def gestione_categorie(conn):

    print("\n---------------------------")
    print("    GESTIONE CATEGORIE")
    print("---------------------------")

    nome_categoria = input("Inserisci il nome della categoria: ")
    nome_categoria = nome_categoria.strip()

    if nome_categoria == "":
        print("Errore: il nome della categoria non può essere vuoto.")
        return

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM categorie WHERE nome_categoria = ?",
        (nome_categoria,)
    )
    
    categoria = cursor.fetchone()

    if categoria is not None:
        print("Errore: la categoria esiste già.")
    else:
        cursor.execute(
            "INSERT INTO categorie (nome_categoria) VALUES (?)",
            (nome_categoria,)
        )
        conn.commit()

        print("Categoria inserita correttamente.")

# definizione della funzione per l'inserimento di una spesa
def inserisci_spesa(conn):

    print("\n---------------------------")
    print("     INSERIMENTO SPESA")
    print("---------------------------")

    data = input("Inserisci la data (YYYY-MM-DD): ")
    data = data.strip()

    if data == "":
        print("Errore: la data inserita è vuota.")
        return

    if len(data) != 10 or data[4] != "-" or data[7] != "-":
        print("Errore: il formato della data non è valido. Il formato corretto è YYYY-MM-DD")
        return

    anno = data[0:4]
    mese = data[5:7]
    giorno = data[8:10]

    if not (anno.isdigit() and mese.isdigit() and giorno.isdigit()):
        print("Errore: inserire una data valida.")
        return

    mese = int(mese)
    giorno = int(giorno)

    if mese < 1 or mese > 12:
        print("Errore: mese non valido.")
        return

    if giorno < 1 or giorno > 31:
        print("Errore: giorno non valido.")
        return

    importo = input("Inserisci l'importo: ")
    importo = importo.strip()

    if not importo.replace(".", "", 1).isdigit():
        print("Errore: inserire un importo numerico valido. Utilizzare il punto per le cifre decimali")
        return

    importo = float(importo)

    if importo <= 0:
        print("Errore: l'importo deve essere maggiore di zero.")
        return

    nome_categoria = input("Inserisci la categoria: ")
    nome_categoria = nome_categoria.strip()

    if nome_categoria == "":
        print("Errore: il nome della categoria non può essere vuoto.")
        return

    cursor = conn.cursor()

    cursor.execute(
        "SELECT id_categoria FROM categorie WHERE nome_categoria = ?",
        (nome_categoria,)
    )

    categoria = cursor.fetchone()

    if categoria is None:
        print("Errore: la categoria non esiste.")
        return

    id_categoria = categoria[0]

    descrizione = input("Inserisci una descrizione (facoltativa): ")
    descrizione = descrizione.strip()

    cursor.execute(
        """INSERT INTO spese
        (data_spesa, importo, id_categoria, descrizione)
        VALUES (?, ?, ?, ?)""",
        (data, importo, id_categoria, descrizione)
    )

    conn.commit()

    print("Spesa inserita correttamente.")

# definizione della funzione per la gestione dei budget
def definisci_budget(conn):

    print("\n---------------------------")
    print("DEFINIZIONE BUDGET MENSILE")
    print("---------------------------")

    mese = input("Inserisci il mese (YYYY-MM): ")
    mese = mese.strip()

    if mese == "":
        print("Errore: la data inserita è vuota.")
        return

    if len(mese) != 7 or mese[4] != "-":
        print("Errore: formato mese non valido. Il formato corretto è YYYY-MM")
        return

    anno = mese[0:4]
    numero_mese = mese[5:7]

    if not (anno.isdigit() and numero_mese.isdigit()):
        print("Errore: inserire una data valida.")
        return

    numero_mese = int(numero_mese)

    if numero_mese < 1 or numero_mese > 12:
        print("Errore: mese non valido.")
        return

    nome_categoria = input("Inserisci il nome della categoria: ")
    nome_categoria = nome_categoria.strip()

    if nome_categoria == "":
        print("Errore: il nome della categoria non può essere vuoto.")
        return

    importo_budget = input("Inserisci l'importo del budget: ")
    importo_budget = importo_budget.strip()

    if not importo_budget.replace(".", "", 1).isdigit():
        print("Errore: inserire un importo numerico valido. Utilizzare il punto per le cifre decimali")
        return

    importo_budget = float(importo_budget)

    if importo_budget <= 0:
            print("Errore: il budget deve essere maggiore di zero.")
            return

    cursor = conn.cursor()

    cursor.execute(
        "SELECT id_categoria FROM categorie WHERE nome_categoria = ?",
        (nome_categoria,)
    )

    categoria = cursor.fetchone()

    if categoria is None:
        print("Errore: la categoria non esiste.")
        return

    id_categoria = categoria[0]

    cursor.execute(
        "SELECT id_budget FROM budget WHERE mese = ? AND id_categoria = ?",
        (mese, id_categoria)
    )

    budget_esistente = cursor.fetchone()

    if budget_esistente is None:
        cursor.execute(
            """INSERT INTO budget 
            (mese, id_categoria, importo_budget) 
            VALUES (?, ?, ?)""",
            (mese, id_categoria, importo_budget)
        )
        print("Budget mensile salvato correttamente.")
    else:
        cursor.execute(
            """UPDATE budget SET importo_budget = ?
            WHERE mese = ? AND id_categoria = ?""",
            (importo_budget, mese, id_categoria)
        )
        print("Budget mensile aggiornato correttamente.")

    conn.commit()

# definizione della funzione report totale spese per categoria
def report_spese_categoria(conn):

    print("\n---------------------------")
    print("REPORT SPESE PER CATEGORIA")
    print("---------------------------")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            categorie.nome_categoria, 
            SUM(spese.importo) 
        FROM categorie 
        LEFT JOIN spese 
            ON categorie.id_categoria = spese.id_categoria 
        GROUP BY categorie.id_categoria
    """)

    risultati = cursor.fetchall()

    print("\nCategoria........Totale speso\n")

    for categoria, totale in risultati:
        if totale is None:
            totale = 0
        print(categoria, "........", format(totale, ".2f"), "euro")

# definizione della funzione report confronto spese e budget
def report_spese_budget(conn):

    print("\n------------------------------")
    print("REPORT SPESE MENSILI VS BUDGET")
    print("------------------------------")

    mese = input("Inserisci il mese (YYYY-MM): ")
    mese = mese.strip()

    if mese == "":
        print("Errore: la data inserita è vuota.")
        return

    if len(mese) != 7 or mese[4] != "-":
        print("Errore: formato data non valido. Il formato corretto è YYYY-MM")
        return

    anno_s = mese[0:4]
    mese_s = mese[5:7]

    if not (anno_s.isdigit() and mese_s.isdigit()):
        print("Errore: inserire una data valida.")
        return

    mese_s = int(mese_s)

    if mese_s < 1 or mese_s > 12:
        print("Errore: mese non valido.")
        return

    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            categorie.nome_categoria, 
            budget.importo_budget, 
            SUM(spese.importo)
        FROM budget 
        JOIN categorie 
            ON budget.id_categoria = categorie.id_categoria
        LEFT JOIN spese 
            ON budget.id_categoria = spese.id_categoria
            AND substr(spese.data_spesa, 1, 7) = budget.mese
            WHERE budget.mese = ?
        GROUP BY budget.id_categoria
    """, (mese,))

    risultati = cursor.fetchall()

    if risultati == []:
        print("Non sono presenti budget per il mese selezionato.")
        return

    print("\nMese:", mese)

    for categoria, budget, speso in risultati:
        if speso is None:
            speso = 0

        print("\nCategoria:", categoria)
        print("Budget:", format(budget, ".2f"), "euro")
        print("Speso:", format(speso, ".2f"), "euro")

        if speso > budget:
            print("Stato: SUPERAMENTO BUDGET")
        else:
            print("Stato: BUDGET RISPETTATO")

# definizione della funzione report elenco completo spese per data
def report_elenco_spese(conn):

    print("\n---------------------------")
    print("ELENCO COMPLETO DELLE SPESE")
    print("---------------------------")
    print("")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            spese.data_spesa, 
            categorie.nome_categoria, 
            spese.importo, 
            spese.descrizione 
        FROM spese 
        JOIN categorie 
            ON spese.id_categoria = categorie.id_categoria 
        ORDER BY spese.data_spesa DESC
    """)

    risultati = cursor.fetchall()

    print(
        f"{'Data':<12}"
        f"{'Categoria':<16}"
        f"{'Importo':<10}"
        f"{'Descrizione'}"
    )   
    print("")

    for data, categoria, importo, descrizione in risultati:
        print(
            f"{data:<12}"
            f"{categoria:<16}"
            f"{importo:<10.2f}" 
            f"{descrizione or ''}" 
        )


# definizione della funzione per il sottomenu dei report
def menu_visualizza_report(conn):

    while True:
        print("\n---------------------------")
        print("      MENU DEI REPORT")
        print("---------------------------")
        print("1. Totale spese per categoria")
        print("2. Spese mensili vs budget")
        print("3. Elenco completo delle spese")
        print("4. Ritorna al menu principale")
        print("---------------------------")

        scelta = input("Inserisci la tua scelta: ")
        scelta = scelta.strip()

        if scelta == "1":
            report_spese_categoria(conn)
        elif scelta == "2":
            report_spese_budget(conn)
        elif scelta == "3":
            report_elenco_spese(conn)
        elif scelta == "4":
            print("Ritorno al menu principale.")
            break
        else:
            print("Scelta non valida. Riprovare.")

# definizione della funzione per il menu principale
def menu_principale():

    while True:
        print("\n---------------------------")
        print("  SISTEMA SPESE PERSONALI")
        print("---------------------------")
        print("1. Gestione Categorie")
        print("2. Inserisci Spesa")
        print("3. Definisci Budget Mensile")
        print("4. Visualizza Report")
        print("5. Esci")
        print("---------------------------")

        scelta = input("Inserisci la tua scelta: ")
        scelta = scelta.strip()

        if scelta == "1":
            gestione_categorie(conn)
        elif scelta == "2":
            inserisci_spesa(conn)
        elif scelta == "3":
            definisci_budget(conn)
        elif scelta == "4":
            menu_visualizza_report(conn)
        elif scelta == "5":
            print("Grazie per aver utilizzato il gestionale. Arrivederci")
            break
        else:
            print("Scelta non valida. Riprovare.")


conn = inizializza_database()

print("Benvenuto nel gestionale per le tue spese personali")
print("ecco il menu principale")

menu_principale()