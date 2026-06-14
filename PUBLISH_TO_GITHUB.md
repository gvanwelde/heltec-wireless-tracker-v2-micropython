# Publish the first release to GitHub — manual

This guide publishes the `firmware_test` repository from your local machine to a
new GitHub repository and creates the v0.1.0 release.

---

## Step 1: create the GitHub repository

1. Open https://github.com/new while logged in to your GitHub account.
2. Fill in:
   - **Repository name:** `heltec-wireless-tracker-v2-micropython`
   - **Description:** *MicroPython bring-up / test firmware for the Heltec Wireless Tracker V2 (ESP32-S3FN8).*
   - **Visibility:** Public
3. **Do NOT** tick any of:
   - Add a README
   - Add .gitignore
   - Choose a license
4. Click **Create repository**.

GitHub will then show a page with a URL like:

```
https://github.com/YOUR_USERNAME/heltec-wireless-tracker-v2-micropython.git
```

Replace `YOUR_USERNAME` in the commands below with your real GitHub username.

---

## Step 2: push the local repository

Open a terminal and run:

```bash
cd /home/gerrie/playground/dragracer/firmware_test
git remote add origin https://github.com/YOUR_USERNAME/heltec-wireless-tracker-v2-micropython.git
git branch -M main
git push -u origin main
git push origin v0.1.0
```

If GitHub asks for credentials, use a personal access token or log in via the
GitHub CLI / web flow.

---

## Step 3: create the GitHub Release

1. Go to:
   ```
   https://github.com/YOUR_USERNAME/heltec-wireless-tracker-v2-micropython/releases/new
   ```
2. In the **Choose a tag** field, type `v0.1.0` and select "Create new tag: v0.1.0".
3. **Release title:**
   ```
   Heltec Wireless Tracker V2 MicroPython Firmware v0.1.0
   ```
4. **Release notes:** copy the text from `docs/RELEASE_NOTES.md` into the
   description box, or paste this:

   ```markdown
   First public release of the bring-up / test firmware for the Heltec Wireless Tracker V2.

   ## Supported hardware
   - Heltec Wireless Tracker V2 (ESP32-S3FN8, 8 MB flash)

   ## What works
   - ST7735S 80×160 TFT in portrait and landscape
   - UC6580 multi-GNSS receiver (NMEA 115200 baud)
   - SX1262 LoRa transceiver — driver init and TX verified
   - Battery voltage ADC
   - USER button + backlight control
   - Wi-Fi STA scan
   - BLE controller MAC read

   ## Firmware changes vs stock MicroPython
   - Disabled external Octal PSRAM (`CONFIG_SPIRAM=n`) — frees GPIO 33-40
   - Disabled USB-Serial/JTAG peripheral — frees GPIO 43/44
   - TinyUSB CDC REPL on USB-C

   ## Flash command
   ```bash
   python3 -m esptool --chip esp32s3 -p /dev/ttyACM0 -b 460800 \
       --before default-reset --after hard-reset write_flash \
       0x0 heltec-tracker-v2-micropython-v0.1.0.bin
   ```

   ## Third-party software
   - SX1262 driver derived from `micropySX126X` (MIT)
   - ST7735S driver structure derived from Adafruit ST7735 libraries (MIT)
   ```

5. Attach the binary:
   - Click **Attach binaries by dropping them here or selecting them**.
   - Select the file:
     ```
     /home/gerrie/playground/dragracer/firmware_test/firmware/heltec-tracker-v2-micropython-v0.1.0.bin
     ```
6. Click **Publish release**.

---

## Done

Your repository and first release are now public.  Share the release URL:

```
https://github.com/YOUR_USERNAME/heltec-wireless-tracker-v2-micropython/releases/tag/v0.1.0
```

---

## Notes

- The local repo already includes `LICENSE`, `THIRD_PARTY.md`, a `.gitignore`,
  the MicroPython board definition, and the prebuilt firmware binary.
- The firmware binary MD5 is `6a0058673424220007ee1fa4e8b31472`.
- This project is the hardware bring-up foundation for the separate
  **dragracer** application, which will be released in its own repository.
