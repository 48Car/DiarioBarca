import time
from datetime import datetime
from plyer import notification
from database_barca import DatabaseBarca

def avvia_servizio_scadenze():
    db = DatabaseBarca()
    ultimo_giorno_notificato = ""

    while True:
        oggi_str = datetime.now().strftime("%Y-%m-%d")
        ora_attuale = datetime.now().hour

        # Controlla una volta al giorno dalle 9:00 del mattino in poi
        if oggi_str != ultimo_giorno_notificato and ora_attuale >= 9:
            avvisi = db.get_avvisi_10_giorni()
            if avvisi:
                testo = "\n".join(avvisi)
                try:
                    notification.notify(
                        title="Diario Barca: Scadenze vicine!",
                        message=testo[:240],
                        app_name="Diario Barca",
                        timeout=15
                    )
                except Exception:
                    pass
            ultimo_giorno_notificato = oggi_str

        # Controlla ogni 30 minuti (consumo batteria praticamente zero)
        time.sleep(1800)

if __name__ == "__main__":
    avvia_servizio_scadenze()
