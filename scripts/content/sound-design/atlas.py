"""Build a private, offline SFX atlas from a converted Gothic II base."""

import argparse
import csv
import hashlib
import io
import json
import re
import wave
from collections import Counter
from pathlib import Path


# Npc::emitSoundGround uses MaterialGroupNames from game/rpgvocabulary.h.
# The stock SAND presets are not called SNOW, even when both refer to soft ground.
GROUND = ("UNDEF", "METAL", "STONE", "WOOD", "EARTH", "WATER", "SNOW")

# Some character vocals are in SOUNDS.VDF or have no matching file at all.
VOCALS = {
    "FOUNDRIDDLER", "FOUNDRIDDLERSBOOK", "DEMENTHOR_TALK", "FIG_DUMMYDIE",
    "FIG_DUMMYWOUND", "MFX_GHOSTVOICE", "MFX_FIRESPELL_HUMANBURN", "DROWN",
    "D_BREATH", "HUMAN_SNOREIN", "HUMAN_SNOREOUT", "AMBIENTSCREAM_1",
    "AMBIENTSCREAM_2", "AMBIENTSCREAM_03_DARK", "MURMUR",
}
CATEGORIES = {
    "creature": """ALG AST BAB BCR BLO CRW DEM DRC DRG DSN FGO FSB FWA GB GOB GOL GSC HAR
        IGO KLR LUR MEA MOL OCB ORC QUE RAT RAZ SCA SHA SHP SKE SLE SNA SWA SWD SWG SWR
        TRO WAR WOL WSP ZOM ZOMBIE M DOG1 DOG2 AMBIENTCRAWLERSCREAM""",
    "habitat": """AMBIENTTONE CAVE DEEPAMBIENT DROPSINCAVE ENV FLIES HOWLING INSECTS
        INSECTSFROGS MYSTERIOUSAMBIENCE MYSTERY OCEAN OLDWORLD OW OWLS RAVENS RUMBLE
        SLEEPERCAVE UNDERWATERAMBIENCE WATEROUTLET1 WOOD BIRD EAGLE MINEAMBIENCE RAIN
        RIVER WIND DOG""",
    "movement": """BREATHBUBBLES DIVE DIVEWAVES FALLINTOWATER LADDER RUN SNEAK SS SWIM
        SWIM2DIVE SWIM2HANG SWIMBACK SWIMWAVES TURN WALK""",
    "combat": """BOW BOWRELOAD BOWSHOOT CROSSBOWRELOAD CROSSBOWSHOOT D DRAWSOUND FIG
        FISTATTACK READYBOW SWORD UNDRAWSOUND WHOOSH""",
    "magic": "FB MFX OPEN SFX SPELL SPIT TELEPORTSTATIONSOUND TMAG MAGIC",
    "mechanism": """CHEST DOOR GATE GRAVE LASTDOOREVENT LEVER PICKLOCK PILLAR ROPEWAY
        SPEAR STOMPER STONE STONEMILL TOUCHPLATE TURNSTONE VOB VWHEEL""",
    "craft": """BBQ BELLOWS BOILING CAMPFIRE CAMPFIRE1 CAMPFIRE2 CARVE CAULDRON COULDRON
        FIRE FORGE HAMMER HERB MOB PAN PICKORE PSILAB TORCH TREEDOWN TREEFALLING""",
    "foley": """AIRBAG BACKPACK BED BOOK CHAIR DRINKBOTTLE EAT GELDBEUTEL HUMAN MAP ORE
        PIPE PISS RELEASECORK SCRATCH SCROLL SCROLLROLL SMOKE SPECIAL WASH WASHSELF01
        WASHSELF02 WELL""",
    "instrument": "INST HARP LUTE PERCUSSION",
    "interface": """ASK BACK CHAPTER HELP INV LEVELUP LOGENTRY MENU NEWGAME PROFILE
        THRILLJINGLE TRADE""",
    "other": "BLA23 TEST1 TEST2 ROHR",
}
CATEGORY = {word: key for key, words in CATEGORIES.items() for word in words.split()}


def category(name):
    if name.startswith("CS_"):
        return "combat" if name.startswith(("CS_IH", "CS_IA", "CS_MAM")) else "scene"
    prefix = name.split("_")[0].split(".")[0]
    return CATEGORY.get(prefix, CATEGORY.get(re.sub(r"[0-9]+[BCM]?$", "", prefix), "other"))


def event(name):
    return re.sub(r"_A[1-9][0-9]?$", "", name.upper())


def excluded(name):
    return name.startswith("SVM_") or event(name) in VOCALS or name == "GAMESTART"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def definition(base, name):
    path, = (base / "definitions").glob(f"*/{name}.json")
    data = read(path)
    expected = {"sfx": "gothic-sfx-definitions", "visual-effects": "gothic-visual-effects"}
    if data["version"] != 1 or data["format"] != expected[name]:
        raise ValueError(f"Unsupported definitions in {path}")
    return data


def visit(objects):
    for obj in objects:
        yield obj
        yield from visit(obj.get("children", []))


def references(base):
    for path in sorted((base / "content/worlds").glob("*/vobs.json")):
        for obj in visit(read(path)["vobs"]):
            if obj.get("type") not in {"zCVobSound", "zCVobSoundDaytime"}:
                continue
            for key in ("sound_name", "sound_name2"):
                if not obj.get(key):
                    continue
                yield dict(request=obj[key], source="world", world=path.parent.name,
                           object_id=obj["object_id"], position_cm=obj["position"],
                           radius_cm=obj["radius"], mode=obj["mode"],
                           active=obj["initially_playing"], delay_s=obj["random_delay"],
                           variation_s=obj["random_delay_var"], start=obj.get("start_time", 0),
                           end=obj.get("end_time", 24), outside=key == "sound_name2")

    # Count compiled animations once, without their parallel MDS representation.
    for path in sorted((base / "content/models").glob("*.MSB.json")):
        for anim in read(path)["data"]["animations"]:
            for key in ("sfx", "sfx_ground"):
                for cue in anim[key]:
                    yield dict(request=cue["name"], source=key, model=path.stem[:-4],
                               animation=anim["name"], frame=cue["frame"], range_cm=cue["range"])

    visual = definition(base, "visual-effects")
    for key in ("effects", "keys"):
        for fx in visual[key]:
            if fx["sfx_id"]:
                yield dict(request=fx["sfx_id"], source=key, effect=fx["name"])


def recordings(root, audio, omit):
    files = {}
    seen = {}
    pause = audio["sounds"]["NOSOUND.WAV"]["payload"]
    for name, info in sorted(audio["sounds"].items()):
        if info["class"] != "sound" or name.startswith("SVM_") or name in omit:
            continue
        digest = info["payload"]
        if digest not in seen:
            payload = audio["payloads"][digest]
            path = (root / payload["file"]).resolve()
            if not path.is_relative_to(root):
                raise ValueError(f"Unexpected audio path for {name}")
            data = path.read_bytes()
            if len(data) != payload["size"] or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Invalid audio payload for {name}")
            with wave.open(io.BytesIO(data)) as wav:
                seen[digest] = dict(sha256=digest, ms=round(1000 * wav.getnframes() / wav.getframerate()),
                                    hz=wav.getframerate(), channels=wav.getnchannels(),
                                    bits=wav.getsampwidth() * 8, uri=path.as_uri(), pause=digest == pause)
        files[name] = dict(file=name, **seen[digest])
    return files


def build(base):
    root = base / "content/audio"
    audio = read(root / "audio.json")
    if audio["format"] != "gothic-audio" or audio["version"] != 1:
        raise ValueError("Unsupported base audio index")
    raw = definition(base, "sfx")["presets"]
    omit = {p["file"].upper() for p in raw if excluded(p["name"])} - {"NOSOUND.WAV"}
    files = recordings(root, audio, omit)
    presets = {}
    for p in raw:
        name, file = p["name"], p["file"].rstrip().upper()
        if excluded(name) or audio["sounds"].get(file, {}).get("class") == "speech":
            continue
        if name in presets or file in omit or file.startswith("SVM_"):
            raise ValueError(f"Ambiguous SFX preset {name}")
        presets[name] = {**p, "file": file}

    # SoundFx::loadVariants stops at the first missing numbered file. The base
    # sample may be missing while _A1 still plays. Keep every slot for repair.
    variants = []
    uses = {}
    for name in sorted({event(k) for k in presets}):
        gap = False
        for slot in range(100):
            key = name if not slot else f"{name}_A{slot}"
            if key not in presets:
                if slot:
                    gap = True
                continue
            p = presets[key]
            file = p["file"]
            if file not in files:
                state = "missing"
            elif files[file]["pause"]:
                state = "pause"
            elif p["vol"] == 0:
                state = "muted"
            else:
                state = "sample"
            variants.append(dict(event=name, category=category(name), slot=slot, **p,
                                 state=state, after_gap=gap))
            uses.setdefault(file, set()).add(category(name))
            if slot and state == "missing":
                gap = True
    if len(variants) != len(presets):
        raise ValueError("Unmapped SFX variants")

    sources = []
    for ref in references(base):
        request = ref["request"].upper()
        if excluded(request) or audio["sounds"].get(request, {}).get("class") == "speech":
            continue
        if ref["source"] == "sfx_ground":
            # The engine supplies the surface at runtime. Keep a single trigger.
            targets = [f"{request}_{material}" for material in GROUND]
            unresolved = [key for key in targets if key not in presets]
        else:
            targets = [event(request)]
            unresolved = [] if request in presets else [request]
        sources.append(dict(**ref, events=targets, category=category(request), unresolved=unresolved))
    return dict(base=read(base / "base.json")["fingerprint"], variants=variants,
                files=[dict(**v, bound=k in uses, categories=sorted(uses.get(k, {category(k)})))
                       for k, v in files.items()],
                sources=sources, skipped_presets=len(raw) - len(presets),
                skipped_files=sum(f["class"] == "sound" for f in audio["sounds"].values()) - len(files))


def write_atlas(atlas, out):
    out.mkdir(parents=True, exist_ok=True)
    for name in ("variants", "files", "sources"):
        rows = atlas[name]
        fields = list(dict.fromkeys(k for row in rows for k in row if k != "uri"))
        with (out / f"{name}.tsv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fields, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: json.dumps(v) if isinstance(v, list) else v
                                 for k, v in row.items() if k != "uri"})
    template = Path(__file__).with_name("atlas.html").read_text(encoding="utf-8")
    data = json.dumps(atlas, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (out / "index.html").write_text(template.replace("/*ATLAS*/", data), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="Converted Gothic II base containing base.json")
    parser.add_argument("out", type=Path, help="Private atlas directory outside Git")
    args = parser.parse_args()
    result = build(args.base.expanduser().resolve())
    write_atlas(result, args.out.expanduser())
    print(len({v["event"] for v in result["variants"]}), "events")
    print(len({f["sha256"] for f in result["files"] if not f["pause"]}), "unique non-pause files")
    print(Counter(v["state"] for v in result["variants"]))
    print(Counter(s["source"] for s in result["sources"]))
