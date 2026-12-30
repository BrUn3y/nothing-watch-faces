# Dot Dial Collection

Five 466 × 466 watch faces for Huawei Watch GT 6 Pro, inspired by the dot-matrix typography and restrained red accents of Nothing OS. [Browse the English gallery](https://brun3y.github.io/nothing-watch-faces/)

| Watch face | Layout | Preview | Theme Studio export |
| --- | --- | --- | --- |
| Dot Dial | Daily overview, solar times, activity and health | [Interactive preview](https://brun3y.github.io/nothing-watch-faces/preview/) | [DotDialGT6Pro.hwt](DotDialGT6Pro.hwt) |
| Paper Dot | Off-white time and activity panels with a dark rim | [Cover](faces/paper-dot/cover.png) | [PaperDotGT6Pro.hwt](PaperDotGT6Pro.hwt) |
| Pulse Grid | Stacked time with red minutes, steps and heart rate | [Cover](faces/pulse-grid/cover.png) | [PulseGridGT6Pro.hwt](PulseGridGT6Pro.hwt) |
| Solar Arc | Sunrise, sunset, altitude and pressure | [Cover](faces/solar-arc/cover.png) | [SolarArcGT6Pro.hwt](SolarArcGT6Pro.hwt) |
| Mono Stack | Oversized stacked digits with date and weather | [Cover](faces/mono-stack/cover.png) | [MonoStackGT6Pro.hwt](MonoStackGT6Pro.hwt) |

The HWT files are for local testing with Huawei Health. Theme Studio displayed layer warnings for Developer Alliance review. Installation on a physical watch is pending.

Run `python3 tools/collection.py` to regenerate the four new covers and backgrounds using Pillow and the macOS Menlo font. With the existing `DotDialGT6Pro` project available in Theme Studio's workspace, run `python3 tools/studio_projects.py /path/to/DotDialGT6Pro` to generate editable sibling projects. The script creates new folders and stops if a destination already exists. Open each project in Huawei Theme Studio and use its Export workflow to build an HWT.

## Original Dot Dial

A 466 × 466 px digital watch face inspired by Nothing OS. The main layout keeps the time and seconds in the center, with the date, weather and solar times above it. Steps and distance are the largest readings below the time. A dotted rim displays battery charge, and a short red arc at the bottom follows progress toward the daily step goal. Always-on display (AOD) keeps the time visible with a smaller grey dot matrix.

Open the [interactive preview](preview/index.html) to see **Overview** and switch to the earlier panel layouts. It uses the local time and sample readings with a 10,000-step goal. The **Unread notifications** checkbox shows or hides the sample bell at the top of Overview. Static previews include [Overview](preview/overview.png), [Overview with a sample notification](preview/overview-notification.png), [Activity](preview/normal.png), [Outdoors](preview/outdoors.png), [Recovery](preview/recovery.png) and [always-on display](preview/aod.png).

## Install the exported watch face

Theme Studio exported [DotDialGT6Pro.hwt](DotDialGT6Pro.hwt) for the 466 × 466 Watch GT profile, version 2.1.1. Copy it to the phone paired to your watch and open **Huawei Health → Devices → GT 6 Pro → Watch faces → Mine → Add watch faces**. Huawei requires a certified watch face designer account for local test imports. The package includes the always-on face and the unread-message layer. Sleep duration is shown as a dash in this desktop profile. Theme Studio reported layer warnings for Developer Alliance review. Installation on a physical watch is pending. [Huawei watch face test guide](https://developer.huawei.com/consumer/en/doc/content/watch-face-test-pro-0000001633927113/)

## Assemble in Huawei Theme Studio

Huawei uses Theme Studio to build and export watch faces and DevEco Studio to develop apps. Download Theme Studio for macOS using your HUAWEI ID. In the editor, choose **Watch Face → New → Smart Watch → 466 × 466** and select **Watch series + GT series (2.y.z)**. Use `Dot Dial` as the English export name. [Download](https://developer.huawei.com/consumer/cn/doc/Tools-Library/theme_download-0000001050424897/) · [Huawei tutorial](https://developer.huawei.com/consumer/en/codelab/theme-Watchface/index.html) · [466 × 466 capabilities](https://developer.huawei.com/consumer/en/doc/content/466-capability-0000001881726154/)

### Overview

1. Import `assets/overview/background.png` as **Background → Single Res** at `(0, 0)`. Add `assets/overview/step-goal.png` as a **Steps Ratio** arc at `(0, 0)`, centered at `(233, 233)`, with a centerline radius near 217 px and an arc width of 3 px to cover the painted 2 px stroke. Align a 90° counterclockwise sweep from the lower-left end of the track to the lower-right end. Check its direction at 50% in Preview. The background includes the metric labels and solar icons.
2. Add `assets/overview/battery-rim.png` as a separate **Power Ratio** arc at `(0, 0)`, centered at `(233, 233)`. Use a radius of 216 px and an arc width of about 6 px. Set a clockwise sweep from the lower-left dot, across the top, to the lower-right dot. Allow a small margin beyond the end dots so they are fully covered at 100%. The battery icon at the right end of the rim is part of the background artwork. [Huawei progress arc controls](https://developer.huawei.com/consumer/en/doc/content/production-example-0000001530293740/)
3. Add the time and date **Selected Res** layers below. The positions use the upper-left corner of each PNG. Use only the numbered files required for each data slot.

| Theme Studio value | Resource group under `assets` | X | Y |
| --- | --- | ---: | ---: |
| Hour High | `overview/time/0.png` through `2.png` | 59 | 166 |
| Hour Low | `overview/time/0.png` through `9.png` | 129 | 166 |
| Minute High | `overview/time/0.png` through `5.png` | 218 | 166 |
| Minute Low | `overview/time/0.png` through `9.png` | 288 | 166 |
| Second High | `overview/seconds/0.png` through `5.png` | 366 | 208 |
| Second Low | `overview/seconds/0.png` through `9.png` | 391 | 208 |
| Date High | `overview/day/00.png` through `03.png` | 147 | 68 |
| Date Low | `overview/day/00.png` through `09.png` | 161 | 68 |
| Month | `overview/month/01.png` through `12.png`, January through December | 190 | 68 |

The calendar icon and slash for the `DD/MM` date are part of the background artwork.

4. Add the weather icon at `(266, 68)` using the same **28 Weather Types** sequence described below. Left-align **Temperature with Unit** at X `297` and center it vertically at Y `80`, beside the weather icon. Use size 20, matching the date artwork. Check negative values and three-digit Fahrenheit values for overlap.
5. Add **Sun Rise** and **Sun Set** as separate text layers at X `162` and `278`, each with its text centered vertically at Y `125`. Use the device’s formatted time values.
6. Add the eight text layers below. X and Y indicate the center of the rendered text. Use **Roboto Condensed Regular 26** for Steps and Distance and **Roboto Condensed Regular 20** as the starting point for the other readings. The background artwork contains the heart, flame, and crescent-moon icons for Heart rate, Calories, and Sleep. Check the longest readings in each row. Keep the units supplied by the watch for the user’s selected unit system. Apply the [same AOD layers](#always-on-display) when the screen dims.

| Label | Theme Studio value | X center | Y center | Text area width |
| --- | --- | ---: | ---: | ---: |
| Steps | Steps | 156 | 301 | 138 |
| Distance | Distance Text | 309 | 301 | 138 |
| Heart rate | Heart Rate in `bpm` | 123 | 344 | 98 |
| Calories | Calorie in `kcal` | 233 | 344 | 98 |
| Sleep | Sleep Duration | 343 | 344 | 98 |
| Altitude | Altitude with unit | 146 | 387 | 83 |
| Pressure | Pressure in `hPa` | 233 | 387 | 83 |
| Stress | Stress | 320 | 387 | 83 |

Overview uses regular data layers in one watch face. Select Preview and Export to generate the HWT package. The alternative panel layout below is a separate assembly option.

Theme Studio 11.0.20.310 exposes **Unread Msg → Selected Res → UnreadMsg State** in the GT editor. Place this layer at `(222, 26)`, using a transparent 22 × 22 PNG for **No unread messages** and `preview/notification.png` for **There are unread messages**. Use **Basic Information → Num of Info** to test the two states. This was verified in the editor. Detection on an actual watch still needs testing. [Managing notifications on a Huawei watch](https://consumer.huawei.com/en/support/content/en-us16066732/)

The desktop GT profile in this version offers a static Sleep layer and has no duration value. Use a dash for that reading until you can bind **Sleep Duration** in a compatible Theme Studio profile. [Theme Studio data capabilities](https://developer.huawei.com/consumer/en/doc/content/466-capability-0000001881726154/)

### Panel layout

1. Import `assets/normal/background.png` under **Background → Single Res** at `(0, 0)`. It contains the dial markings, cards and red time separator.
2. Create a **Selected Res** layer for each time and date row below. X and Y refer to the top-left of the PNG. Match files to the slot labels in the editor.
3. Use separate **Text** layers for **Power** and **Steps**. Set both to **Roboto Medium 20**, `#F3F0EA` and left alignment. Align the values with the battery icon and `STEPS` label above the date.
4. Under **Widget → Arc Res** (**Control → Arc image** in Theme Studio Pro), assign `assets/normal/step-goal.png` to **Steps Ratio**. Set the image position to `(0, 0)` and center to `(233, 233)`. Use a centerline radius of roughly 217 px and width of 4 px to cover the painted 3 px ring. Set a clockwise 360° sweep and align the start with the red tick at 12 o'clock. Validate the result with 0%, 50% and 100% goal progress. [Huawei guide to progress arcs](https://developer.huawei.com/consumer/en/doc/content/production-example-0000001530293740/)

| Theme Studio value | Files in `assets/normal` | X | Y |
| --- | --- | ---: | ---: |
| Hour High | `time/0.png` through `time/2.png` | 48 | 153 |
| Hour Low | `time/0.png` through `time/9.png` | 136 | 153 |
| Minute High | `time/0.png` through `time/5.png` | 256 | 153 |
| Minute Low | `time/0.png` through `time/9.png` | 344 | 153 |
| Week | `weekday/00.png` through `weekday/06.png`, Monday through Sunday | 102 | 98 |
| Month | `month/00.png` through `month/11.png`, January through December | 155 | 98 |
| Date High | `day/00.png` through `day/03.png` | 205 | 98 |
| Date Low | `day/00.png` through `day/09.png` | 219 | 98 |
| Power | 57 px wide. Add `%` as the unit if the layer requires it. | 165 | 43 |
| Steps | 70 px wide | 287 | 43 |

### Weather

1. In **Widget**, put the weather layers in a container positioned at `(273, 98)`. Add **Selected Res → 28 Weather Types** at `(0, 0)` inside it. Match the numbered PNGs in `assets/normal/weather/` to the condition labels in Theme Studio. `00-unknown.png` is the unavailable icon.
2. Add a **Text** layer with **Temperature with Unit** at `(29, 0)` inside the same container. Set it to **Roboto Medium 20**, right-aligned, `#F3F0EA` and 62 px wide. This value is available in the 2.4.z capability set. In editor versions that expose **Temperature** and **Temperature Type** separately, use the corresponding two Widget layers as shown in Huawei's tutorial. [Weather layer tutorial](https://developer.huawei.com/consumer/en/codelab/theme-Watchface/index.html) · [Supported value types](https://developer.huawei.com/consumer/en/doc/content/466-capability-0000001881726154/)
3. In **Preview**, check a negative temperature, three-digit Fahrenheit temperatures, the unavailable state, midnight and `100%` battery. For live weather on the watch, turn on **Weather reports** in its device settings in Huawei Health and select °C or °F. [Huawei Weather setup](https://consumer.huawei.com/en/support/content/en-us00737102/)

### Data panels

In Theme Studio Pro, add `assets/normal/panels/mask.png` as the custom mask under **Background**. Create one **Control → Custom options** container at `(93, 281)` with adaptation disabled and size `280 × 104`. Set **Activity** as the default and add **Outdoors** and **Recovery** as options in the same container. For each option, set its `option.png` as the chooser preview and `panels/border.png` as its border. Add the option’s `labels.png` as a **Single image** at `(0, 0)` inside the container. It includes the card and English labels. The preview image includes sample values and belongs only in the chooser. [Huawei guide to custom control options](https://developer.huawei.com/consumer/en/doc/content/gtwatch-diy-pro-0000001633566549/)

The Outdoors labels include a rising sun with an up arrow for **Sunrise** and a setting sun with a down arrow for **Sunset**. The times are separate dynamic readings.

Add each value from the table as a dynamic layer using **Roboto Medium 20**, `#F3F0EA`, left alignment and a 120 px text width. Coordinates are relative to the container. Set the positions in Preview so the values sit beneath their labels. Use the editor's built-in units where available and append the indicated unit only when the value omits it. Keep the reading empty or dashed when the editor provides an invalid-data state.

| Option | Label | Huawei value or control | X | Y |
| --- | --- | --- | ---: | ---: |
| Activity | Heart rate | Heart Rate, in `bpm` | 16 | 21 |
| Activity | Distance | Distance Text, in the device’s distance unit | 154 | 21 |
| Activity | Calories | Calorie, in `kcal` | 16 | 72 |
| Activity | Step goal | Straight line image with Steps Ratio, left to right, using `activity/step-goal-bar.png` | 154 | 82 |
| Outdoors | Altitude | Altitude, in `m` with metric units | 16 | 21 |
| Outdoors | Pressure | Pressure, in `hPa` | 154 | 21 |
| Outdoors | Sunrise | Sun Rise | 16 | 72 |
| Outdoors | Sunset | Sun Set | 154 | 72 |
| Recovery | Sleep | Sleep Duration | 16 | 52 |
| Recovery | Stress | Stress | 154 | 52 |

Use a package capability that supports **Sleep Duration** on the GT series. Huawei lists it in 2.4.z. Check both solar times and the sleep duration format in the editor’s preview. On the watch, the documented picker is **long-press the face → settings → tap the data panel**. If the desktop editor lacks **Custom options**, use Theme Studio Pro for the one-face setup, or export three fixed-panel faces with the same layers. [Data capabilities](https://developer.huawei.com/consumer/en/doc/content/466-capability-0000001881726154/) · [On-watch picker](https://developer.huawei.com/consumer/en/doc/content/gtwatch-diy-pro-0000001633566549/)

### Always-on display

Under **AoD Mode**, import `assets/aod/background.png` at `(0, 0)`. Add the four time **Selected Res** layers using the same number ranges from `assets/aod/time/`. Set Y to `195` and X to `102`, `164`, `248` and `310`, respectively. The background includes the grey separator. Generate the preview in **Normal mode**, review both modes, then select **Export**. Use `DotDialOverview.hwt` for the Overview layout or `DotDial.hwt` for the panel layout. [Exporting a watch face](https://developer.huawei.com/consumer/en/doc/tools-guides/operation-guide-0000001050147123/)

To test the exported `.hwt`, copy it to the phone using a filename with letters and digits only before the extension. Pair the watch and sign in to the AppGallery version of Huawei Health with a HUAWEI ID that has certified watch face designer permission. Open the watch in Huawei Health and select **Watch faces → Mine → Add watch faces**, then choose the file. [Testing on a watch](https://developer.huawei.com/consumer/en/doc/content/watch-face-test-pro-0000001633927113/) · [Designer registration and certification](https://developer.huawei.com/consumer/en/doc/settlement-guidance)

## Editable files

The browser preview lives in `preview/`. The original artwork, digit matrices and weather icons are defined in `tools/render.py`. Run `python3 tools/render.py` to rebuild the PNGs with Python 3, Pillow and the Menlo font included with macOS.
