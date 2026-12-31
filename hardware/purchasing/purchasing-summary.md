# REG r2 purchasing summary: one complete unit

One unit = main + mod-cha + mod-chb + two module cables. USD, excluding shipping, tax and tariffs.
Use **digikey-order.csv** or **digikey-quick-add.txt** (Qty, DigiKey PN, RefDes) to order a complete unit.
Per-board files are standalone orders. Parts below $0.10 are rounded up to 10; combining boards avoids duplicate rounding.
Combined reference designators are prefixed MAIN-, CHA- and CHB-. DNP and excluded parts are not ordered.

| Board | Lines | Fitted parts | Standalone order | Fitted-part cost at combined prices | Share of combined order |
|---|---:|---:|---:|---:|---:|
| main | 42 | 73 | $45.78 | $42.80 | $45.26 |
| mod-cha | 36 | 77 | $49.86 | $47.86 | $49.14 |
| mod-chb | 33 | 76 | $48.88 | $47.49 | $48.14 |
| cables | 2 | 5 | $23.19 | $3.87 | $23.19 |
| **Combined unit** | 80 | 231 | $165.73 | $142.01 | $165.73 |

**Combined DigiKey order: $165.73.** Sum of standalone board and cable orders: $167.71.
Surplus parts in the last column are allocated in proportion to each board's required quantity.

## Cables and shields

- 4 x Adam Tech BHR-12-VUA headers (2057-BHR-12-VUA-ND): two on main, one on each module; included in board orders.
- 4 x Adam Tech FCS-12-SG IDC sockets (2057-FCS-12-SG-ND): two per cable.
- Wurth 63911215521CAB (732-11802-ND): each unit is one pre-cut **1 m** (3.28 ft) 12-conductor ribbon, sold as bagged pieces. One piece makes both cables.
  DigiKey shows prices for 10 ($2.147 each, $21.47), 30 ($1.89067) and 50 ($1.59600); no single-piece price was shown.
  The order lists 10. Check at DigiKey whether fewer can be ordered.
- **mod-cha SH1** has no MPN. A second Masach MS548-10S (2333-MS548-10S-ND, $3.46) is included provisionally; confirm that it fits.

## Price and stock sources

- New parts, connectors, cable, shield and BSS138: DigiKey US product pages, 2026-12-30; see digikey-verified.json.
- Other carried-over parts: r1b purchasing data from 2026-12-29/30, priced at the r1b order quantities; not all rechecked.
- Previous r1b purchasing substitutions on the main board are retained. See footprint-mismatches.csv before layout.
