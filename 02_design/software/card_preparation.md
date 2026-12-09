# LSN-A-0001 rev C: SD card preparation and hardware test tools

Issued as appendix A06 of the build document, with `bringup.py` and `plot_log.py`. It gets a
built unit to the point where the hardware test (TP-002, appendix A03) can be run.

**What this is not.** It is not the product software. Nothing here starts by itself or sends
readings to a server: after a power cut the test tool is started again by hand. The product
software `lsn-node` is a separate item, still a draft (`02_design/software/lsn-node/`), and is
not released with the hardware.

**Monitoring only. The lab sensor node is not a certified safety or gas alarm.** (REQ-015)

**No credentials in the repository.** Wi-Fi passwords, user passwords, join keys and server
addresses are entered in Raspberry Pi Imager or on the unit, never written in a file here
(REQ-010).

## You need
- The microSD card (B2) and a computer with a card reader.
- Raspberry Pi Imager (raspberrypi.com/software), or your organization's prepared image.
- A Wi-Fi network on **2.4 GHz**: the Raspberry Pi Zero 2 W has no 5 GHz radio. Imager can only
  set up a network with a plain password (WPA2). A phone hotspot set to 2.4 GHz is enough for the
  test; an enterprise network (a login with a user name) is set up after the first boot, by your
  organization's instructions.
- The unit's serial number, from its traveller (A04): `LSN-A-0001-YYMMDD<letter>`.

## 1. Flash the card
If your organization has a prepared image for its Raspberry Pis, flash that instead and follow
its instructions for the name and the network; then go to step 3. Do not apply Imager's
settings on top of a prepared image.

Otherwise, in Raspberry Pi Imager:
1. Device: Raspberry Pi Zero 2 W. Operating system: Raspberry Pi OS Lite (64-bit). Storage: the card.
2. Edit the settings before writing:
   - **Hostname:** your organization's prefix for its computers, if it has one, then the serial
     number in lower case (build B001: `sdl99-pi0-lsn-a-0001-261202a`).
   - **User name and password:** your own. Somebody must know the password: `sudo` asks for it.
   - **Wi-Fi:** the 2.4 GHz network and its password, and your country.
   - **Services:** SSH on.
3. Write the card. Put it in the Pi at step 2 of the assembly instructions.

## 2. First boot
1. Power the unit. The first boot takes a few minutes.
2. From a computer on the same network: `ssh <user>@<hostname>.local`.
   If it does not answer: check the network is 2.4 GHz, and that your computer is not sending
   local addresses through a VPN (this happened in build B001).

## 3. Turn on I2C and install the test tools
On the unit:
```
sudo raspi-config nonint do_i2c 0
sudo apt install -y i2c-tools
python3 -m venv ~/venv
~/venv/bin/pip install adafruit-blinka 'gpiod>=2.2.2,<3' adafruit-circuitpython-tca9548a     adafruit-circuitpython-sht4x adafruit-circuitpython-hdc302x adafruit-circuitpython-lps2x     adafruit-circuitpython-bme680 adafruit-circuitpython-sgp40 adafruit-circuitpython-bme280
```
The virtual environment is needed: Raspberry Pi OS refuses a system-wide `pip install`, and the
sensor library does not work without `gpiod`.

Copy `bringup.py` from this appendix to the unit, from your computer:
```
scp bringup.py <user>@<hostname>.local:~
```

## 4. Check, then run TP-002
```
i2cdetect -y -q 1
```
must list `70` (the multiplexer on the sensor board) and nothing else: every sensor sits behind
it. Then read each channel on its own, write the board's serial number to its ID memory, start
the log and carry on with TP-002 (A03), which these are steps 1 to 3 of:
```
~/venv/bin/python bringup.py scan
~/venv/bin/python bringup.py id --write <board serial>
nohup ~/venv/bin/python bringup.py log --out bringup_<serial>.csv &
```
It writes one reading every 5 s and keeps running after you log out. Stop it with
`pkill -f bringup.py`. Copy the log off the unit and keep it in the build's folder with the
traveller:
```
scp <user>@<hostname>.local:~/bringup_<serial>.csv .
python plot_log.py bringup_<serial>.html bringup_<serial>.csv
```
`plot_log.py` runs on your computer and draws the log as one page that can be zoomed.

## How far this has been tried
Rev C (ECR-006): the multiplexer commands, the new libraries and `bringup.py` itself have not been
run yet; they were written before the first rev C unit was built. The first build checks them.
The rest of this section is about rev B.

Every command above was run on the two units of build B001 (2026-12-02 and 2026-12-03), but not
as one pass on one card: the cards were first flashed with Raspberry Pi Imager, where the
network and VPN problems of step 2 were found, and then flashed again with the lab's own
prepared image, on which the test tools were installed and TP-002 was run. The Imager screens
were not written down during that build, so their names may differ from the list in step 1.

Library versions are not pinned. Record what was installed (`~/venv/bin/pip freeze`) in the
build record when a version matters.
