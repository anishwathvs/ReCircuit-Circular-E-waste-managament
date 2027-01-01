# Research Validation Report: ECO-TRAP

Code examined: branch `ecotrap-integration`, commit `1ae4d95`. Other evidence: one 85 s demonstration video (30 fps), four photographs and the project brief.

## 1. Verified claims

| Claim in the paper | Evidence |
|---|---|
| Wiring: SS 5, SCK 18, MOSI 23, MISO 19, RST 22, 3.3 V, IRQ unused | Firmware in `hardware/ECO_TRAP_RFID/`, photographs |
| UID padded with zeros, upper case; 1.5 s delay; 30 s Wi-Fi limit; 15 s HTTP timeout; one reconnect attempt | Firmware source |
| Scan endpoint uses `x-api-key` and refuses everything if the server has no key | Route source; test cases 1, 3, 4, 5 |
| UID must be 8, 14 or 20 hexadecimal digits | Controller source; cases 6–8 |
| `RfidTag` 1:N `RfidScanEvent`; UID unique; no link to `Product`; 21 models in total | `schema.prisma`; duplicate insert was refused |
| History returns the latest 50, newest first; page polls every 3 s | Controller and page source; test with 63 events |
| Records rose from 16 to 19; new rows at 12:43:46, 12:43:51 and 12:43:54 am | Video at 13 s, 71 s and 77 s |
| Three HTTP 201 replies with three different scan IDs | Serial Monitor in the video |
| Scans from 29 December were still stored on 31 December | History rows; the 11:49:41 am row matches the supplied JSON time 06:19:41 UTC |
| Request time about 0.37 s and 0.33 s | 11 and 10 video frames between the payload line and the status line; uncertainty ±0.07 s; only two measurements |
| Library versions in Table VI | Lock files of the repository |
| Meaning of reader versions `0x00` and `0x82` | Source of the MFRC522 library |

The 19 times in Table VII were read from video frames. The oldest one (29 Dec, 11:40:37) is slightly blurred; please check it against the database.

## 2. Backend tests

These tests were made while the paper was being prepared. They used the unmodified project code with a local PostgreSQL 16 database, not the scanner and not Neon. Script and output: `backend_tests/`. Authors should run the script once themselves before submitting, because the paper reports these results as part of the work.

Thirteen of 14 cases behaved as intended. Weaknesses found and stated in the paper:

1. `GET /api/iot/rfid/scans` checks for a valid login but not for the ADMIN role. An ordinary user can read the history.
2. Malformed JSON returns 500 instead of 400.
3. Scanner ID and location are fixed in the controller and are not sent by the ESP32.

## 3. Statements that rest on the authors' account only

Nothing in the video or repository shows these. Keep them only if they are correct.

- Reader version `0x00` at first and `0x82` after reseating the wires
- Chip identified as ESP32-D0WD-V3
- Initial Wi-Fi connection problem
- Windows as the operating system of the laptop
- Tags registered through Prisma Studio. No Prisma Studio or Neon screenshot was supplied, so the paper has none.

## 4. Not tested, and stated as such in the paper

Read range, effect of metal, read accuracy or success rate, several tags or scanners, long operation, and invalid-key or unregistered-tag requests sent by the physical scanner. A scan does not prove that a device was deposited or recycled.

## 5. Corrections to the original brief

| Brief | Paper |
|---|---|
| Scanner ID and location sent by the ESP32 | Only the UID is sent; the other values are set by the server |
| History restricted to administrators | Restricted in the interface only |
| RFID tags linked to ReCircuit products | No such link exists yet; listed as future work |
| Two reference papers treated as related e-waste work | Both are smart-parking papers; cited as comparable IoT prototypes |

## 6. References

The 17 entries with a DOI were compared with the Crossref register on 1 January 2027: title, authors, journal, year, volume and pages agree. The others (reports, rules, standards, data sheets, documentation, the repository and [21]) were checked through search results or the source repository. The NXP and Espressif data sheets could not be opened from the working environment; their values come from search results. The full text of most papers was not read. Before submission please:

- open each cited paper and confirm that the sentence citing it is fair;
- confirm the author list of [21] (IRJET), which is not in Crossref, from the PDF. The match was likely but not certain. The two sample papers were not attached to the request, so the standard IEEE conference layout was used.

## 7. Images

- No image was generated or retouched. Screen frames were cropped and corrected for perspective. The frames used are in `evidence/`; `V` files carry the video time in their name.
- Figure 13(a) comes from the repository. Its totals are sample data.
- The paper, figures and evidence contain no scanner key, Wi-Fi password or database address.

**The demonstration video itself shows the scanner API key, Wi-Fi name and Wi-Fi password in the Arduino code.** Change both secrets and do not share the unedited video. Separately, the backend's JWT helper contains a fallback secret in the public repository; the server should refuse to start when `JWT_SECRET` is missing.
