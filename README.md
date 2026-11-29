# LnxDiskInfo

LnxDiskInfo è un’app GTK 4 per consultare lo stato SMART di HDD e SSD su Fedora. Mostra il risultato SMART, la temperatura, le ore di accensione e gli attributi ATA. Per gli SSD NVMe mostra anche l’usura dichiarata dal disco e i contatori di lettura e scrittura. Alcuni contatori possono essere disponibili anche su SATA a seconda del modello.

## Installazione su Fedora

Scarica l’RPM e installalo dalla cartella in cui l’hai salvato.

```bash
sudo dnf install ./lnxdiskinfo-0.1.0-1.fc45.noarch.rpm
```

Apri **LnxDiskInfo** dal menu applicazioni e premi **Aggiorna**. Polkit chiederà l’autorizzazione di un amministratore per leggere i dischi. L’app usa `smartctl` in sola lettura. La disponibilità dei dati per i dischi USB dipende dal box o dall’adattatore.

Per vedere l’interfaccia con due dischi simulati, usa `lnxdiskinfo --demo`.

## Avvio dal sorgente

```bash
sudo dnf install gtk4 python3-gobject
/usr/bin/python3 lnxdiskinfo --demo
```

Per leggere dischi reali, installa l’RPM. Il pacchetto installa l’eseguibile dedicato e la relativa azione Polkit.

## Creazione dell’RPM

Dalla cartella dei sorgenti, su Fedora.

```bash
sudo dnf install rpm-build desktop-file-utils
mkdir -p build/SOURCES
tar --transform='s,^\.,lnxdiskinfo-0.1.0,' \
    -czf build/SOURCES/lnxdiskinfo-0.1.0.tar.gz \
    ./lnxdiskinfo ./lnxdiskinfo-probe ./disk_report.py ./lnxdiskinfo.spec \
    ./io.github.OldFaBer.LnxDiskInfo.desktop ./io.github.OldFaBer.LnxDiskInfo.policy \
    ./README.md ./LICENSE
rpmbuild --define "_topdir $PWD/build" -ba lnxdiskinfo.spec
```

I pacchetti vengono creati in `build/RPMS` e `build/SRPMS`.

## Licenza

MIT. Il progetto si ispira a [CrystalDiskInfo](https://github.com/hiyohiyo/CrystalDiskInfo) e usa smartmontools come dipendenza di sistema.
