# Tekst naar spraak

Een kleine Windows-desktopapp waarmee je Nederlandse tekst omzet naar een MP3-bestand. Je kunt `edge-tts` of `gTTS` kiezen voor spraaksynthese. De app speelt de gemaakte MP3 intern af.

## Functies

- Kies tussen `edge-tts` en `gTTS`.
- Kies bij `edge-tts` uit de stemmen Colette, Fenna en Maarten. Bij `gTTS` is de stemkeuze uitgeschakeld.
- Pas spreeksnelheid, toonhoogte en volume aan.
- Speel de MP3 in de app af, pauzeer of stop deze.
- Kies het uitvoerpad en sla de MP3 op.

Spreeksnelheid, toonhoogte en volume worden alleen door `edge-tts` toegepast. De schuifregelaars blijven bij `gTTS` actief, maar hebben daar geen effect. `edge-tts` ondersteunt geen aangepaste SSML; daarom kan de app geen nadruk op een geselecteerd woord toepassen.

De schuifregelaars hebben de volgende bereiken: snelheid `-50%` tot `+50%`, toonhoogte `-10 Hz` tot `+10 Hz` en volume `-20%` tot `+20%`.

## Vereisten

- Windows
- Python 3.10 of hoger
- Een internetverbinding voor `edge-tts` of `gTTS`
- Een beschikbaar audio-uitvoerapparaat voor intern afspelen

De tekst wordt naar de online spraakservice van de geselecteerde engine gestuurd om audio te genereren.

## Installeren en starten

Open PowerShell in de projectmap en voer uit:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe spreek.py
```

## Gebruiken

1. Voer tekst in of pas de voorbeeldtekst aan.
2. Selecteer `edge-tts` of `gTTS`. Bij `edge-tts` kun je ook een stem kiezen.
3. Stel desgewenst snelheid, toonhoogte en volume in; deze instellingen gelden alleen voor `edge-tts`.
4. Pas indien nodig het bestandspad aan.
5. Klik op **Omzetten naar MP3**. Na een geslaagde omzetting wordt het bestand opgeslagen en automatisch intern afgespeeld.
6. Gebruik **Pauze**, **Stop** en **Afspelen** om het afspelen te bedienen. Na stoppen begint **Afspelen** opnieuw vanaf het begin.

Tijdens het omzetten zijn de afspeelknoppen uitgeschakeld. Tijdens afspelen of pauzeren is omzetten uitgeschakeld; stop de audio eerst.

## Uitspraak aanpassen met gTTS

De app gebruikt standaard de ingebouwde tekstvoorbewerkingen van gTTS. Je kunt in de code extra voorbewerkingen toevoegen om bijvoorbeeld een afkorting anders te laten uitspreken. Deze aanpassing is niet beschikbaar in het formulier.

Voeg in [`spreek.py`](./spreek.py), bij het aanmaken van `gTTS`, bijvoorbeeld een functie toe die tekst aanneemt en aangepaste tekst teruggeeft:

```python
from gtts.tokenizer import pre_processors

def uitspraak(tekst: str) -> str:
    return tekst.replace("LUMC", "el uu em see")

generator = gTTS(
    text=tekst,
    lang="nl",
    pre_processor_funcs=[
        pre_processors.tone_marks,
        pre_processors.end_of_line,
        pre_processors.abbreviations,
        uitspraak,
        pre_processors.word_sub,
    ],
)
```

Zodra je `pre_processor_funcs` zelf instelt, vervangt jouw lijst de standaardlijst. Neem daarom de standaardverwerkers op als je die wilt behouden. Voorbewerkingen kunnen de tekst en uitspraak veranderen, maar niet de stem, toonhoogte of het volume.

## Windows-executable bouwen

Installeer PyInstaller in de virtuele omgeving en bouw met het meegeleverde spec-bestand:

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm TekstNaarSpraak.spec
```

De executable verschijnt als `dist\TekstNaarSpraak.exe`. De huidige Windows-build staat in [dist/TekstNaarSpraak.exe](dist/TekstNaarSpraak.exe).

## Problemen oplossen

- **De service sluit de verbinding voordat audio is ontvangen:** de app probeert dit automatisch vier keer opnieuw met oplopende wachttijden. Blijft de fout optreden, probeer het later opnieuw, kies een andere stem of gebruik een ander netwerk.
- **Intern afspelen mislukt:** controleer of Windows een audio-uitvoerapparaat beschikbaar heeft.
