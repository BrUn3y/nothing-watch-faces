#!/usr/bin/env python3
"""Create editable sibling projects from the existing DotDialGT6Pro Theme Studio project."""

from argparse import ArgumentParser
from datetime import datetime, timezone
import json
from pathlib import Path
from shutil import copytree
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw

from collection import NAMES, SIZE, build_collection, text_sprite

METRICS = {"steps": 4, "distance": 5, "heart": 6, "calories": 7, "altitude": 8,
           "pressure": 9, "stress": 10}
BOX_KEYS = ("x", "y", "width", "height")


def rect(box):
    return dict(zip(BOX_KEYS, box))


def point(xy):
    return dict(zip(("x", "y"), xy))


def union(boxes):
    left = min(box["x"] for box in boxes)
    top = min(box["y"] for box in boxes)
    right = max(box["x"] + box["width"] for box in boxes)
    bottom = max(box["y"] + box["height"] for box in boxes)
    return rect((left, top, right - left, bottom - top))


def position(layer, xy):
    layer["properties"]["resPosition"] = point(xy)


def text(layer, field, align="center"):
    x, y, width, height, size, color = field
    layer["properties"].update(rect=rect((x, y, width, height)), textSize=str(size),
                               textColor="#FF" + color[1:], alignType=align)


def reindex(items):
    for index, item in enumerate(items, 1):
        item["index"] = index
        if "index" in item["properties"]:
            item["properties"]["index"] = str(index)


def encode(value):
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return ",".join(map(str, value))
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def build_config(elements, destination):
    output = ET.Element("watchface")
    kinds = {0: "text", 1: "single_res", 2: "selected_res", 7: "arc_res"}
    names = {
        "ambientMode": "ambient_mode", "valueType": "value_type", "resPosition": "res_position",
        "textColor": "text_color", "fontType": "text_font", "textSize": "text_size",
        "alignType": "text_align", "resNameSecondary": "res_secondary", "radius": "radius",
        "lineWidth": "line_width", "version": "version", "centerPoint": "center_point",
        "startAngle": "start_angle", "endAngle": "end_angle", "capType": "line_cap",
    }

    def add_layers(parent, layers):
        for layer in layers:
            kind = layer["drawType"]
            attrs = {"index": str(layer["index"]), "draw_type": kinds[kind]}
            for key, value in layer["properties"].items():
                if key in names and (value != "" or key == "resNameSecondary"):
                    attrs[names[key]] = encode(value)
                elif key == "rect":
                    attrs["text_rect" if kind == 0 else "rect"] = encode(value)
                elif key == "resName":
                    attrs["res_primary" if kind == 7 else "res_name"] = encode(value)
            ET.SubElement(parent, "layer", attrs)

    for element in elements:
        attrs = {"label": element["label_en"].lower(), "is_support_option": "false", "res_preview": ""}
        node = ET.SubElement(output, "element", attrs)
        if "layers" in element:
            add_layers(node, element["layers"])
        for widget in element.get("containers", []):
            attrs = {"index": str(widget["index"]), "data_type": widget["dataType"], "res_preview": "",
                     "rect": encode(widget["properties"]["rect"]), "is_support_option": "false"}
            add_layers(ET.SubElement(node, "container", attrs), widget["layers"])
    ET.indent(output)
    ET.ElementTree(output).write(destination, encoding="utf-8", xml_declaration=True)


def write_previews(output, face):
    cover = Image.open(Path(__file__).resolve().parents[1] / "faces" / face.slug / "cover.png")
    mask = Image.new("L", cover.size)
    ImageDraw.Draw(mask).ellipse((0, 0, SIZE - 1, SIZE - 1), fill=255)
    cover.putalpha(mask)
    res_path = output / "watchface/res"
    cover.save(res_path / "A100_000.png", optimize=True)
    small = cover.resize((250, 250), Image.Resampling.LANCZOS)
    small.save(res_path / "A100_001.png", optimize=True)
    for filename, side in (("cover.jpg", 960), ("icon_small.jpg", 390), ("res.png", 250)):
        image = Image.new("RGB", cover.size, "white")
        image.paste(cover, mask=mask)
        image = image.resize((side, side), Image.Resampling.LANCZOS)
        image.save(output / "preview" / filename, quality=90, optimize=True)


def build_project(template, face):
    title, description = NAMES[face.slug]
    output = template.with_name(title)
    if output.exists():
        raise FileExistsError(output)
    copytree(template, output, ignore=lambda _, names: [n for n in names if n == ".DS_Store"])
    face.write()
    write_previews(output, face)
    resources = output / "watchface/res"
    model_path = output / ".design/model.json"
    model = json.loads(model_path.read_text().replace(f"/{template.name}/", f"/{title}/"))
    sections = {element["label_en"]: element for element in model["elements"]}
    base = sections["Background"]["layers"]
    png = "overview_bg_1.png"
    face.art.image().save(resources / png, optimize=True)
    position(base[0], (0, 0))
    (resources / "overview_bg_2.png").unlink()
    base.pop(1)
    reindex(base)

    clock = sections["Time"]["layers"]
    for layer, xy in zip(clock[:4], face.clock_positions):
        position(layer, xy)
    for number, sprite in enumerate(face.clock_sprites[0]):
        sprite.save(resources / f"clock_{number:02d}.png", optimize=True)
    if face.clock_sprites[0] != face.clock_sprites[1]:
        for number, sprite in enumerate(face.clock_sprites[1]):
            name = f"minute_{number:02d}.png"
            sprite.save(resources / name, optimize=True)
        for layer in clock[2:4]:
            properties = layer["properties"]
            for key in ("resName", "resNameOriginal"):
                properties[key] = [name.replace("clock_", "minute_") for name in properties[key]]
                properties["$path"][key] = [
                    url.replace("/clock_", "/minute_") for url in properties["$path"][key]
                ]
    del clock[4:6]
    reindex(clock)

    date = sections["Date"]["layers"]
    for layer, xy in zip(date, face.date_positions):
        position(layer, xy)
    for number in range(10):
        text_sprite(str(number), 13, 24, 19, face.header_ink).save(resources / f"date_{number:02d}.png")
    for number in range(1, 13):
        text_sprite(f"{number:02d}", 28, 24, 19, face.header_ink).save(resources / f"month_{number:02d}.png")

    widgets = {widget["index"]: widget for widget in sections["Widget"]["containers"]}
    weather = widgets[1]["layers"]
    x, y = face.weather_xy
    position(weather[0], (x, y))
    text(weather[1], (x + 26, y - 1, 35, 26, 20, face.header_ink), "right")
    position(weather[2], (x + 63, y))
    for number, sprite in enumerate(face.weather_sprites):
        sprite.save(resources / f"weather_{number:02d}.png", optimize=True)
    for unit in ("C", "F"):
        text_sprite("°" + unit, 29, 24, 18, face.header_ink, "lm").save(resources / f"unit_{unit.lower()}.png")
    position(widgets[2]["layers"][0], face.notification_xy)
    face.bell.save(resources / "notification_pending.png")
    face.battery.save(resources / "battery-rim.png", optimize=True)

    keep = [1, 2, 13]
    if "rise" in face.fields:
        text(widgets[3]["layers"][0], face.fields["rise"])
        text(widgets[3]["layers"][1], face.fields["set"])
        keep.append(3)
    for name, index in METRICS.items():
        if name in face.fields:
            layers = widgets[index]["layers"]
            text(layers[0], face.fields[name])
            del layers[1:]  # The units appear as captions on these dials.
            keep.append(index)
    active = [widgets[index] for index in sorted(keep)]
    for widget in active:
        boxes = []
        for layer in widget["layers"]:
            props = layer["properties"]
            if "resPosition" in props:
                file = props["resName"][0] if isinstance(props["resName"], list) else props["resName"]
                with Image.open(resources / file) as sprite:
                    boxes.append({**props["resPosition"], "width": sprite.width, "height": sprite.height})
            elif layer["drawType"] == 0:
                boxes.append(props["rect"])
            elif layer["drawType"] == 7:
                boxes.append(rect((0, 0, SIZE, SIZE)))
        widget["properties"]["rect"] = union(boxes)
    sections["Widget"]["containers"] = active
    reindex(active)

    short_title = face.slug.split("-")[0].title()
    model["description"].update(title=title, titleCN=short_title, briefInfo=json.dumps({"en_US": description}))
    model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")
    info_path = output / ".design/.projectInfo"
    info = json.loads(info_path.read_text())
    info.update(watchFaceName=title, updatetime=datetime.now(timezone.utc).isoformat())
    info_path.write_text(json.dumps(info), encoding="utf-8")
    for path in (output / "description.xml", output / "watchface/watch_face_info.xml"):
        root = ET.parse(path)
        for tag, value in (("title", title), ("title-cn", short_title),
                           ("briefinfo", model["description"]["briefInfo"])):
            root.find(tag).text = value
        root.write(path, encoding="utf-8", xml_declaration=True)
    build_config(model["elements"], output / "watchface/watch_face_config.xml")
    print(output)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("template", type=Path, help="Location of the original Theme Studio project folder")
    args = parser.parse_args()
    for design in build_collection():
        build_project(args.template, design)
