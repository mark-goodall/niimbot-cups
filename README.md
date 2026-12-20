# niimbot-cups

CUPS driver for the Niimbot D110 label printer, over USB or Bluetooth, for use with
glabels (or anything else that prints through CUPS).

- `niimbot`: the CUPS backend and a command-line tool in one stdlib-only Python 3 file.
  The PPD passes CUPS raster straight to it; it thresholds, turns the label to the head,
  and talks the Niimbot protocol (packet format and D110 print sequence from
  [niimbluelib](https://github.com/MultiMote/niimbluelib)).
- `ppd/niimbot-d110.ppd`: 203 dpi, label sizes, density, label type, threshold.
- `glabels/niimbot-d110.template`: matching glabels templates (brand "Niimbot").
- Both are generated from one size table by `tools/gen_files.py`.

## Label roll RFID

Before and after every job the backend reads the roll's RFID tag and reports it to CUPS:

- `marker-levels` (percent of labels left), `marker-message` ("187 of 252 labels left")
  and `marker-supply-low-warning` below 10 %. GNOME Settings, `lpstat` and the CUPS web
  page show these.
- The roll's label type (gaps / transparent) is sent to the printer when *Label Type* is
  *Automatic*.
- If the roll's barcode is in the label table, its size names the supply and a warning is
  logged when the job's label length doesn't match. The tag holds no dimensions, so sizes
  come from `KNOWN_LABELS` in `niimbot` or `/etc/cups/niimbot-labels.conf`:

      # barcode   width_mm  length_mm  description
      02282280    15        30         white, with gaps

CUPS's *ReportLevels* command reads the levels without printing:

    printf '#CUPS-COMMAND\nReportLevels\n' | lp -d D110 -o document-format=application/vnd.cups-command

## Install

### Debian / Ubuntu packages

Each release (a `vX.Y.Z` tag) builds two packages, attached to the
[GitHub release](https://github.com/mark-goodall/niimbot-cups/releases):

- `printer-driver-niimbot`: the backend, PPD, `/usr/bin/niimbot`, man page and
  `/etc/cups/niimbot-labels.conf`
- `glabels-data-niimbot`: the glabels templates, system-wide

```
sudo apt install ./printer-driver-niimbot_*_all.deb ./glabels-data-niimbot_*_all.deb
lpinfo -m | grep -i niimbot      # lsb/usr/niimbot/niimbot-d110.ppd
sudo lpadmin -p D110 -E -v niimbot:/dev/serial/by-id/usb-YICHIP3121_... \
    -m lsb/usr/niimbot/niimbot-d110.ppd
```

To use `niimbot status` over USB as a normal user, add yourself to `dialout`.
Build locally with `dpkg-buildpackage -us -uc -b` (needs `debhelper`). To release,
push a tag: `git tag v0.1.0 && git push origin v0.1.0`; `v1.2.3-rc.1` makes a
pre-release (Debian version `1.2.3~rc.1`).

### From the source tree

    sudo ./install.sh --add-queue

This installs the backend (`/usr/lib/cups/backend/niimbot`, mode 0700 so cupsd runs it as
root and it can open the serial port and RFCOMM socket), the PPD, `/usr/local/bin/niimbot`,
and the glabels templates in your `~/.config/libglabels/templates`. `--add-queue` creates
queue `D110` for the first USB printer, or a paired Bluetooth one. To add a queue by hand:

    sudo lpadmin -p D110 -E -P /usr/share/ppd/niimbot/niimbot-d110.ppd \
        -v niimbot:/dev/serial/by-id/usb-YICHIP3121_YICHIP3121_Virtual_ComPort_in_FS_Mode_00000000050C-if00
    sudo lpadmin -p D110-bt -E -P /usr/share/ppd/niimbot/niimbot-d110.ppd \
        -v niimbot://bt/05:16:F8:35:89:64

Bluetooth uses classic RFCOMM channel 1 and needs no pairing. The D110 shows two addresses;
the RFCOMM one is the MAC it reports (`05:16:F8:35:89:64` here, name `D110-F816052337`).
It is not visible while a phone app is connected to it.

## Sharing over the network

The printer can be shared from the machine it is attached to; clients need no driver.

    sudo cupsctl --share-printers
    sudo lpadmin -p D110 -o printer-is-shared=true

Clients find it through DNS-SD (needs `avahi-daemon` on the server) or add it by hand:

    sudo lpadmin -p D110 -E -v ipp://nano.local/printers/D110 -m everywhere

Tested with a client container: the driverless queue gets all label sizes, the label
types and the supply message; glabels' GTK print path arrives on the server as
`PageSize=Custom.85.04x42.52` and prints the same as locally. Copy
`glabels/niimbot-d110.template` to the client for glabels.

## Switched-off printer

The D110 switches itself off when idle. Over USB it still answers and accepts a job when
off (the cable powers its controller) but never prints, and its light stays steady
(charging) rather than flashing. The backend notices when the printer's status does not move
for 5 s, shows "Printer is switched off - press its power button" and keeps retrying every
~15 s; the label prints once the printer is switched on. Over Bluetooth a switched-off
printer just isn't reachable, and the backend waits for it.

## glabels

Choose *Niimbot → D110-30x15* (etc.) for a new label. Labels are drawn landscape, length
along the feed. The dashed markup is the 12 mm the 96-dot head covers; on 14 and 15 mm
labels keep content inside it. Print to the D110 queue; glabels/GTK sends
`PageSize=Custom.WxH`, which CUPS matches to the PPD size.

## Command line

    niimbot status [URI]          # model, battery, lid, labels left, roll barcode/type
    niimbot print URI file.pbm    # PBM (landscape is turned like a CUPS job) or CUPS raster
            [--density 1-3] [--copies N] [--label-type N] [--rotate auto|yes|no]

Without a URI, `status` uses the first USB printer. `NIIMBOT_DEBUG=1` logs every packet
sent and received, for the CLI and the backend.

## Tests

- `tests/docker/`: CUPS + glabels + GTK in an Ubuntu 22.04 container, with the USB
  printer passed through, so the whole chain can be tested without root:

      docker build -t niimbot-cups-test tests/docker && tests/docker/run.sh
      docker exec niimbot-cups-test sh -c 'glabels-3-batch -o /tmp/t.pdf /src/tests/test-30x15.glabels && lp /tmp/t.pdf'
      docker exec niimbot-cups-test xvfb-run -a python3 /src/tests/gtk_print.py D110 30 15   # glabels' GTK path

- `tests/compare_niimbluelib/run.sh`: checks bitmap packets are byte-identical to niimbluelib's.
- `tests/test_raster.py`: checks raster decoding is the same for v3 8-bit grey, 1-bit
  black and v2 compressed rasters (big- and little-endian).
- `tests/raster_to_pbm.py`: shows what the head would get from a captured raster.
- `tests/make_test_pbm.py`: orientation test label (border, top-left square, "F", mm ruler).

## Known limits

- Only the D110 (model IDs 2304/2305) print sequence is implemented and tested.
- Label sizes for barcodes other than `02282280` are unknown until added to the table.
- Supply levels in CUPS only update when a job or ReportLevels runs.
- The printer starts each label about 1 mm after the leading edge; this is not compensated.
- Printing over BLE (GATT) is not implemented; RFCOMM covers the D110.

## Licence

MIT, see `LICENSE`. Protocol details come from
[niimbluelib](https://github.com/MultiMote/niimbluelib) (MIT, MultiMote) and the
[NIIMBOT community wiki](https://printers.niim.blue/); no code is copied from them.
