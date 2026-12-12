from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDIconButton
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDIcon, MDLabel

def _colore_da_stato(stato):
    colori = {
        "ok": (1, 1, 1, 1),
        "avviso": (1.0, 0.95, 0.78, 1),   # Giallo tenue: in avvicinamento
        "scaduto": (1.0, 0.84, 0.84, 1),  # Rosso tenue: limite raggiunto
    }
    return colori.get(stato, (1, 1, 1, 1))

def crea_scheda_impianto(impianto, al_click, al_elimina, stato="ok"):
    card = MDCard(
        orientation="vertical",
        style="elevated",
        md_bg_color=_colore_da_stato(stato),
        size_hint_y=None,
        height=dp(120),
        padding=[dp(10), dp(4), dp(10), dp(12)],
        spacing=dp(4),
        radius=[dp(16)],
        on_release=lambda x, i=impianto: al_click(i)
    )

    barra_alto = MDBoxLayout(
        size_hint_y=None,
        height=dp(32)
    )

    def _tocca_cestino(istanza, tocco):
        if istanza.collide_point(*tocco.pos):
            al_elimina(impianto)
            return True

    btn_cestino = MDIconButton(
        icon="trash-can-outline",
        style="standard",
        on_touch_down=_tocca_cestino
    )

    barra_alto.add_widget(Widget())
    barra_alto.add_widget(btn_cestino)

    icona = MDIcon(
        icon=impianto["icona"],
        pos_hint={"center_x": 0.5}
    )

    titolo = MDLabel(
        text=impianto["nome"],
        font_style="Title",
        role="small",
        halign="center",
        pos_hint={"center_x": 0.5}
    )

    card.add_widget(barra_alto)
    card.add_widget(icona)
    card.add_widget(titolo)
    return card

def crea_scheda_elemento(elemento, al_click, al_elimina, stato="ok"):
    card = MDCard(
        style="elevated",
        md_bg_color=_colore_da_stato(stato),
        size_hint_y=None,
        height=dp(78),
        padding=[dp(16), dp(12), dp(8), dp(12)],
        spacing=dp(8),
        radius=[dp(14)],
        on_release=lambda x, e=elemento: al_click(e)
    )

    colonna_testi = MDBoxLayout(
        orientation="vertical",
        pos_hint={"center_y": 0.5}
    )

    titolo = MDLabel(
        text=elemento["nome"],
        font_style="Title",
        role="medium"
    )

    info = f"Intervallo: {elemento['intervallo_mesi']} mesi"
    if elemento["intervallo_ore"] > 0:
        info += f" / {elemento['intervallo_ore']} ore/km"

    sottotitolo = MDLabel(
        text=info,
        font_style="Body",
        role="small"
    )

    colonna_testi.add_widget(titolo)
    colonna_testi.add_widget(sottotitolo)

    def _tocca_cestino(istanza, tocco):
        if istanza.collide_point(*tocco.pos):
            al_elimina(elemento)
            return True

    btn_cestino = MDIconButton(
        icon="trash-can-outline",
        style="standard",
        pos_hint={"center_y": 0.5},
        on_touch_down=_tocca_cestino
    )

    card.add_widget(colonna_testi)
    card.add_widget(btn_cestino)
    return card

def crea_scheda_intervento(intervento):
    card = MDCard(
        orientation="vertical",
        style="outlined",
        size_hint_y=None,
        height=dp(76),
        padding=dp(12),
        spacing=dp(4),
        radius=[dp(12)]
    )

    riga_sopra = f"Data: {intervento['data_lavoro']}"
    if intervento["ore_motore"] > 0:
        riga_sopra += f"  |  Contatore: {intervento['ore_motore']}"
    if intervento["costo"] > 0:
        riga_sopra += f"  |  € {intervento['costo']:.2f}"

    titolo = MDLabel(
        text=riga_sopra,
        font_style="Title",
        role="small"
    )

    nota = MDLabel(
        text=intervento["descrizione"] or "Manutenzione ordinaria",
        font_style="Body",
        role="small"
    )

    card.add_widget(titolo)
    card.add_widget(nota)
    return card

def crea_riga_scadenza(elemento, colore_sfondo):
    card = MDCard(
        orientation="vertical",
        style="elevated",
        md_bg_color=colore_sfondo,
        size_hint_y=None,
        height=dp(72),
        padding=dp(12),
        spacing=dp(4),
        radius=[dp(12)]
    )
    titolo = MDLabel(
        text=f"{elemento['nome']}  ({elemento['nome_impianto']})",
        font_style="Title",
        role="small"
    )
    giorni = elemento["giorni_rimasti"]
    stato_txt = f"Scaduto da {-giorni} giorni!" if giorni < 0 else (
        "Scade oggi!" if giorni == 0 else f"Tra {giorni} giorni ({elemento['prossima_data']})"
    )
    sotto = MDLabel(
        text=stato_txt,
        font_style="Body",
        role="small"
    )
    card.add_widget(titolo)
    card.add_widget(sotto)
    return card

def crea_riga_scadenza(elemento, colore_sfondo):
    card = MDCard(
        orientation="vertical",
        style="elevated",
        md_bg_color=colore_sfondo,
        size_hint_y=None,
        height=dp(72),
        padding=dp(12),
        spacing=dp(4),
        radius=[dp(12)]
    )
    titolo = MDLabel(
        text=f"{elemento['nome']}  ({elemento['nome_impianto']})",
        font_style="Title",
        role="small"
    )
    giorni = elemento["giorni_rimasti"]
    stato_txt = f"Scaduto da {-giorni} giorni!" if giorni < 0 else (
        "Scade oggi!" if giorni == 0 else f"Tra {giorni} giorni ({elemento['prossima_data']})"
    )
    sotto = MDLabel(
        text=stato_txt,
        font_style="Body",
        role="small"
    )
    card.add_widget(titolo)
    card.add_widget(sotto)
    return card


def crea_riga_storico_globale(intervento):
    card = MDCard(
        orientation="vertical",
        style="outlined",
        size_hint_y=None,
        height=dp(84),
        padding=dp(12),
        spacing=dp(4),
        radius=[dp(12)]
    )
    titolo = MDLabel(
        text=f"{intervento['data_lavoro']} — {intervento['nome_elemento']} ({intervento['nome_impianto']})",
        font_style="Title",
        role="small"
    )
    dettagli = intervento["descrizione"] or "Manutenzione ordinaria"
    if intervento["ore_motore"] > 0:
        dettagli += f"  |  Contatore: {intervento['ore_motore']}"
    if intervento["costo"] > 0:
        dettagli += f"  |  € {intervento['costo']:.2f}"

    sotto = MDLabel(
        text=dettagli,
        font_style="Body",
        role="small"
    )
    card.add_widget(titolo)
    card.add_widget(sotto)
    return card
