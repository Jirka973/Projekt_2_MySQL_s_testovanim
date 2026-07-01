from MySQL_Python_kod import (
    pripojeni_k_db,
    vytvoreni_tabulky,
    zobrazit_ukoly_v_db,
    aktualizovat_ukol_v_db,
    smazat_ukol_z_db,
    pridat_ukol_do_db
)

# Ze souboru MySQL_Python_kod.py importujeme funkce pro práci s databází a správu úkolů.

def hlavni_menu():
    print("Správce úkolů - Hlavní menu")
    print("1. Přidat nový úkol")
    print("2. Zobrazit všechny úkoly")
    print("3. Aktualizovat úkol")
    print("4. Odstranit úkol")
    print("5. Konec programu\n")

    vybrana_moznost = input("Vyberte možnost (1-5): ")
    print(" ")

    if vybrana_moznost == "1":
        pridat_ukol()
    elif vybrana_moznost == "2":
        zobrazit_ukoly()
    elif vybrana_moznost == "3":
        aktualizovat_ukol()
    elif vybrana_moznost == "4":
        smazat_ukol()
    elif vybrana_moznost == "5":
        ukoncit_program()
    else:
        print("Neplatná možnost. Vyber číslo od 1 do 5!")

# Základní funkce pro interakci s uživatelem.

# Funkce níže slouží k zajištění volání příslušných funkcí pro správu úkolů.
def pridat_ukol():
    nazev_ukolu = input("Zadejte název úkolu: ").strip()
    while not nazev_ukolu:
        print("Název úkolu nemůže být prázdný. Zadejte platný název.")
        nazev_ukolu = input("Zadejte název úkolu: ").strip()

    popis_ukolu = input("Zadejte popis úkolu: ").strip()
    while not popis_ukolu:
        print("Popis úkolu nemůže být prázdný. Zadejte platný popis.")
        popis_ukolu = input("Zadejte popis úkolu: ").strip()

    pridat_ukol_do_db(nazev_ukolu, popis_ukolu)


def zobrazit_ukoly():
    zobrazit_ukoly_v_db()


def aktualizovat_ukol():
    aktualizovat_ukol_v_db()


def smazat_ukol():
    smazat_ukol_z_db()


def ukoncit_program():
    print("Program se ukončil.")
    exit()


if __name__ == "__main__":
    pripojeni_k_db()
    vytvoreni_tabulky()

    while True:
        hlavni_menu()