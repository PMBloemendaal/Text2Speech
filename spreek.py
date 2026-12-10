#pip install -r requirements.txt
#edge-tts --list-voices | findstr nl-NL

import asyncio
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from xml.sax.saxutils import escape
import edge_tts
from edge_tts.text import remove_incompatible_characters
import pygame

TEKST = """
Goedemiddag. Dit is een voorbeeld van een natuurlijk klinkende Nederlandse stem,
direct vanuit Visual Studio Code opgeslagen als MP3-bestand.
"""

RESULTAAT = "output.mp3"
# nl-NL-ColetteNeural               Female    General                Friendly, Positive                                                                                            
# nl-NL-FennaNeural                 Female    General                Friendly, Positive
# nl-NL-MaartenNeural               Male      General                Friendly, Positive

STEM = "nl-NL-ColetteNeural"
#region SSML Voorbeeld Nederlands
SSML_TEKST = """
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="nl-NL">
  <voice name="nl-NL-ColetteNeural">
    <p>
      <s>Welkom bij het <sub alias="Leids Universitair Medisch Centrum">LUMC</sub>.</s>
      <break time="600ms"/>
      <s>
        Vandaag bespreken we <emphasis level="moderate">drie</emphasis> belangrijke punten.
      </s>
    </p>
    <p>
      <prosody rate="-8%" pitch="-2Hz">
        Neem rustig de tijd om de gegevens van <say-as interpret-as="date" format="dmy">08-12-2026</say-as> door te nemen.
      </prosody>
    </p>
  </voice>
</speak>
"""
# endregion
#region Aanwijzingen voor het schrijven van tekst die natuurlijk klinkt bij edge_tts
SCHRIJFTIPS = """
1. Pauzes sturen met leestekens en witregels

Korte pauze: Gebruik een komma (,) of een gedachtenstreepje met spaties (-).

Middellange pauze: Gebruik een punt (.), puntkomma (;) of dubbele punt (:).

Langere adempauze: Zet een lege regel (dubbele Enter) tussen twee zinnen of alinea's. edge_tts verwerkt tekst in blokken, waardoor een lege regel een duidelijke pauze oplevert.

Extra lang wachten: Gebruik een weglatingsteken (...) aan het einde van een zin.

2. Intonatie en nadruk beïnvloeden

Vragende intonatie: Een vraagteken (?) laat de stem aan het eind van de zin duidelijk omhooggaan.

Kracht of enthousiasme: Een uitroepteken (!) geeft extra energie aan de zin (gebruik het spaarzaam, anders wordt het te theatraal).

Klemtoon op een woord: Zet het woord tussen aanhalingstekens ("woord") of maak er een korte bijzin van met komma's eromheen (bijv. Dat is, eerlijk gezegd, een groot verschil.). Hoofdletters (WOORD) werken soms, maar kunnen er ook toe leiden dat de stem het woord gaat spellen (W-O-O-R-D).

3. Uitspraak corrigeren

Fonetisch spellen: Spreekt de stem een Engelse term, medische term of afkorting verkeerd uit? Schrijf het uit zoals het klinkt in het Nederlands (bijv. checken als tsjekken, of LUMC als L-U-M-C of el-uu-em-see).

Getallen en eenheden: Schrijf 100% of 2026 voluit als honderd procent of tweeduizend zesentwintig als de stem een onhandige klemtoon kiest.
""".strip()
#endregion


def maak_ssml_chunks(
    tekst: str,
    klemtoon_ranges: tuple[tuple[int, int], ...],
) -> list[bytes]:
    tekst = remove_incompatible_characters(tekst)
    ranges = sorted(
        (max(0, begin), min(len(tekst), einde))
        for begin, einde in klemtoon_ranges
        if begin < einde and begin < len(tekst) and einde > 0
    )
    open_tag = "<emphasis level='strong'>"
    close_tag = "</emphasis>"
    max_bytes = 4096
    chunks: list[bytes] = []
    delen: list[str] = []
    aantal_bytes = 0
    nadruk_actief = False
    range_index = 0

    def voeg_chunk_toe() -> None:
        nonlocal delen, aantal_bytes, nadruk_actief
        if nadruk_actief:
            delen.append(close_tag)
        if delen:
            chunks.append("".join(delen).encode("utf-8"))
        delen = []
        aantal_bytes = 0
        nadruk_actief = False

    for index, teken in enumerate(tekst):
        while range_index < len(ranges) and index >= ranges[range_index][1]:
            range_index += 1
        gemarkeerd = (
            range_index < len(ranges)
            and ranges[range_index][0] <= index < ranges[range_index][1]
        )
        wijziging = (
            (close_tag if nadruk_actief else open_tag)
            if nadruk_actief != gemarkeerd
            else ""
        )
        escaped_teken = escape(teken)
        extra_bytes = len((wijziging + escaped_teken).encode("utf-8"))
        if gemarkeerd:
            extra_bytes += len(close_tag.encode("utf-8"))
        if delen and aantal_bytes + extra_bytes > max_bytes:
            voeg_chunk_toe()
            wijziging = open_tag if gemarkeerd else ""
            extra_bytes = len((wijziging + escaped_teken).encode("utf-8"))
            if gemarkeerd:
                extra_bytes += len(close_tag.encode("utf-8"))

        delen.append(wijziging)
        delen.append(escaped_teken)
        aantal_bytes += len((wijziging + escaped_teken).encode("utf-8"))
        nadruk_actief = gemarkeerd

    voeg_chunk_toe()
    return chunks


class Mp3Speler:
    def __init__(self) -> None:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        self._bestand: Path | None = None
        self._gepauzeerd = False

    @property
    def status(self) -> str:
        if self._bestand is None:
            return "leeg"
        if self._gepauzeerd:
            return "gepauzeerd"
        if pygame.mixer.music.get_busy():
            return "afspelen"
        return "gestopt"

    def speel(self, bestand: Path) -> None:
        pygame.mixer.music.load(str(bestand.resolve()))
        self._bestand = bestand
        self._gepauzeerd = False
        pygame.mixer.music.play()

    def hervat(self) -> None:
        if self._bestand is None:
            raise RuntimeError("Er is nog geen MP3 geladen.")
        if self._gepauzeerd:
            pygame.mixer.music.unpause()
            self._gepauzeerd = False
        else:
            pygame.mixer.music.play()

    def pauze(self) -> None:
        if self.status == "afspelen":
            pygame.mixer.music.pause()
            self._gepauzeerd = True

    def stop(self) -> None:
        if self._bestand is not None:
            pygame.mixer.music.stop()
        self._gepauzeerd = False

    def ontlaad(self) -> None:
        if self._bestand is not None:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
        self._bestand = None
        self._gepauzeerd = False

    def sluiten(self) -> None:
        self.ontlaad()
        pygame.mixer.quit()


async def start_app() -> None:
    root = tk.Tk()
    root.title("Tekst naar spraak")
    root.geometry("760x700")
    root.minsize(650, 600)

    dialoog = tk.Frame(root, padx=12, pady=12)
    dialoog.pack(fill="both", expand=True)

    tk.Label(
        dialoog,
        text="Voer de tekst in die als MP3-bestand moet worden opgeslagen:",
        anchor="w",
    ).pack(fill="x", pady=(0, 8))

    bediening = tk.Frame(dialoog)
    bediening.pack(side="bottom", fill="x", pady=(10, 0))

    stem_rij = tk.Frame(bediening)
    stem_rij.pack(fill="x", pady=(0, 4))
    tk.Label(stem_rij, text="Stem:", width=8, anchor="w").pack(side="left")
    stem_var = tk.StringVar(value=STEM)
    ttk.Combobox(
        stem_rij,
        textvariable=stem_var,
        values=(
            "nl-NL-ColetteNeural",
            "nl-NL-FennaNeural",
            "nl-NL-MaartenNeural",
        ),
        state="readonly",
    ).pack(side="left", fill="x", expand=True)

    def maak_regelaar(
        label: str,
        minimum: int,
        maximum: int,
        eenheid: str,
        plus_bij_nul: bool = False,
    ) -> tk.IntVar:
        rij = tk.Frame(bediening)
        rij.pack(fill="x")
        tk.Label(rij, text=f"{label}:", width=8, anchor="w").pack(side="left")
        variabele = tk.IntVar(value=0)
        waarde_label = tk.Label(rij, width=8, anchor="e")

        def werk_waarde_bij(waarde: str | None = None) -> None:
            getal = int(float(waarde)) if waarde is not None else variabele.get()
            toon_plus = getal > 0 or (getal == 0 and plus_bij_nul)
            weergave = f"{getal:+d}{eenheid}" if toon_plus else f"{getal}{eenheid}"
            waarde_label.config(text=weergave)

        tk.Scale(
            rij,
            from_=minimum,
            to=maximum,
            resolution=1,
            orient="horizontal",
            showvalue=False,
            variable=variabele,
            command=werk_waarde_bij,
        ).pack(side="left", fill="x", expand=True)
        waarde_label.pack(side="right")
        werk_waarde_bij()
        return variabele

    rate_var = maak_regelaar("Rate", -50, 50, "%")
    pitch_var = maak_regelaar("Pitch", -10, 10, "Hz")
    volume_var = maak_regelaar("Volume", -20, 20, "%", plus_bij_nul=True)

    bestand_rij = tk.Frame(bediening)
    bestand_rij.pack(fill="x", pady=(0, 4))
    tk.Label(bestand_rij, text="Bestand:").pack(side="left")

    pad_invoer = tk.Entry(bediening)
    pad_invoer.insert(0, str(Path.cwd() / RESULTAAT))
    pad_invoer.pack(fill="x")

    def kies_map() -> None:
        huidig_pad = Path(pad_invoer.get().strip() or RESULTAAT)
        start_map = huidig_pad.parent
        if not start_map.is_dir():
            start_map = Path.cwd()
        gekozen_map = filedialog.askdirectory(
            parent=root,
            title="Kies de map voor het MP3-bestand",
            initialdir=str(start_map),
        )
        if gekozen_map:
            pad_invoer.delete(0, tk.END)
            pad_invoer.insert(0, str(Path(gekozen_map) / huidig_pad.name))

    tk.Button(bestand_rij, text="Andere map...", command=kies_map).pack(side="right")

    tekstvak = tk.Text(dialoog, wrap="word", font=("Segoe UI", 10))
    tekstvak.insert("1.0", TEKST.strip())
    tekstvak.pack(fill="both", expand=True)
    tekstvak.tag_configure("klemtoon", font=("Segoe UI", 10, "bold"))

    def wissel_klemtoon() -> None:
        selectie = tekstvak.tag_ranges("sel")
        if len(selectie) != 2:
            status_label.config(text="Selecteer eerst tekst voor de klemtoon.")
            return
        begin, einde = selectie
        if tekstvak.tag_nextrange("klemtoon", begin, einde):
            tekstvak.tag_remove("klemtoon", begin, einde)
        else:
            tekstvak.tag_add("klemtoon", begin, einde)
        status_label.config(text="Klemtoonmarkering bijgewerkt.")

    status_label = tk.Label(bediening, anchor="w")
    status_label.pack(fill="x", pady=(6, 0))
    venster_open = True
    opslaan_taak: asyncio.Task[None] | None = None
    speler: Mp3Speler | None = None
    omzetting_bezig = False
    omzetting_gereed = False
    afspelen_knop: tk.Button | None = None
    pauze_knop: tk.Button | None = None
    stop_knop: tk.Button | None = None
    omzet_knop: tk.Button | None = None

    def werk_afspeelknoppen_bij() -> None:
        if (
            afspelen_knop is None
            or pauze_knop is None
            or stop_knop is None
            or omzet_knop is None
        ):
            return
        status = speler.status if speler is not None and omzetting_gereed else "leeg"
        if status == "leeg" or omzetting_bezig:
            afspelen_knop.config(state="disabled")
            pauze_knop.config(state="disabled")
            stop_knop.config(state="disabled")
        else:
            afspelen_knop.config(
                state="disabled" if status == "afspelen" else "normal"
            )
            pauze_knop.config(
                state="normal" if status == "afspelen" else "disabled"
            )
            stop_knop.config(
                state="normal" if status in ("afspelen", "gepauzeerd") else "disabled"
            )
        omzet_knop.config(
            state=(
                "disabled"
                if omzetting_bezig or status in ("afspelen", "gepauzeerd")
                else "normal"
            )
        )

    def controleer_afspelen() -> None:
        if not venster_open:
            return
        try:
            werk_afspeelknoppen_bij()
        except Exception as error:
            print(f"Interne speler niet beschikbaar: {error}")
            status_label.config(text=f"Interne speler niet beschikbaar: {error}")
            if afspelen_knop is not None:
                afspelen_knop.config(state="disabled")
            if pauze_knop is not None:
                pauze_knop.config(state="disabled")
            if stop_knop is not None:
                stop_knop.config(state="disabled")
            if omzet_knop is not None and not omzetting_bezig:
                omzet_knop.config(state="normal")
            return
        root.after(300, controleer_afspelen)

    def afspelen() -> None:
        if speler is None or not omzetting_gereed:
            return
        try:
            speler.hervat()
            werk_afspeelknoppen_bij()
        except Exception as error:
            print(f"Afspelen mislukt: {error}")
            status_label.config(text=f"Afspelen mislukt: {error}")
            messagebox.showerror(
                "Afspelen mislukt",
                f"De audio kon niet worden afgespeeld:\n{error}",
                parent=root,
            )

    def pauzeren() -> None:
        if speler is None:
            return
        try:
            speler.pauze()
            werk_afspeelknoppen_bij()
        except Exception as error:
            print(f"Pauzeren mislukt: {error}")
            status_label.config(text=f"Pauzeren mislukt: {error}")
            messagebox.showerror(
                "Pauzeren mislukt",
                f"De audio kon niet worden gepauzeerd:\n{error}",
                parent=root,
            )

    def stop_afspelen() -> None:
        if speler is None:
            return
        try:
            speler.stop()
            werk_afspeelknoppen_bij()
            status_label.config(text="Afspelen gestopt.")
        except Exception as error:
            print(f"Stoppen mislukt: {error}")
            status_label.config(text=f"Stoppen mislukt: {error}")
            messagebox.showerror(
                "Stoppen mislukt",
                f"De audio kon niet worden gestopt:\n{error}",
                parent=root,
            )

    async def sla_op(
        tekst: str,
        uitvoer: Path,
        stem: str,
        rate: str,
        pitch: str,
        volume: str,
        klemtoon_ranges: tuple[tuple[int, int], ...],
    ) -> None:
        nonlocal speler, omzetting_bezig, omzetting_gereed
        try:
            if speler is not None:
                speler.ontlaad()
            communicate = edge_tts.Communicate(
                text=tekst,
                voice=stem,
                rate=rate,
                pitch=pitch,
                volume=volume,
                max_retries=4,
                retry_delay=1.0,
            )
            communicate.texts = maak_ssml_chunks(tekst, klemtoon_ranges)
            await communicate.save(str(uitvoer))
        except Exception as error:
            print(f"Omzetten mislukt: {error}")
            if venster_open:
                status_label.config(text="Omzetten mislukt.")
                messagebox.showerror(
                    "Omzetten mislukt",
                    f"Het MP3-bestand kon niet worden gemaakt:\n{error}",
                    parent=root,
                )
        else:
            print(f"Opgeslagen als: {uitvoer.resolve()}")
            omzetting_gereed = True
            if not venster_open:
                return
            try:
                if speler is None:
                    speler = Mp3Speler()
                speler.speel(uitvoer)
            except Exception as error:
                print(f"Intern afspelen mislukt: {error}")
                if venster_open:
                    status_label.config(
                        text="Opgeslagen, maar intern afspelen is mislukt."
                    )
                    messagebox.showwarning(
                        "Intern afspelen mislukt",
                        f"Het MP3-bestand is opgeslagen, maar kon niet intern worden afgespeeld:\n{error}",
                        parent=root,
                    )
            else:
                if venster_open:
                    status_label.config(
                        text=f"Opgeslagen en wordt intern afgespeeld: {uitvoer.resolve()}"
                    )
        finally:
            omzetting_bezig = False
            if venster_open:
                werk_afspeelknoppen_bij()

    def maken() -> None:
        nonlocal opslaan_taak, omzetting_bezig, omzetting_gereed
        volledige_tekst = tekstvak.get("1.0", "end-1c")
        voorloop_witruimte = len(volledige_tekst) - len(volledige_tekst.lstrip())
        tekst = volledige_tekst.strip()
        pad = pad_invoer.get().strip()
        if not tekst:
            messagebox.showerror("Geen tekst", "Voer eerst tekst in.", parent=root)
            return
        if not pad:
            messagebox.showerror("Geen bestandsnaam", "Voer een bestandspad in.", parent=root)
            return
        klemtoon_ranges = tuple(
            (
                tekstvak.count("1.0", begin, "chars")[0] - voorloop_witruimte,
                tekstvak.count("1.0", einde, "chars")[0] - voorloop_witruimte,
            )
            for begin, einde in zip(
                tekstvak.tag_ranges("klemtoon")[::2],
                tekstvak.tag_ranges("klemtoon")[1::2],
            )
        )
        omzetting_bezig = True
        omzetting_gereed = False
        status_label.config(text="Bezig met omzetten...")
        werk_afspeelknoppen_bij()
        opslaan_taak = asyncio.create_task(
            sla_op(
                tekst,
                Path(pad),
                stem_var.get(),
                f"{rate_var.get():+d}%",
                f"{pitch_var.get():+d}Hz",
                f"{volume_var.get():+d}%",
                klemtoon_ranges,
            )
        )

    def sluiten() -> None:
        nonlocal venster_open
        if speler is not None:
            try:
                speler.sluiten()
            except Exception as error:
                print(f"Interne speler afsluiten mislukt: {error}")
                messagebox.showwarning(
                    "Speler afsluiten mislukt",
                    f"De interne speler kon niet netjes worden afgesloten:\n{error}",
                    parent=root,
                )
        venster_open = False
        root.destroy()

    knoppen = tk.Frame(bediening)
    knoppen.pack(fill="x", pady=(10, 0))

    def toon_schrijftips() -> None:
        tips_venster = tk.Toplevel(root)
        tips_venster.title("Schrijftips voor natuurlijke spraak")
        tips_venster.geometry("680x500")
        tips_venster.minsize(500, 350)
        tips_venster.transient(root)

        tekst_frame = tk.Frame(tips_venster, padx=12, pady=12)
        tekst_frame.pack(fill="both", expand=True)
        tips_tekst = tk.Text(
            tekst_frame,
            wrap="word",
            font=("Segoe UI", 10),
            padx=8,
            pady=8,
        )
        scrollbar = ttk.Scrollbar(
            tekst_frame,
            orient="vertical",
            command=tips_tekst.yview,
        )
        tips_tekst.configure(yscrollcommand=scrollbar.set)
        tips_tekst.insert("1.0", SCHRIJFTIPS)
        tips_tekst.config(state="disabled")
        tips_tekst.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Button(tips_venster, text="Sluiten", command=tips_venster.destroy).pack(
            side="bottom",
            pady=(0, 12),
        )

    tk.Button(knoppen, text="Schrijftips", command=toon_schrijftips).pack(
        side="left",
        padx=(0, 8),
    )
    tk.Button(knoppen, text="Klemtoon aan/uit", command=wissel_klemtoon).pack(
        side="left",
        padx=(0, 8),
    )
    afspelen_knop = tk.Button(
        knoppen,
        text="Afspelen",
        state="disabled",
        command=afspelen,
    )
    afspelen_knop.pack(side="left", padx=(0, 8))
    pauze_knop = tk.Button(
        knoppen,
        text="Pauze",
        state="disabled",
        command=pauzeren,
    )
    pauze_knop.pack(side="left", padx=(0, 8))
    stop_knop = tk.Button(
        knoppen,
        text="Stop",
        state="disabled",
        command=stop_afspelen,
    )
    stop_knop.pack(side="left", padx=(0, 8))
    omzet_knop = tk.Button(
        knoppen,
        text="Omzetten naar MP3",
        width=18,
        command=maken,
    )
    omzet_knop.pack(side="right", padx=(0, 8))

    root.after(300, controleer_afspelen)
    root.protocol("WM_DELETE_WINDOW", sluiten)
    while venster_open:
        root.update()
        await asyncio.sleep(0.01)
    if opslaan_taak is not None:
        await opslaan_taak


async def main() -> None:
    await start_app()

if __name__ == "__main__":
    asyncio.run(main())