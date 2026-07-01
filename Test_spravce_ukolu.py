from datetime import datetime

from MySQL_Python_kod import (
    pripojeni_k_db,
    pridat_ukol_do_db,
    pro_test_aktualizovat_ukol_v_db ,
    pro_test_smazat_ukol_z_db
)
now=datetime.now()
datum = now.strftime("%Y-%m-%d")




# Tato funkce vytváří testovací úkol v databázi s výchozím názvem "test_ukol" a popisem "test_popis".
# Vrací ID nově vytvořeného úkolu, které lze použít pro další testování, například pro aktualizaci nebo smazání úkolu.
def vytvoreni_testovaciho_ukolu(nazev="test_ukol", popis="test_popis"):

    conn = pripojeni_k_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO spravce_ukolu (Nazev, Popis, Datum_vytvoreni) VALUES (%s, %s, %s)",
        (nazev, popis, datum)
    )
    conn.commit()
    nove_id = cursor.lastrowid

    cursor.close()
    conn.close()
    return nove_id



# Tato funkce vyhledá úkol v databázi podle jeho ID.
# Vrací informace o úkolu jako n-tici (ID, název, popis, stav) nebo None, pokud úkol s daným ID neexistuje.
def nalezeni_ukolu_podle_id(id_ukolu):
    conn = pripojeni_k_db()
    cursor = conn.cursor()

    cursor.execute("SELECT ID, Nazev, Popis, Stav FROM spravce_ukolu WHERE ID = %s", (id_ukolu,))
    ukol = cursor.fetchone()

    cursor.close()
    conn.close()
    return ukol

# Tato funkce slouží k odstranění testovacího úkolu z databáze podle jeho ID.
# Používá se pro úklid po testech, aby nedošlo k hromadění testovacích dat v databázi.
def smazani_testovaciho_ukolu(id_ukolu):
    conn = pripojeni_k_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM spravce_ukolu WHERE ID = %s", (id_ukolu,))
    conn.commit()

    cursor.close()
    conn.close()



# Tyto dvě funkce níže jsou určeny pro testování smazání úkolu z databáze pozitivně a negativně. 
def test_pridat_ukol_pozitivni():
    nazev = "pytest_pridani"
    popis = "pytest_popis"

    pridat_ukol_do_db(nazev, popis)

    conn = pripojeni_k_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT ID FROM spravce_ukolu WHERE Nazev = %s AND Popis = %s ORDER BY ID DESC LIMIT 1",
        (nazev, popis)
    )
    ukol = cursor.fetchone()

    assert ukol is not None

    cursor.execute("DELETE FROM spravce_ukolu WHERE ID = %s", (ukol[0],))
    conn.commit()
    cursor.close()
    conn.close()

# Zde je negativní test pro přidání úkolu, který ověřuje, že se nepřidá úkol s neplatnými daty (např. prázdný název nebo popis).
# Funguje na principu porovnávání původního počtu úkolů v databázi a počtu po pokusu o přidání neplatného úkolu. 
# Pokud se počet nezmění, test je úspěšný.
def test_pridat_ukol_negativni():
    conn = pripojeni_k_db()
    cursor = conn.cursor()

    puvodni_pocet = None
    cursor.execute("SELECT COUNT(*) FROM spravce_ukolu")
    puvodni_pocet = cursor.fetchone()[0]

    pridat_ukol_do_db(None, "neplatny_popis")

    cursor.execute("SELECT COUNT(*) FROM spravce_ukolu")
    novy_pocet = cursor.fetchone()[0]

    assert novy_pocet == puvodni_pocet

    cursor.close()
    conn.close()



# Tato funkce testuje aktualizaci úkolu v databázi.
# Vytvoří testovací úkol, aktualizuje jeho stav a ověří, že aktualizace byla úspěšná.
def test_aktualizovat_ukol_pozitivni():
    id_ukolu = vytvoreni_testovaciho_ukolu()

    vysledek = pro_test_aktualizovat_ukol_v_db(id_ukolu, "hotovo")
    assert vysledek is True

    ukol = nalezeni_ukolu_podle_id(id_ukolu)
    assert ukol is not None
    assert ukol[3] == "hotovo"

    smazani_testovaciho_ukolu(id_ukolu)


def test_aktualizovat_ukol_negativni():
    vysledek = pro_test_aktualizovat_ukol_v_db(999999, "hotovo")
    assert vysledek is False



# Tato funkce testuje smazání úkolu z databáze pozitivně.
# Vytvoří testovací úkol, smaže ho a ověří, že úkol byl skutečně odstraněn z databáze.
def test_smazat_ukol_pozitivni():
    id_ukolu = vytvoreni_testovaciho_ukolu()

    vysledek = pro_test_smazat_ukol_z_db(id_ukolu)
    assert vysledek is True

    ukol = nalezeni_ukolu_podle_id(id_ukolu)
    assert ukol is None



# Tato funkce testuje smazání úkolu z databáze negativně.
# Pokouší se smazat úkol s neexistujícím ID a ověřuje, že funkce vrací False, což znamená, že úkol nebyl nalezen a tedy nebyl smazán.
def test_smazat_ukol_negativni():
    vysledek = pro_test_smazat_ukol_z_db(999999)
    assert vysledek is False