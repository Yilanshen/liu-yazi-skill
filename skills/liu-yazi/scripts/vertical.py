"""Read right-to-left Chinese vertical pages with a local RapidOCR recognition model."""
from importlib.util import find_spec
import io
import os
from pathlib import Path
import re
import shutil
import subprocess


def read_vertical(source, first, last, layout):
    try:
        import numpy as np
        import onnxruntime as rt
        from PIL import Image
    except ImportError as e:
        raise ValueError("竖排识别需要 numpy、onnxruntime 和 Pillow。") from e
    spec = find_spec("rapidocr")
    if not spec or not spec.origin:
        raise ValueError("缺本地 rapidocr 包，需自带 PP-OCRv6_rec_small.onnx。")
    model = Path(spec.origin).parent / "models" / "PP-OCRv6_rec_small.onnx"
    if not model.is_file() or not all(shutil.which(cmd) for cmd in ("pdfinfo","pdftoppm")):
        raise ValueError("请确认本地有 Poppler 和 RapidOCR 的 PP-OCRv6_rec_small.onnx。")
    info = subprocess.check_output(["pdfinfo", str(source)], env=dict(os.environ, LC_ALL="C"))
    count = re.search(rb"(?m)^Pages:\s+(\d+)", info)
    if not count:
        raise ValueError("无法确定 PDF 页数。")
    total = int(count[1])
    end = last or total
    if not (1 <= first <= end <= total):
        raise ValueError("范围超出实际页数。")
    options = rt.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    session = rt.InferenceSession(str(model), sess_options=options, providers=["CPUExecutionProvider"])
    name = session.get_inputs()[0].name
    keys = [""] + session.get_modelmeta().custom_metadata_map["character"].split("\n") + [" "]

    def recognize(line):
        block = np.pad(np.rot90(line), ((2, 2), (5, 5)), constant_values=255)
        h, w = block.shape
        view = Image.fromarray(block).resize((min(6000, max(32, round(w * 48 / h))), 48))
        tensor = np.asarray(view, dtype=np.float32) / 127.5 - 1
        seq = session.run(None, {name:np.tile(tensor, (1, 3, 1, 1))})[0][0]
        best = np.argmax(seq, axis=1)
        chosen = (best > 0) & (np.diff(best, prepend=-1) != 0)
        return "".join(keys[j] for j in best[chosen])

    if layout == "sparse":
        scale, top, bottom, left, right, width, minimum = 1840, 114, 1715, .08, .945, 114, 40
    else:
        scale, top, bottom, left, right, width, minimum = 2050, 260, 1770, .12, .88, 72, 13

    def columns(img):
        # Projection finds the gaps, then splits any joined columns at a nearby minimum.
        h, w = img.shape
        core = img[round(top*h/scale):round(bottom*h/scale), int(w*left):int(w*right)]
        ink = (core < 142).sum(axis=0)
        points = np.flatnonzero(ink > max(4, ink.max()*.018))
        if not len(points):
            return
        for run in reversed(np.split(points, np.flatnonzero(np.diff(points)>5)+1)):
            a, b = int(run[0]), int(run[-1])+1
            if b-a < minimum:
                continue
            n = max(1, round((b-a+5)/width))
            cuts = [a]
            for k in range(1, n):
                mid, r = a + int((b-a)*k/n), round(width*.26)
                cost = ink[mid-r:mid+r] + np.abs(np.arange(-r, r))*2
                cuts.append(mid - r + int(np.argmin(cost)))
            cuts.append(b)
            for x1, x2 in reversed(list(zip(cuts, cuts[1:]))):
                if x2-x1 < minimum:
                    continue
                line = core[:, x1:x2]
                y = np.flatnonzero((line < 159).sum(axis=1)>2)
                if len(y) and y[-1]-y[0] >= 15:
                    yield recognize(line[max(0, y[0]-2):y[-1]+3, :])

    data = []
    for i in range(first, end+1):
        raw = subprocess.check_output(["pdftoppm", "-gray", "-scale-to", str(scale), "-singlefile",
                                       "-f", str(i), "-l", str(i), str(source)])
        with Image.open(io.BytesIO(raw)) as img:
            content = "\n".join(columns(np.asarray(img)))
        data.append(dict(page=i, text=content, source="竖排识别 " + layout))
    return total, data
