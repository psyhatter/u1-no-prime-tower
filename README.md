# Snapmaker U1: multicolour prints without a prime tower

A printer preset for **Snapmaker Orca** that lets the Snapmaker U1 print multicolour and multi-material models with the prime tower turned off. On each tool change the new tool is primed in the purge chute at the back of the printer, then it returns to the print.

## Why

**A prime tower wastes a lot of filament.** On a small multicolour model the tower can weigh more than the model itself. The U1 has a separate nozzle for each tool, so a tool change does not need to flush the old colour out: the new tool only needs a short prime, and the chute is enough for that.

**A prime tower mixes your filaments.** Every layer of the tower holds every colour and material of the print, and they cannot be separated afterwards. If you recycle filament, that waste is lost. A chute purge comes from one nozzle, so each piece is a single filament that you can sort by colour or material.

For example, the [Adorable Baby Dragon](https://makerworld.com/en/models/408689-adorable-baby-dragon-no-supports) by IK3Digital, the dragon that comes on the U1, sliced with the stock *0.20mm Standard* process and Snapmaker PLA in four colours (453 tool changes):

![The same dragon sliced with a prime tower and with this preset](docs/images/dragon-tower-vs-no-tower.png)

| | With a prime tower | This preset |
| --- | --- | --- |
| Filament in all | 76 g | 44 g |
| of it waste | 41 g in the tower, all colours mixed | 8 g in the chute, one colour per piece |

The print takes **42 % less filament**, and the waste drops from 41 g to 8 g.

## What you get

- **No tower on the bed.** You save the tower's filament and get the bed space back.
- **Nothing to install on the printer.** It uses only the macros that stock U1 firmware already has.
- **No slicer build.** It is plain custom G-code in a printer preset, so it works in the Snapmaker Orca you already have.
- **With the prime tower on**, the preset prints like the stock one. Single-colour prints get the same time estimate as with the stock preset, since they have no tool changes. Multicolour prints with a tower are estimated about 10 s longer per tool change, because Orca has one *Tool change time* per printer preset and cannot pick it by the tower setting. Use the stock preset for those prints if the estimate matters.

Tested with Snapmaker Orca 2.4.2, stock U1 firmware 2.1.2 and 0.4 mm nozzles.

## What happens on a tool change

With the prime tower off, every tool change after the first layer goes like this:

![A tool change without a prime tower, side view](docs/images/tool-change.svg)

1. **The next tool starts heating while the current one is still printing.** It heats from its standby temperature, set by ooze prevention, which the U1 process presets turn on. Orca's *Preheat time* decides how early this starts. See [Recommended process settings](#recommended-process-settings).
2. **The printer swaps tools and moves the new tool to the purge chute.** Any wait for temperature happens there, not over the model. The stock tool change waits right above the print, where the old tool can drip onto it.
3. **The new tool is primed in the chute.**
   - It first pushes back the filament retracted when the tool was parked (the filament's tool-change retraction: 5 mm for stock PLA, 10 mm for stock PETG), so the tool starts from full pressure.
   - Then it purges the filament's *Minimal purge on wipe tower* volume, at a speed held under the filament's maximum volumetric speed.
   - Then it retracts 0.5 mm, runs the part fan for 5 s, and cuts, wipes and drops the purge with the stock U1 macros.
4. **The tool returns over the print.** It travels 1.5 mm above the highest printed layer to where the old tool stopped, then goes down. A freshly primed nozzle never drags across the part.

The first use of each tool in a print is primed by the printer's own `SM_PRINT_PREEXTRUDE_FILAMENT`, as in stock prints.

## Install

1. **Download the preset for your nozzle size** from [`presets/`](presets/), or download the whole repository as a ZIP (**Code → Download ZIP**) and unpack it. The presets are:
   - `Snapmaker U1 (0.2 nozzle) - No Prime Tower.json`
   - `Snapmaker U1 (0.4 nozzle) - No Prime Tower.json`
   - `Snapmaker U1 (0.6 nozzle) - No Prime Tower.json`
   - `Snapmaker U1 (0.8 nozzle) - No Prime Tower.json`
2. **Import the preset.** In Snapmaker Orca choose **File → Import → Import Configs...**, then select the downloaded `.json` file.

   <img src="docs/images/orca-import-configs.png" alt="File, Import, Import Configs in Snapmaker Orca" width="540">

3. **Select the printer.** In the **Printer** list choose **Snapmaker U1 (0.4 nozzle) - No Prime Tower**, or the one for your nozzle. Its stock settings are unchanged, so your filament and process presets still work with it.

   <img src="docs/images/orca-printer-list.png" alt="The imported preset under User presets in the printer list" width="520">

4. **Turn the prime tower off** for the print. In the **Process** settings open the **Multimaterial** tab and clear **Prime tower → Enable**.
5. **Slice.** Check the result:
   - the preview shows no tower;
   - the **Flushed** column counts the purges in the chute;
   - in the G-code, every tool change has a `; NO_TOWER_PURGE` block.

   <img src="docs/images/orca-preview-no-tower.png" alt="The dragon sliced with this preset: no prime tower on the plate, 8.4 g flushed in the chute, 453 filament changes" width="640">

The preset changes two settings of the stock U1 printer preset:

| Setting | Stock | This preset | Why |
| --- | --- | --- | --- |
| Machine G-code → **Change filament G-code** | stock | the [no-tower version](change_filament_gcode.gcode) | primes in the chute, as above |
| **Tool change time** | 5 s | 15 s | the extra time a chute prime takes, so print time estimates stay right |

### Already have your own U1 printer preset?

Copy the G-code into it instead of importing:

1. Open [`change_filament_gcode.gcode`](change_filament_gcode.gcode) and copy all of it (the **Copy raw file** button on GitHub).
2. In Snapmaker Orca, edit your printer preset (the pencil icon next to the printer).
3. Open **Machine G-code**, replace all of **Change filament G-code** with the copied text, and save the preset.
4. Optionally, set the printer's **Tool change time** to 15 s, so print time estimates stay right.

## Recommended process settings

Set these in **Process → Multimaterial**, and save them as your own process preset so every print gets them. Turn on **Advanced** at the top of the process settings if a field is hidden.

Change the two fields marked in red:

<img src="docs/images/orca-multimaterial.png" alt="Process, Multimaterial tab: Prime tower Enable cleared and Preheat time set to 60, both marked in red" width="360">

- **Prime tower → Enable:** off. Without this the preset prints like the stock one.
- **Ooze prevention → Preheat time:** 60 s. With the stock 30 s, the next tool often reaches the chute still well below its printing temperature, and the printer waits there. With 60 s it is usually hot on arrival. Keep **Ooze prevention → Enable** on, as the U1 process presets have it.

Keep the stock standby temperature (**Temperature variation**). Raising it instead of the preheat time has not been tested: a hotter parked tool may ooze more.

The purge length per tool change comes from the filament preset: **Filament → Multimaterial → Minimal purge on wipe tower**. The stock value suits most filaments. Raise it if the first lines after a tool change are thin, lower it to save filament.

### On the printer: spaghetti detection

A purge often lands on the bed instead of in the chute. The U1's spaghetti detection takes it for a failed print and pauses the print. Turn the detection off for prints with this preset, and clear the purges from the bed before the next print.

On the printer's touchscreen open **Settings → Print Settings → AI detection** and turn off **Spaghetti detection**. The other AI checks can stay on. The setting can also be changed while a print is running, if a print has already paused.

## Limitations

- **Parked tools can still ooze a little.** A tool that sits for minutes leaves a small string that the chute wipe usually removes. Rarely a tiny speck lands on the print.
- **Each tool change takes longer than a stock one.** The chute prime, cut and wipe add about 15 s per tool change with a 60 s preheat time, and about 25 s with the stock 30 s, measured on two prints of 263 and 410 tool changes. Prints with many tool changes per layer can take longer than with a tower.
- **Only the U1 with stock macros has been tested.** The G-code calls the stock macros `MOVE_TO_DISCARD_FILAMENT_POSITION`, `INNER_CUTOFF_BASE_DISCARD`, `INNER_ROUGHLY_CLEAN_NOZZLE_BASE_DISCARD`, `INNER_DISCARD_FILAMENT_BASE_DISCARD` and `MOVE_TO_XY_IDLE_POSITION_EXTRUDER`. Firmware that renames them will stop the print with "Unknown command".
- **Print by layer, not by object.** With **Print sequence: By object**, the tool returns from the chute only 1.5 mm above the current object, and can hit taller objects printed before it. See the roadmap.
- **Do not skip objects during a print.** The U1 firmware has a bug ([u1-klipper#22](https://github.com/Snapmaker/u1-klipper/issues/22)): after an object is skipped with **Exclude object**, it keeps an XY offset. The next tool change can then move the head somewhere else, and that move may be out of range or may cross the print. Stock tool changes are affected as well.
- **The purge length does not depend on how long a tool was parked.** A tool that waited for minutes gets the same purge as one that waited seconds. Orca's custom G-code has no value for idle time.
- **Pausing a print cools every nozzle.** After a resume, the first change to each tool gets only its usual purge, which may not be enough for a tool that cooled down.
- **The tool-change retraction is restored twice.** In the chute the tool pushes back its tool-change retraction, purges, and retracts the same length again. Orca then pushes them back once more at the start point on the print. That can leave a small blob where the tool starts printing.
- **Use at your own risk.** Watch the first tool changes of your first print.

## Roadmap

Done:

- [x] Prime each tool change in the purge chute when the prime tower is off.
- [x] Wait for the next tool's temperature in the chute, not over the print.
- [x] Return to the print 1.5 mm above the highest printed layer, so a primed nozzle never crosses the part.
- [x] Presets for 0.2, 0.4, 0.6 and 0.8 mm nozzles, with a tool change time measured on real prints.

Planned:

| | What | Status |
| --- | --- | --- |
| 1 | **Safe return for "By object" prints.** Come back from the chute above every printed object, as the stock tool change does, so finished objects are not hit. | to do |
| 2 | **Guard against the skipped-object offset.** Make an absolute XY move right after the tool swap, as [the U1 profile pull request](https://github.com/Snapmaker/snapmaker-profiles/pull/1) does, to work around [u1-klipper#22](https://github.com/Snapmaker/u1-klipper/issues/22). | to do |
| 3 | **Restore the retraction only once.** Tell Orca the new tool is no longer retracted (`e_retracted` and `e_restart_extra`) and retract only 0.5 mm in the chute, so nothing is pushed back on the print. | needs a test print |
| 4 | **A larger minimum purge.** Stock PLA purges 15 mm³ (about 6 mm of filament) per tool change, a prime tower about 45 mm³. Raise the minimum to 10 mm if prints show thin lines after a tool change. | needs test prints |
| 5 | **Check prints in the firmware simulator** [u1-dryrun](https://github.com/DesignMaster-Solutions/u1-dryrun), which reports out-of-range moves and travels that cross the print. | to do |
| 6 | **Keep the purge off the bed.** Find out why some purges miss the chute, so spaghetti detection can stay on. See [spaghetti detection](#on-the-printer-spaghetti-detection). | needs test prints |
| 7 | **Purge by idle time and after a pause.** | waits for [Snapmaker Orca #1107](https://github.com/Snapmaker/OrcaSlicer/pull/1107) or [u1-klipper#21](https://github.com/Snapmaker/u1-klipper/pull/21) |

Test reports and ideas are welcome in [Issues](../../issues).

## Testing

`tests/slice_test.py` slices a two-colour test print with each preset, using the Snapmaker Orca command line, with the prime tower off. It checks that every tool change after the start is primed and that no tower is printed.

```bash
python3 tests/slice_test.py "/Applications/Snapmaker Orca.app/Contents/MacOS/Snapmaker_Orca"
```

The Orca command line does not resolve a user preset's `inherits`, so the test merges each preset into the stock one first, as the app does.

## Related work

Other approaches to multicolour U1 prints without a stock prime tower:

- **abehrman's tool change prime.** A slicer feature that primes in the chute and sizes the prime by how long the tool was parked. It is in open pull requests for [Snapmaker Orca](https://github.com/Snapmaker/OrcaSlicer/pull/1107), [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer/pull/16934) and [the U1 profile](https://github.com/Snapmaker/snapmaker-profiles/pull/1). Until they are merged it needs a custom slicer build.
- **`SMART_TOOLCHANGE_PRIME`.** A printer macro that times each tool's park and primes more after a long park or a pause: [u1-klipper#21](https://github.com/Snapmaker/u1-klipper/pull/21), open. It needs a change to the printer's configuration.
- **A custom pre-extrude macro.** A copy of the stock pre-extrude macro, called from the slicer on every tool change, in the forum thread [Printing without Prime/Purge tower](https://forum.snapmaker.com/t/printing-without-prime-purge-tower-custom-g-code-macro-and-tooling-with-some-data/42945).
- **[Prime Tower Wizard](https://github.com/FwozenTone/prime-tower-wizard).** Keeps a tower, but builds a custom one with separate sections per material, for example PLA prints with PETG supports. It also has a post-processing script that ramps the print speed up after a tool pickup.
- **[OrcaBricks](https://github.com/Xalies/OrcaBricks).** Keeps the tower and turns it into stackable bricks, so its filament is not wasted.

Related tools:

- **[u1-dryrun](https://github.com/DesignMaster-Solutions/u1-dryrun)** runs a G-code file through the U1 firmware and reports out-of-range moves and travels that cross the print.
- **[u1-klipper#22](https://github.com/Snapmaker/u1-klipper/issues/22)** is the firmware bug behind the skipped-object limitation above.

## License

[MIT](LICENSE)
