import os
import traceback
from datetime import datetime
from kivy.utils import platform
from kivy.lang import Builder
from kivy.uix.label import Label

if platform != "android":
    from kivy.core.window import Window
    Window.size = (380, 760)

from kivy.uix.widget import Widget
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.textfield import MDTextField, MDTextFieldHintText
from kivymd.uix.dialog import (
    MDDialog,
    MDDialogHeadlineText,
    MDDialogSupportingText,
    MDDialogContentContainer,
    MDDialogButtonContainer,
)
from database_barca import DatabaseBarca
from kivymd.uix.label import MDLabel
from schede import (
    crea_scheda_impianto,
    crea_scheda_elemento,
    crea_scheda_intervento,
    crea_riga_scadenza,
    crea_riga_storico_globale,
)

try:
    from plyer import notification
except Exception:
    notification = None


class DiarioBarcaApp(MDApp):

    def build(self):
        try:
            self.theme_cls.theme_style = "Light"
            self.theme_cls.primary_palette = "Blue"
            return Builder.load_file("diariobarca.kv")
        except Exception:
            err = traceback.format_exc()
            return Label(text=f"Errore build:\n{err}", text_size=(340, None))

    def on_start(self):
        try:
            if platform == "android":
                os.makedirs(self.user_data_dir, exist_ok=True)
                percorso_db = os.path.join(self.user_data_dir, "barca_manutenzione.db")
            else:
                percorso_db = "barca_manutenzione.db"

            self.db = DatabaseBarca(percorso_db)
            self.aggiorna_lista_impianti()
            self.controlla_notifiche_scadenze()
            self.avvia_guardiano_android()
        except Exception:
            err = traceback.format_exc()
            if self.root:
                self.root.clear_widgets()
                self.root.add_widget(Label(text=f"Errore start:\n{err}", text_size=(340, None)))

    def controlla_notifiche_scadenze(self):
        avvisi = self.db.get_avvisi_10_giorni()
        if not avvisi:
            return

        testo_completo = "\n".join(avvisi)

        if notification:
            try:
                notification.notify(
                    title="Diario Barca: Scadenze vicine!",
                    message=testo_completo[:200],
                    app_name="Diario Barca",
                    timeout=10
                )
            except Exception:
                pass

        btn_ok = MDButton(
            MDButtonText(text="Ho capito"),
            style="filled",
            on_release=lambda x: self.dialogo_avvisi.dismiss()
        )
        self.dialogo_avvisi = MDDialog(
            MDDialogHeadlineText(text="Promemoria Scadenze"),
            MDDialogSupportingText(text=testo_completo),
            MDDialogButtonContainer(
                Widget(),
                btn_ok,
            ),
        )
        self.dialogo_avvisi.open()

    def avvia_guardiano_android(self):
        if platform != "android":
            return
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.POST_NOTIFICATIONS])
        except Exception:
            pass
        try:
            from android import AndroidService
            service = AndroidService("Diario Barca", "Controllo scadenze attivo")
            service.start("service started")
        except Exception as e:
            print("Servizio non avviato:", e)

    # --- SCHERMATA 1: HOME E CONTATORE INTELLIGENTE ---
    def aggiorna_barra_contatore(self):
        box = self.root.ids.box_contatore
        box.height = "0dp"
        box.opacity = 0
        box.disabled = True

    def aggiorna_lista_impianti(self):
        self.aggiorna_barra_contatore()
        box = self.root.ids.lista_impianti
        box.clear_widgets()
        for imp in self.db.get_impianti():
            stato = self.db.get_stato_impianto(imp["id"])
            card = crea_scheda_impianto(imp, self.apri_impianto, self.conferma_elimina_impianto, stato)
            box.add_widget(card)

    def apri_finestra_contatore(self):
        attuale = self.db.get_contatore_attuale()
        self.campo_contatore_globale = MDTextField(
            MDTextFieldHintText(text="Valore attuale (Ore / Km)"),
            text=str(attuale),
            input_filter="int"
        )
        btn_annulla = MDButton(
            MDButtonText(text="Annulla"),
            style="text",
            on_release=lambda x: self.dialogo_cont.dismiss()
        )
        btn_salva = MDButton(
            MDButtonText(text="Aggiorna"),
            style="filled",
            on_release=lambda x: self.salva_contatore_attuale()
        )
        self.dialogo_cont = MDDialog(
            MDDialogHeadlineText(text="Aggiorna Contatore"),
            MDDialogContentContainer(self.campo_contatore_globale),
            MDDialogButtonContainer(
                Widget(),
                btn_annulla,
                btn_salva,
                spacing="8dp",
            ),
        )
        self.dialogo_cont.open()

    def salva_contatore_attuale(self):
        val = int(self.campo_contatore_globale.text or 0)
        self.db.set_contatore_attuale(val)
        self.dialogo_cont.dismiss()
        self.aggiorna_lista_impianti()

    def apri_finestra_nuova_area(self):
        self.campo_nome_area = MDTextField(
            MDTextFieldHintText(text="Es. Tender & Fuoribordo...")
        )
        btn_annulla = MDButton(
            MDButtonText(text="Annulla"),
            style="text",
            on_release=lambda x: self.dialogo.dismiss()
        )
        btn_salva = MDButton(
            MDButtonText(text="Salva"),
            style="filled",
            on_release=lambda x: self.salva_nuova_area()
        )
        self.dialogo = MDDialog(
            MDDialogHeadlineText(text="Nuova Area"),
            MDDialogContentContainer(self.campo_nome_area),
            MDDialogButtonContainer(
                Widget(),
                btn_annulla,
                btn_salva,
                spacing="8dp",
            ),
        )
        self.dialogo.open()

    def salva_nuova_area(self):
        nome = self.campo_nome_area.text.strip()
        if nome:
            self.db.aggiungi_impianto(nome)
            self.aggiorna_lista_impianti()
        self.dialogo.dismiss()

    def conferma_elimina_impianto(self, impianto):
        btn_no = MDButton(
            MDButtonText(text="Annulla"),
            style="text",
            on_release=lambda x: self.dialogo_elimina.dismiss()
        )
        btn_si = MDButton(
            MDButtonText(text="Elimina"),
            style="filled",
            on_release=lambda x: self.esegui_elimina_impianto(impianto["id"])
        )
        self.dialogo_elimina = MDDialog(
            MDDialogHeadlineText(text="Elimina Area"),
            MDDialogSupportingText(text=f"Vuoi eliminare '{impianto['nome']}' e tutti i suoi dati?"),
            MDDialogButtonContainer(
                Widget(),
                btn_no,
                btn_si,
                spacing="8dp",
            ),
        )
        self.dialogo_elimina.open()

    def esegui_elimina_impianto(self, impianto_id):
        self.db.elimina_impianto(impianto_id)
        self.dialogo_elimina.dismiss()
        self.aggiorna_lista_impianti()

    # --- SCHERMATA 2: COMPONENTI DELL'AREA ---
    def apri_impianto(self, impianto):
        self.impianto_corrente = impianto
        self.root.ids.titolo_dettaglio.text = impianto["nome"]
        self.aggiorna_lista_elementi()
        self.root.current = "dettaglio"

    def aggiorna_lista_elementi(self):
        box = self.root.ids.lista_elementi
        box.clear_widgets()
        elementi = self.db.get_elementi_per_impianto(self.impianto_corrente["id"])
        for el in elementi:
            stato = self.db.get_stato_elemento(el)
            card = crea_scheda_elemento(el, self.apri_elemento, self.conferma_elimina_elemento, stato)
            box.add_widget(card)

    def torna_a_home(self):
        self.aggiorna_lista_impianti()
        self.root.current = "home"

    def apri_finestra_nuovo_elemento(self):
        self.campo_nome_el = MDTextField(
            MDTextFieldHintText(text="Nome componente")
        )
        self.campo_mesi_el = MDTextField(
            MDTextFieldHintText(text="Ogni quanti mesi (es. 12)"),
            text="12",
            input_filter="int"
        )
        self.campo_ore_el = MDTextField(
            MDTextFieldHintText(text="Intervallo Ore / Km (0 se solo a mesi)"),
            text="0",
            input_filter="int"
        )

        contenitore = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="12dp"
        )
        contenitore.add_widget(self.campo_nome_el)
        contenitore.add_widget(self.campo_mesi_el)
        contenitore.add_widget(self.campo_ore_el)

        btn_annulla = MDButton(
            MDButtonText(text="Annulla"),
            style="text",
            on_release=lambda x: self.dialogo_el.dismiss()
        )
        btn_salva = MDButton(
            MDButtonText(text="Salva"),
            style="filled",
            on_release=lambda x: self.salva_nuovo_elemento()
        )

        self.dialogo_el = MDDialog(
            MDDialogHeadlineText(text="Nuovo Componente"),
            MDDialogContentContainer(contenitore),
            MDDialogButtonContainer(
                Widget(),
                btn_annulla,
                btn_salva,
                spacing="8dp",
            ),
        )
        self.dialogo_el.open()

    def salva_nuovo_elemento(self):
        nome = self.campo_nome_el.text.strip()
        if nome:
            mesi = int(self.campo_mesi_el.text or 0)
            ore = int(self.campo_ore_el.text or 0)
            self.db.aggiungi_elemento(self.impianto_corrente["id"], nome, mesi, ore)
            self.aggiorna_lista_elementi()
            self.aggiorna_barra_contatore()
        self.dialogo_el.dismiss()

    def conferma_elimina_elemento(self, elemento):
        btn_no = MDButton(
            MDButtonText(text="Annulla"),
            style="text",
            on_release=lambda x: self.dialogo_elimina_el.dismiss()
        )
        btn_si = MDButton(
            MDButtonText(text="Elimina"),
            style="filled",
            on_release=lambda x: self.esegui_elimina_elemento(elemento["id"])
        )
        self.dialogo_elimina_el = MDDialog(
            MDDialogHeadlineText(text="Elimina Componente"),
            MDDialogSupportingText(text=f"Vuoi eliminare '{elemento['nome']}' e il suo storico?"),
            MDDialogButtonContainer(
                Widget(),
                btn_no,
                btn_si,
                spacing="8dp",
            ),
        )
        self.dialogo_elimina_el.open()

    def esegui_elimina_elemento(self, elemento_id):
        self.db.elimina_elemento(elemento_id)
        self.dialogo_elimina_el.dismiss()
        self.aggiorna_lista_elementi()
        self.aggiorna_barra_contatore()

    # --- SCHERMATA 3: STORICO E REGISTRAZIONE INTERVENTI ---
    def apri_elemento(self, elemento):
        self.elemento_corrente = elemento
        self.root.ids.titolo_storico.text = elemento["nome"]
        self.aggiorna_storico_elemento()
        self.root.current = "storico"

    def aggiorna_storico_elemento(self):
        el = self.elemento_corrente
        ultimo = el["ultima_data"] if el["ultima_data"] else "nessuno"
        if el["ultime_ore"] > 0:
            ultimo += f" (contatore: {el['ultime_ore']})"
        self.root.ids.label_ultimo_lavoro.text = f"Ultimo lavoro: {ultimo}"

        scad = el["prossima_data"] if el["prossima_data"] else "da definire"
        if el["prossime_ore"] > 0:
            scad += f" o traguardo {el['prossime_ore']}"
        self.root.ids.label_prossima_scadenza.text = f"Prossima scadenza: {scad}"

        box = self.root.ids.lista_interventi
        box.clear_widgets()
        for interv in self.db.get_storico_elemento(el["id"]):
            box.add_widget(crea_scheda_intervento(interv))

    def torna_a_dettaglio(self):
        self.aggiorna_lista_elementi()
        self.root.current = "dettaglio"

    def apri_finestra_nuovo_intervento(self):
        oggi = datetime.now().strftime("%d/%m/%Y")

        self.campo_data_lav = MDTextField(
            MDTextFieldHintText(text="Data (GG/MM/AAAA)"),
            text=oggi
        )
        self.campo_ore_lav = MDTextField(
            MDTextFieldHintText(text="Contatore: Ore / Km"),
            text="0",
            input_filter="int"
        )
        self.campo_costo_lav = MDTextField(
            MDTextFieldHintText(text="Costo €"),
            text="0",
            input_filter="float"
        )
        self.campo_note_lav = MDTextField(
            MDTextFieldHintText(text="Note / Descrizione")
        )

        contenitore = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="10dp"
        )
        contenitore.add_widget(self.campo_data_lav)
        contenitore.add_widget(self.campo_ore_lav)
        contenitore.add_widget(self.campo_costo_lav)
        contenitore.add_widget(self.campo_note_lav)

        btn_annulla = MDButton(
            MDButtonText(text="Annulla"),
            style="text",
            on_release=lambda x: self.dialogo_lav.dismiss()
        )
        btn_salva = MDButton(
            MDButtonText(text="Salva"),
            style="filled",
            on_release=lambda x: self.salva_nuovo_intervento()
        )

        self.dialogo_lav = MDDialog(
            MDDialogHeadlineText(text="Registra Lavoro"),
            MDDialogContentContainer(contenitore),
            MDDialogButtonContainer(
                Widget(),
                btn_annulla,
                btn_salva,
                spacing="8dp",
            ),
        )
        self.dialogo_lav.open()

    def salva_nuovo_intervento(self):
        data_lav = self.campo_data_lav.text.strip()
        if data_lav:
            ore = int(self.campo_ore_lav.text or 0)
            costo = float((self.campo_costo_lav.text or "0").replace(",", "."))
            note = self.campo_note_lav.text.strip()

            el_id = self.elemento_corrente["id"]
            self.db.registra_intervento(el_id, data_lav, ore, costo, note)

            for el in self.db.get_elementi_per_impianto(self.impianto_corrente["id"]):
                if el["id"] == el_id:
                    self.elemento_corrente = el
                    break

            self.aggiorna_storico_elemento()
            self.aggiorna_lista_elementi()
        self.dialogo_lav.dismiss()

    def apri_scadenziario(self):
        box = self.root.ids.lista_scadenze
        box.clear_widgets()
        dati = self.db.get_scadenze_raggruppate()

        sezioni = [
            ("Entro questa settimana (o scaduti)", dati["settimana"], (1.0, 0.84, 0.84, 1)),
            ("Entro questo mese", dati["mese"], (1.0, 0.95, 0.78, 1)),
            ("Nei prossimi 12 mesi", dati["anno"], (1, 1, 1, 1)),
        ]

        trovato_qualcosa = False
        for titolo_sez, elenco, colore in sezioni:
            if elenco:
                trovato_qualcosa = True
                intestazione = MDLabel(
                    text=titolo_sez,
                    font_style="Title",
                    role="medium",
                    adaptive_height=True
                )
                box.add_widget(intestazione)
                for el in elenco:
                    box.add_widget(crea_riga_scadenza(el, colore))

        if not trovato_qualcosa:
            box.add_widget(MDLabel(
                text="Nessuna scadenza programmata nei prossimi 12 mesi.",
                halign="center",
                adaptive_height=True
            ))

        self.root.current = "scadenze"

    def apri_storico_generale(self):
        box = self.root.ids.lista_tutto_storico
        box.clear_widgets()
        lavori = self.db.get_tutti_interventi()

        if not lavori:
            box.add_widget(MDLabel(
                text="Nessun lavoro registrato finora.",
                halign="center",
                adaptive_height=True
            ))
        else:
            totale_speso = sum(lav["costo"] for lav in lavori)
            riepilogo = MDLabel(
                text=f"Totale interventi: {len(lavori)}  |  Spesa totale: € {totale_speso:.2f}",
                font_style="Title",
                role="small",
                adaptive_height=True
            )
            box.add_widget(riepilogo)
            for lav in lavori:
                box.add_widget(crea_riga_storico_globale(lav))

        self.root.current = "tutto_storico"


if __name__ == "__main__":
    DiarioBarcaApp().run()
