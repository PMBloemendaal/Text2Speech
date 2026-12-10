# Tekst naar spraak

Een kleine Windows-desktopapp waarmee je Nederlandse tekst omzet naar een MP3-bestand. De app gebruikt `edge-tts` voor spraaksynthese en speelt de gemaakte MP3 intern af.

## Functies

- Kies uit de stemmen Colette, Fenna en Maarten.
- Pas spreeksnelheid, toonhoogte en volume aan.
- Selecteer een woord of een deel ervan en klik op **Klemtoon aan/uit** om nadruk toe te passen.
- Speel de MP3 in de app af, pauzeer of stop deze.
- Kies het uitvoerpad en sla de MP3 op.

De klemtoonselectie wordt als SSML-emphasis naar de spraakservice gestuurd. De uitspraak van nadruk kan per stem verschillen.

De schuifregelaars hebben de volgende bereiken: snelheid `-50%` tot `+50%`, toonhoogte `-10 Hz` tot `+10 Hz` en volume `-20%` tot `+20%`.

## Vereisten

- Windows
- Python 3.10 of hoger
- Een internetverbinding voor `edge-tts`
- Een beschikbaar audio-uitvoerapparaat voor intern afspelen

De tekst wordt naar de online spraakservice van `edge-tts` gestuurd om audio te genereren.

## Installeren en starten

Open PowerShell in de projectmap en voer uit:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe spreek.py
```

## Gebruiken

1. Voer tekst in of pas de voorbeeldtekst aan.
2. Selecteer desgewenst een stem en stel snelheid, toonhoogte en volume in.
3. Voor nadruk selecteer je de gewenste tekst — ook een deel van een woord — en klik je op **Klemtoon aan/uit**. De markering wordt vet weergegeven. Selecteer de tekst opnieuw en klik nogmaals om de markering te verwijderen.
4. Pas indien nodig het bestandspad aan.
5. Klik op **Omzetten naar MP3**. Na een geslaagde omzetting wordt het bestand opgeslagen en automatisch intern afgespeeld.
6. Gebruik **Pauze**, **Stop** en **Afspelen** om het afspelen te bedienen. Na stoppen begint **Afspelen** opnieuw vanaf het begin.

Tijdens het omzetten zijn de afspeelknoppen uitgeschakeld. Tijdens afspelen of pauzeren is omzetten uitgeschakeld; stop de audio eerst.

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
