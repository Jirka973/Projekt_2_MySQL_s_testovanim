from datetime import datetime 
import mysql.connector


# Vytvoření kurzoru pro provádění SQL příkazů.
# Před spuštěním nezapomeň vyplnit své přihlašovací údaje k MySQL databázi v proměnných password a database. 
def pripojeni_k_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="XXXX",  
            database="XXXX"  
        )
        return conn

    except mysql.connector.Error as err:
        print(f"Chyba při připojování: {err}\n") 


# Funkce pro přidání úkolu do databáze.
def pridat_ukol_do_db(nazev, popis):
    
    conn = None
    cursor = None
    try:
        conn = pripojeni_k_db()
        if conn is None:
            print("Nepodařilo se připojit k databázi.\n")
            return
        cursor = conn.cursor() 
        
        cursor.execute("INSERT INTO spravce_ukolu (Nazev, Popis, Datum_vytvoreni) VALUES (%s, %s, %s)", (nazev, popis, datum))
        conn.commit()


        # Cursor.rowcount vrací počet řádků ovlivněných posledním SQL příkazem. 
        # Pokud je počet řádků větší než 0, znamená to, že úkol byl úspěšně uložen do databáze. 
        # Pakliže je počet řádků roven 0, znamená to, že úkol nebyl uložen a zobrazí se chybová zpráva.
        if cursor.rowcount == 1:
            print(f"Úkol '{nazev}' byl úspěšně uložen do databáze.\n")

        else:
            print(f"Úkol '{nazev}' se nepodařilo uložit.\n")
       
    except mysql.connector.Error as err:
        print(f"Chyba při ukládání úkolu do databáze: {err}\n")
    #finally zajiš´tuje, že se kurzor a připojení k databázi vždy uzavřou, i když dojde k chybě během vkládání úkolu. Pokud je kurzor otevřený, zavře se, a pokud je připojení otevřené, také se zavře. Nakonec se zobrazí zpráva o uzavření připojení k databázi.
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        print("Připojení k databázi bylo uzavřeno.\n")    


# Toto formátuje datum a čas do formátu "YYYY-MM-DD" a uloží ho do proměnné datum. 
# Tato proměnná se pak používá při vkládání nového úkolu do databáze, aby se zaznamenal datum vytvoření úkolu bez času.
# Kdyby se měl ukládat i čas, tak by se místo proměnné datum použilo CURDATE() v SQL příkazu, který by automaticky vložil aktuální datum a čas do databáze.
now=datetime.now()
datum = now.strftime("%Y-%m-%d")



# Funkce pro vytvoření tabulky v databázi.
def vytvoreni_tabulky():
    
    conn = None
    cursor = None

    try:
        conn = pripojeni_k_db()
        if conn is None:
            print("Nepodařilo se připojit k databázi.\n")
            return
        cursor = conn.cursor()

        cursor.execute(''' 
            CREATE TABLE IF NOT EXISTS spravce_ukolu (
            ID INT AUTO_INCREMENT PRIMARY KEY, 
            Nazev varchar (255) Not NULL,
            Popis varchar (255) Not NULL,
            Stav ENUM ("nezahájeno", "probíhá", "hotovo")
            DEFAULT "nezahájeno" ,
            Datum_vytvoreni DATE
            ); 
        ''')
        
    except mysql.connector.Error as err:
        print(f"Chyba při vytváření tabulky: {err}\n")  


    if cursor:
        cursor.close()
    if conn:
        conn.close()
    


# Funkce pro zobrazení úkolů z databáze.
def zobrazit_ukoly_v_db(): 

    conn = None
    cursor = None   
    try: 
        conn = pripojeni_k_db()
        if conn is None:
            print("Nepodařilo se připojit k databázi.\n")
            return
        cursor = conn.cursor()
        cursor.execute("SELECT ID, Nazev, Popis, Stav FROM spravce_ukolu where Stav = 'nezahájeno' or Stav = 'probíhá' ORDER BY ID")
        ukoly = cursor.fetchall() 

        if ukoly:
            print("Seznam úkolů: ") 
            for id,nazev, popis, stav in ukoly:
                print(f" [ID: {id}] {nazev}: {popis} (Stav: {stav})")
        else:
            print("Žádné úkoly nenalezeny.\n")

    except mysql.connector.Error as err:
        print(f"Chyba při zobrazování úkolů: {err}\n")
    finally: 
        if cursor:
            cursor.close()
        if conn:
            conn.close()



# Funkce pro smazání úkolu z databáze.
def smazat_ukol_z_db(): 

    conn = None
    cursor = None

    try: 
        conn = pripojeni_k_db()
        if conn is None:
            print("Nepodařilo se připojit k databázi.\n")
            return
        cursor = conn.cursor()

        cursor.execute("SELECT ID, Nazev, Popis, Stav FROM spravce_ukolu ORDER BY ID")
        ukoly = cursor.fetchall() 

        if ukoly:
            print("Seznam úkolů.: \n") 
            for id, nazev, popis, stav in ukoly:
                print(f"[ID: {id}] {nazev}: {popis} (Stav: {stav})")
        else:
            print("Žádné úkoly nenalezeny.\n")
            return
        
    except mysql.connector.Error as err:
        print(f"Chyba při zobrazování úkolů: {err}\n")
    
    zadany_vstup = input("Zadej ID úkolu, který chceš smazat: \n")
    try:
        id_ukolu_k_smazani = int(zadany_vstup)
    except ValueError:
        print(f"Neplatný vstup pro ID úkolu: '{zadany_vstup}'\n")
        return
    cursor.execute("DELETE FROM spravce_ukolu WHERE ID = %s", (id_ukolu_k_smazani,))
    conn.commit()

    if cursor.rowcount > 0:
        print(f"Úkol s ID {id_ukolu_k_smazani} byl smazán.\n")
    else:
        print(f"Úkol s ID {id_ukolu_k_smazani} nebyl nalezen. Žádný úkol nebyl smazán.\n")

    cursor.close()
    conn.close()
        

# Tato funkce je určena pro testování smazání úkolu z databáze. 
# Přijímá ID úkolu, který má být smazán, a vrací True, pokud byl úkol úspěšně smazán, nebo False, pokud došlo k chybě nebo úkol nebyl nalezen. 
# Funkce se snaží připojit k databázi, provést SQL příkaz pro smazání úkolu a poté uzavřít kurzor a připojení k databázi.
# Z důvodu špatného testování inputu, jsem vytvořil tuto pomocnou funkci, která umožňuje testovat smazání úkolu bez nutnosti interakce s uživatelem.
def pro_test_smazat_ukol_z_db(id_ukolu):
    conn = None
    cursor = None
    try:
        conn = pripojeni_k_db()
        if conn is None:
            return False

        cursor = conn.cursor()
        cursor.execute("DELETE FROM spravce_ukolu WHERE ID = %s", (id_ukolu,))
        conn.commit()
        return cursor.rowcount == 1

    except mysql.connector.Error:
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()



# Funkce pro aktualizaci úkolu v databázi.
def aktualizovat_ukol_v_db():
    
    conn = None
    cursor = None   

    try: 
        conn = pripojeni_k_db()
        if conn is None:
            print("Nepodařilo se připojit k databázi.\n")
            return  
        cursor = conn.cursor()

        cursor.execute("SELECT ID, Nazev, Stav FROM spravce_ukolu ORDER BY ID")
        ukoly = cursor.fetchall()

        if ukoly:
            print("Seznam úkolů: \n") 
            for id, nazev, stav in ukoly:
                print(f"[ID: {id}] {nazev}: (Stav: {stav})")
        else:
            print("Žádné úkoly nenalezeny.\n")
            return
    
    except mysql.connector.Error as err:
        print(f"Chyba při zobrazování úkolů: {err}\n")

    zadany_vstup_2 = input("Zadej ID úkolu, který chceš aktualizovat: \n")

    try:
        id_ukolu_k_aktualizaci = int(zadany_vstup_2)
    except ValueError:
        print(f"Neplatný vstup pro ID úkolu: '{zadany_vstup_2}'\n")
        return
    
    try: 
        cursor.execute("SELECT ID, Stav FROM spravce_ukolu WHERE ID = %s", (id_ukolu_k_aktualizaci,))
        ukol = cursor.fetchone()

        if ukol is None:
            print(f"Úkol s ID {id_ukolu_k_aktualizaci} nebyl nalezen. Žádný úkol nebyl aktualizován.\n")
            return 
    
        print("Vyber nový stav úkolu: \n")
        print("1. Probíhá")
        print("2. Hotovo")

        volba_noveho_stavu = input("Zadej číslo nového stavu: \n")

        if volba_noveho_stavu == "1":
            novy_stav = "probíhá"
        elif volba_noveho_stavu == "2":
            novy_stav = "hotovo"
        else:
            print("Neplatná volba. Žádný úkol nebyl aktualizován.\n")
            return

        cursor.execute("UPDATE spravce_ukolu SET Stav = %s WHERE ID = %s", (novy_stav, id_ukolu_k_aktualizaci))
        conn.commit()   

        print(f"Stav úkolu s ID {id_ukolu_k_aktualizaci} byl aktualizován.\n")
    except mysql.connector.Error as err:
        print(f"Chyba při aktualizaci úkolu: {err}\n")

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close() 




# Tato funkce je určena pro testování aktualizace úkolu v databázi.
# Tato funkce je také pomocná pro testování, jen aby se testovalo aktualizování úkolu bez nutnosti interakce s uživatelem.
def pro_test_aktualizovat_ukol_v_db(id_ukolu, novy_stav):

    conn = None
    cursor = None
    try:
        conn = pripojeni_k_db()
        if conn is None:
            return False

        if novy_stav not in ["probíhá", "hotovo"]:
            return False

        cursor = conn.cursor()
        cursor.execute("UPDATE spravce_ukolu SET Stav = %s WHERE ID = %s", (novy_stav, id_ukolu))
        conn.commit()
        return cursor.rowcount == 1

    except mysql.connector.Error:
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()




# PS: pokoušel jsem se za pomocí \n ve výpisu terminálu udělat odřádkování, ale nefungovalo to. Print() by nejspíš fungoval, ale v kódu to nevypadá dobře, tak jsem to nechal takto. 