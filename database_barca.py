import os
import sqlite3

from datetime import datetime, timedelta

class DatabaseBarca:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), "barca_manutenzione.db")
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.crea_tabelle()
        self.popola_base_se_vuoto()


    def crea_tabelle(self):
        cur = self.conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS impianti (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT UNIQUE NOT NULL,
                icona TEXT DEFAULT 'ferry'
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS impostazioni (
                chiave TEXT PRIMARY KEY,
                valore INTEGER DEFAULT 0
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS elementi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                impianto_id INTEGER NOT NULL,
                nome TEXT NOT NULL,
                intervallo_mesi INTEGER DEFAULT 12,
                intervallo_ore INTEGER DEFAULT 0,
                ultima_data TEXT DEFAULT '',
                ultime_ore INTEGER DEFAULT 0,
                prossima_data TEXT DEFAULT '',
                prossime_ore INTEGER DEFAULT 0,
                note TEXT DEFAULT '',
                FOREIGN KEY (impianto_id) REFERENCES impianti(id) ON DELETE CASCADE
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS interventi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                elemento_id INTEGER NOT NULL,
                data_lavoro TEXT NOT NULL,
                ore_motore INTEGER DEFAULT 0,
                costo REAL DEFAULT 0.0,
                descrizione TEXT DEFAULT '',
                FOREIGN KEY (elemento_id) REFERENCES elementi(id) ON DELETE CASCADE
            )
        """)

    def crea_tabelle(self):
        cur = self.conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS impianti (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT UNIQUE NOT NULL,
                icona TEXT DEFAULT 'ferry'
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS elementi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                impianto_id INTEGER NOT NULL,
                nome TEXT NOT NULL,
                intervallo_mesi INTEGER DEFAULT 12,
                intervallo_ore INTEGER DEFAULT 0,
                ultima_data TEXT DEFAULT '',
                ultime_ore INTEGER DEFAULT 0,
                prossima_data TEXT DEFAULT '',
                prossime_ore INTEGER DEFAULT 0,
                note TEXT DEFAULT '',
                FOREIGN KEY (impianto_id) REFERENCES impianti(id) ON DELETE CASCADE
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS interventi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                elemento_id INTEGER NOT NULL,
                data_lavoro TEXT NOT NULL,
                ore_motore INTEGER DEFAULT 0,
                costo REAL DEFAULT 0.0,
                descrizione TEXT DEFAULT '',
                FOREIGN KEY (elemento_id) REFERENCES elementi(id) ON DELETE CASCADE
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS impostazioni (
                chiave TEXT PRIMARY KEY,
                valore INTEGER DEFAULT 0
            )
        """)

        self.conn.commit()


    def popola_base_se_vuoto(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM impianti")
        if cur.fetchone()[0] > 0:
            return

        struttura_base = [
            ("Scafo & Carena", "waves", [
                ("Antivegetativa carena", 12, 0),
                ("Zinchi / Anodi sacrificali", 12, 0),
                ("Elica e asse / Saildrive", 12, 0),
                ("Prese a mare e valvole", 12, 0),
                ("Lucidatura scafo e coperta", 12, 0),
                ("Bottazzo e guarnizioni oblò", 12, 0)
            ]),
            ("Rigging & Vele", "weather-windy", [
                ("Controllo sartie e arridatoi", 12, 0),
                ("Drizze, scotte e bozzelli", 12, 0),
                ("Revisione randa e fiocco", 12, 0)
            ]),
            ("Motore", "engine", [
                ("Girante pompa acqua", 12, 100),
                ("Cinghie alternatore", 12, 200),
                ("Olio motore e filtro", 12, 100),
                ("Filtro gasolio / prefiltro", 12, 150)
            ]),
            ("Impianto elettrico", "battery-charging", [
                ("Batterie servizi e motore", 12, 0),
                ("Luci di via e fonda", 12, 0),
                ("Quadro elettrico e fusibili", 12, 0)
            ]),
            ("Impianto idrico & scarico", "water-pump", [
                ("Pompe di sentina", 6, 0),
                ("Autoclave e serbatoi acqua", 12, 0),
                ("WC marino e tubazioni", 12, 0)
            ]),
            ("Ormeggio & Ancoraggio", "anchor", [
                ("Salpaancore e barbotin", 12, 0),
                ("Catena, ancora e musone", 12, 0),
                ("Cime d'ormeggio e bitte", 12, 0)
            ]),
            ("Arredi & Parabordi", "lifebuoy", [
                ("Parabordi e calze", 12, 0),
                ("Tendalini e capottina", 12, 0),
                ("Cuscineria e legni interni", 12, 0)
            ])
        ]

        for nome_imp, icona, lista_el in struttura_base:
            cur.execute("INSERT INTO impianti (nome, icona) VALUES (?, ?)", (nome_imp, icona))
            imp_id = cur.lastrowid
            for nome_el, mesi, ore in lista_el:
                cur.execute(
                    """INSERT INTO elementi (impianto_id, nome, intervallo_mesi, intervallo_ore)
                       VALUES (?, ?, ?, ?)""",
                    (imp_id, nome_el, mesi, ore)
                )
        self.conn.commit()

    def get_impianti(self):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM impianti ORDER BY id ASC")
        return [dict(r) for r in cur.fetchall()]

    def aggiungi_impianto(self, nome, icona="wrench"):
        cur = self.conn.cursor()
        cur.execute("INSERT OR IGNORE INTO impianti (nome, icona) VALUES (?, ?)", (nome.strip(), icona))
        self.conn.commit()
        return cur.lastrowid

    def get_elementi_per_impianto(self, impianto_id):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM elementi WHERE impianto_id = ? ORDER BY nome ASC", (impianto_id,))
        return [dict(r) for r in cur.fetchall()]

    def aggiungi_elemento(self, impianto_id, nome, intervallo_mesi=12, intervallo_ore=0, note=""):
        cur = self.conn.cursor()
        cur.execute(
            """INSERT INTO elementi (impianto_id, nome, intervallo_mesi, intervallo_ore, note)
               VALUES (?, ?, ?, ?, ?)""",
            (impianto_id, nome.strip(), int(intervallo_mesi), int(intervallo_ore), note.strip())
        )
        self.conn.commit()
        return cur.lastrowid

    def registra_intervento(self, elemento_id, data_lavoro, ore_motore=0, costo=0.0, descrizione=""):
        cur = self.conn.cursor()
        cur.execute("SELECT intervallo_mesi, intervallo_ore FROM elementi WHERE id = ?", (elemento_id,))
        row = cur.fetchone()
        if not row:
            return

        mesi = row["intervallo_mesi"] or 0
        ore_int = row["intervallo_ore"] or 0

        prossima_data = ""
        if mesi > 0 and data_lavoro:
            try:
                dt = datetime.strptime(data_lavoro, "%d/%m/%Y")
                dt_scad = dt + timedelta(days=int(mesi * 30.4375))
                prossima_data = dt_scad.strftime("%d/%m/%Y")
            except ValueError:
                prossima_data = ""

        prossime_ore = (int(ore_motore) + int(ore_int)) if ore_int > 0 else 0

        cur.execute(
            """INSERT INTO interventi (elemento_id, data_lavoro, ore_motore, costo, descrizione)
               VALUES (?, ?, ?, ?, ?)""",
            (elemento_id, data_lavoro, int(ore_motore), float(costo), descrizione.strip())
        )
        cur.execute(
            """UPDATE elementi
               SET ultima_data = ?, ultime_ore = ?, prossima_data = ?, prossime_ore = ?
               WHERE id = ?""",
            (data_lavoro, int(ore_motore), prossima_data, prossime_ore, elemento_id)
        )
        self.conn.commit()

    def get_storico_elemento(self, elemento_id):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM interventi WHERE elemento_id = ? ORDER BY id DESC", (elemento_id,))
        return [dict(r) for r in cur.fetchall()]

    def elimina_impianto(self, impianto_id):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM impianti WHERE id = ?", (impianto_id,))
        self.conn.commit()

        
    def elimina_elemento(self, elemento_id):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM elementi WHERE id = ?", (elemento_id,))
        self.conn.commit()

    def get_contatore_attuale(self):
        cur = self.conn.cursor()
        cur.execute("SELECT valore FROM impostazioni WHERE chiave = 'contatore_attuale'")
        row = cur.fetchone()
        return row["valore"] if row else 0

    def set_contatore_attuale(self, valore):
        cur = self.conn.cursor()
        cur.execute(
            "INSERT OR REPLACE INTO impostazioni (chiave, valore) VALUES ('contatore_attuale', ?)",
            (int(valore),)
        )
        self.conn.commit()

    def ha_elementi_a_contatore(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM elementi WHERE intervallo_ore > 0")
        return cur.fetchone()[0] > 0

    def get_stato_elemento(self, elemento):
        stato = "ok"
        oggi = datetime.now().date()

        if elemento["prossima_data"]:
            try:
                dt_scad = datetime.strptime(elemento["prossima_data"], "%d/%m/%Y").date()
                giorni_rimasti = (dt_scad - oggi).days
                if giorni_rimasti <= 0:
                    return "scaduto"
                elif giorni_rimasti <= 30:
                    stato = "avviso"
            except ValueError:
                pass

        if elemento["prossime_ore"] > 0:
            attuale = self.get_contatore_attuale()
            if attuale > 0:
                ore_rimaste = elemento["prossime_ore"] - attuale
                soglia_preavviso = max(10, int(elemento["intervallo_ore"] * 0.10))
                if ore_rimaste <= 0:
                    return "scaduto"
                elif ore_rimaste <= soglia_preavviso:
                    stato = "avviso"

        return stato

    def get_stato_impianto(self, impianto_id):
        stato_max = "ok"
        for el in self.get_elementi_per_impianto(impianto_id):
            s = self.get_stato_elemento(el)
            if s == "scaduto":
                return "scaduto"
            elif s == "avviso":
                stato_max = "avviso"
        return stato_max

    def get_scadenze_raggruppate(self):
        cur = self.conn.cursor()
        cur.execute("""
            SELECT e.*, i.nome AS nome_impianto
            FROM elementi e
            JOIN impianti i ON e.impianto_id = i.id
        """)
        oggi = datetime.now().date()
        risultato = {"settimana": [], "mese": [], "anno": []}

        for r in cur.fetchall():
            el = dict(r)
            if not el["prossima_data"]:
                continue
            try:
                dt_scad = datetime.strptime(el["prossima_data"], "%d/%m/%Y").date()
                giorni = (dt_scad - oggi).days
                el["giorni_rimasti"] = giorni

                if giorni <= 7:
                    risultato["settimana"].append(el)
                elif giorni <= 30:
                    risultato["mese"].append(el)
                elif giorni <= 365:
                    risultato["anno"].append(el)
            except ValueError:
                pass

        for chiave in risultato:
            risultato[chiave].sort(key=lambda x: x["giorni_rimasti"])
        return risultato

    def get_tutti_interventi(self):
        cur = self.conn.cursor()
        cur.execute("""
            SELECT iv.*, e.nome AS nome_elemento, i.nome AS nome_impianto
            FROM interventi iv
            JOIN elementi e ON iv.elemento_id = e.id
            JOIN impianti i ON e.impianto_id = i.id
            ORDER BY iv.id DESC
        """)
        return [dict(r) for r in cur.fetchall()]

    def get_avvisi_10_giorni(self):
        cur = self.conn.cursor()
        cur.execute("""
            SELECT e.*, i.nome AS nome_impianto
            FROM elementi e
            JOIN impianti i ON e.impianto_id = i.id
        """)
        oggi = datetime.now().date()
        avvisi = []

        for r in cur.fetchall():
            el = dict(r)
            motivo = ""

            if el["prossima_data"]:
                try:
                    dt_scad = datetime.strptime(el["prossima_data"], "%d/%m/%Y").date()
                    giorni = (dt_scad - oggi).days
                    if giorni < 0:
                        motivo = f"scaduto da {-giorni} gg ({el['prossima_data']})"
                    elif giorni == 0:
                        motivo = "scade OGGI!"
                    elif giorni <= 10:
                        motivo = f"scade tra {giorni} gg ({el['prossima_data']})"
                except ValueError:
                    pass

            if not motivo and el["prossime_ore"] > 0:
                attuale = self.get_contatore_attuale()
                if attuale > 0 and (el["prossime_ore"] - attuale) <= 10:
                    diff = el["prossime_ore"] - attuale
                    motivo = "limite ore raggiunto" if diff <= 0 else f"mancano {diff} ore"

            if motivo:
                avvisi.append(f"• {el['nome']} ({el['nome_impianto']}): {motivo}")

        return avvisi
