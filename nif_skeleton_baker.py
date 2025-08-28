#!/usr/bin/env python3

import sys
import json
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from pyffi.formats.nif import NifFormat
from jslot_to_transforms import extract_transforms


def show_fatal_error(title, error):
    msg = f"{error.__class__.__name__}: {error}\n\n{traceback.format_exc()}"
    messagebox.showerror(title, msg)


def apply_transforms_to_nif(transform_map, nif_in_path, nif_out_path):
    from pyffi.formats.nif import NifFormat

    data = NifFormat.Data()
    with open(nif_in_path, "rb") as fp:
        data.read(fp)

    def walk_nodes(root):
        stack = [root]
        while stack:
            n = stack.pop()
            if isinstance(n, NifFormat.NiNode):
                yield n
                stack.extend(n.children)

    lookup = {}
    for rootnode in data.roots:
        for node in walk_nodes(rootnode):
            try:
                nm = node.name.decode("utf-8").strip()
                lookup[nm] = node
            except:
                continue

    for bone_name, values in transform_map.items():
        node = lookup.get(bone_name)
        if not node:
            continue

        if isinstance(values, tuple) and len(values) == 2:
            scale, translation = values
        else:
            scale = values
            translation = None

        node.scale = scale
        if translation:
            x, y, z = translation
            node.translation.x = x
            node.translation.y = y
            node.translation.z = z

    with open(nif_out_path, "wb") as fp:
        data.write(fp)


def main():
    root = tk.Tk()
    root.withdraw()

    messagebox.showinfo("NIF Skeleton Baker", "Select a .jslot and a .nif to bake transforms into a new skeleton file.")

    try:
        jslot_path = filedialog.askopenfilename(
            title="Select .jslot file", filetypes=[("JSlot Files", "*.jslot")]
        )
        if not jslot_path:
            sys.exit()

        nif_in_path = filedialog.askopenfilename(
            title="Select input .nif file", filetypes=[("NIF Files", "*.nif")]
        )
        if not nif_in_path:
            sys.exit()

        nif_out_path = str(Path(nif_in_path).with_name(Path(nif_in_path).stem + "BAKED.nif"))

        with open(jslot_path, "r", encoding="utf-8") as f:
            jslot_data = json.load(f)

        transform_map = extract_transforms(jslot_data)

        apply_transforms_to_nif(transform_map, nif_in_path, nif_out_path)

        messagebox.showinfo("Success", f"Baked .nif written to:\n{nif_out_path}")

    except Exception as e:
        show_fatal_error("Error", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
