# SatRadioPL 1.2.0
Nieoficjalna wtyczka Enigma2 do odbioru dosyłów radiowych DVB-IP/MPE. Autor: jackin (jackin-digi). Developed with assistance from ChatGPT (OpenAI).

Testowana wcześniej na Octagon SF8008 / OpenATV 8.1 beta. Obsługuje Jedynkę, Dwójkę, Trójkę, PR24, Polonię (ENG/UA) i Jedynkę AM, PS, eksperymentalny RadioText i pomiar bitrate AAC. Nie retransmituje programów przez internet.

## Instalacja
Wymaga Python 3, Enigma2, dvbsnoop, GStreamer 1.0 z fdsrc, aacparse, avdec_aac_fixed, audioconvert i alsasink, ALSA oraz pkill. Na odbiorniku jako root, z katalogu repozytorium: `sh install.sh`. Następnie restart GUI. Wybierz właściwy dosył satelitarny (12555 V, 1302 ksym/s według konfiguracji testowej), a potem Menu → Wtyczki → SatRadioPL. OK uruchamia stację, EXIT kończy odtwarzanie. Automatyczne otwieranie działa dla zapisanej w kodzie referencji usługi.

## Ograniczenia
Stałe PID-y, adapter0/demux0 i referencja usługi mogą wymagać dostosowania. Parser jest specyficzny dla testowanego dosyłu, nie jest pełną implementacją MPE/RTP/UECP. Zegar PS może pochodzić z lokalnego czasu, a parametry AAC są częściowo wpisane na stałe. Brak pełnej walidacji ramek UECP i obsługi błędów odtwarzania. Pliki /tmp oraz zatrzymywanie procesów zakładają pojedynczą instancję na zaufanym odbiorniku. Nie testowano innych modeli ani nowego instalatora na sprzęcie.

## English
Unofficial Enigma2 plugin for receiving Polish Radio satellite contribution feeds. Requires a tuned compatible DVB service, dvbsnoop, Python 3 and GStreamer AAC/ALSA components. Select a station with OK; EXIT stops playback. Fixed service reference, PIDs and demux path may need adjustment. Experimental feed-specific metadata parser. No audio recordings or third-party binaries included.

## License
MIT for the original source code; see LICENSE. Third-party dependencies retain their own licenses. Independent project; not affiliated with, endorsed by or sponsored by Polskie Radio S.A.

## Migracja / Migration
Przed instalacją zamknij starą wtyczkę i usuń poprzedni pakiet poleceniem `opkg remove enigma2-plugin-extensions-polskieradiosat`. Nie uruchamiaj obu wersji równocześnie. / Close and uninstall the old plugin before installing this version.

Pakiet IPK: `opkg install /tmp/enigma2-plugin-extensions-satradiopl_1.2.0_all.ipk`, następnie restart GUI. Zależności GStreamer i dvbsnoop muszą być dostępne w obrazie.
