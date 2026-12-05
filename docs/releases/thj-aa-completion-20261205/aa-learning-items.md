# Learning Enchanter enchantments and Tinkering Mastery

This source candidate restores the right-click lesson on the existing items. The normal AA window still treats these families as grant-only. Their original level, race, held-class, item acquisition and AA rank requirements apply. The item levels place the lessons above the current level-50 cap.

| Ability | Item | Required item level | Recorded PEQ source |
|---|---|---:|---|
| Enchant Palladium | 37589 | 51 | Palik Agrolm |
| Enchant Palladium Trio | 37598 | 52 | Palik Agrolm |
| Mass Enchant Palladium | 37590 | 53 | Palik Agrolm or recipe 12045 |
| Greater Mass Enchant Palladium | 37596 | 54 | Recipe 12046 |
| Enchant Temporite | 39749 | 65 | Recipe 12337 |
| Mass Enchant Temporite | 39750 | 66 | Recipe 12338 |
| Enchant Cosgrite | 45974 | 70 | Recipe 12772 |
| Mass Enchant Cosgrite | 45975 | 71 | Recipe 12773 |
| Tinkering Mastery I–III | 98471–98473 | 51 | Rylin Coil, Ak'Anon, task 2244 |

Palik uses merchant list 408162. Alternate Trio scroll 37373 uses the same lesson as 37598, with its own PEQ restrictions (level 51, Drakkin, Monk or Druid item mask) as well as the Enchanter AA gate. Its acquisition source was unconfirmed. The production-parity quest volume contained Rylin's book-award script and no item scripts under the nine referenced script IDs. Rylin gives all three books on the 16875 turn-in while task activity 1 is active.

The Enchanter tomes spend zero AA points and consume exactly one scroll on success. A Gnome with an eligible held class pays 3, 6 and 9 AA points for Tinkering Mastery ranks I, II and III. Each book stays in inventory. The zone locks the saved item, character balance and earned ranks. A failure to confirm the transaction forces a character reload.

The release needs the paired zone build and the release's AA availability data. These lessons use the existing RoF2 item definitions, effect 11370, merchant lists, recipes and Rylin script.

## In-game QA

1. On isolated test characters at the item levels, buy the Enchant Palladium scroll from Palik and craft a later scroll. Use a stack of two as a secondary Enchanter. Verify one item remains, the correct AA appears, and the AA-point balance stays the same. Retry from the same slot, zone and relog. The remaining copy and saved rank should persist.
2. Try with a level-50 character and with a character missing Enchanter. Both keep the item. Try the AA-window purchase before using a qualifying scroll and verify the character needs the item. Use a different Learn Ability item and verify its ordinary click path.
3. Ask Rylin Coil in Ak'Anon about “tinkering mastery,” follow task 2244, and hand in item 16875 during the proper activity. On a qualifying level-51+ Gnome, use book III first, try I with fewer than 3 points, then use I/II/III with 18 points. Verify each rank, total expenditure, retention of all three books and duplicate rejection after relog. Try as a non-Gnome and with an ineligible held-class combination.
4. On the isolated database, interrupt the transaction between inventory and rank writes, reconnect and check the saved item, rank and wallet together. Exercise the last unit and a multi-count stack. Confirm a generic item click and a normal AA purchase still work.

Automated coverage lives in `tools/tests/test_aa_learning_items.py`. It compiles the native click gate and checks transaction ordering, catalog values, real temporary-table rollback and stack removal. Player-client acceptance is pending.
