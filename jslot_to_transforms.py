

import json

def extract_transforms(jslot_data):
    from collections import defaultdict

    scale_map = defaultdict(set) 
    translation_map = {}
    translation_flags = set()

    for entry in jslot_data.get("transforms", []):
        node_name = entry.get("node")
        if not node_name:
            continue

        for keyset in entry.get("keys", []):
            for val in keyset.get("values", []):
                key = val.get("key")
                idx = val.get("index")
                data = val.get("data")

                if key == 30 and idx == 0:
                   
                    scale_map[node_name].add(round(data, 6))

                elif key == 31 and idx in (0, 1, 2):
                    if node_name not in translation_map:
                        translation_map[node_name] = [0.0, 0.0, 0.0]
                    translation_map[node_name][idx] = data
                    translation_flags.add(node_name)

    result = {}
    for node in set(scale_map) | set(translation_map):
        scale_values = scale_map.get(node, [])
        scale = 1.0
        for s in scale_values:
            scale *= s

        if node in ("NPC L Hand [LHnd]", "NPC R Hand [RHnd]"):
            scale *= 0.875

        translation = translation_map.get(node) if node in translation_flags else None
        result[node] = (scale, translation)

    return result


if __name__ == "__main__":
    import sys
    from pathlib import Path

    if len(sys.argv) != 2:
        print("Usage: python jslot_to_transforms.py file.jslot")
        sys.exit(1)

    jslot_path = Path(sys.argv[1])
    with jslot_path.open("r", encoding="utf-8") as f:
        jslot_data = json.load(f)

    transforms = extract_transforms(jslot_data)

    for node, (scale, translation) in sorted(transforms.items()):
        if translation:
            x, y, z = translation
            print(f"{node}: scale={scale:.6f}, translation=({x:.6f}, {y:.6f}, {z:.6f})")
        else:
            print(f"{node}: scale={scale:.6f}")
