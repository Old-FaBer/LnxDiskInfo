# LnxDiskInfo

LnxDiskInfo è un’app GTK 4 per consultare lo stato SMART di HDD e SSD. Mostra il risultato SMART, la temperatura, le ore di accensione e gli attributi ATA. Per gli SSD NVMe mostra anche l’usura dichiarata dal disco e i contatori di lettura e scrittura. Alcuni contatori possono essere disponibili anche su SATA a seconda del modello.

## Installazione

Dalla cartella in cui hai scaricato il pacchetto, esegui il comando per la tua distribuzione.

**Fedora 45**

```bash
sudo dnf install ./lnxdiskinfo-0.1.1-1.fc45.noarch.rpm
```

**Debian 13**

```bash
sudo apt install ./lnxdiskinfo_0.1.1-1_all.deb
```

Apri **LnxDiskInfo** dal menu applicazioni e premi **Aggiorna**. Polkit chiederà l’autorizzazione di un amministratore per leggere i dischi. L’app usa `smartctl` in sola lettura. La disponibilità dei dati per i dischi USB dipende dal box o dall’adattatore.

Per vedere l’interfaccia con due dischi simulati, usa `lnxdiskinfo --demo`.

## Creazione dei pacchetti

Esegui i comandi dalla cartella dei sorgenti.

**RPM su Fedora**

```bash
sudo dnf install rpm-build desktop-file-utils
mkdir -p build/SOURCES
tar --transform='s,^\.,lnxdiskinfo-0.1.1,' \
    -czf build/SOURCES/lnxdiskinfo-0.1.1.tar.gz \
    ./lnxdiskinfo ./lnxdiskinfo-probe ./disk_report.py ./lnxdiskinfo.spec \
    ./io.github.OldFaBer.LnxDiskInfo.desktop ./io.github.OldFaBer.LnxDiskInfo.policy \
    ./README.md ./LICENSE ./packaging
rpmbuild --define "_topdir $PWD/build" -ba lnxdiskinfo.spec
```

I pacchetti vengono creati in `build/RPMS` e `build/SRPMS`.

**DEB su Debian**

```bash
./packaging/build-deb build
```

Il file DEB viene scritto in `build/`. Lo script usa `dpkg-deb` e può essere eseguito senza privilegi di amministratore.

## Licenza

MIT. Il progetto si ispira a [CrystalDiskInfo](https://github.com/hiyohiyo/CrystalDiskInfo) e usa smartmontools come dipendenza di sistema.
