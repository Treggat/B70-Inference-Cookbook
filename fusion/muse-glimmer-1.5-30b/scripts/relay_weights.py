"""Rearranges the published Glimmer weights for Xenithium; the numbers stay the same.
compressed-tensors pack-quantized int4 (symmetric, group 128) -> the GPTQ layout Xenithium's muse_glimmer reads.
The codes stay as they are (unsigned, zero at 8): weight_packed [n][k/8] is transposed to qweight [k/8][n], weight_scale
bf16 [n][k/128] to scales f16 [k/128][n] (refused unless exact), qzeros [k/128][n/8] = 0x77777777 (GPTQ stores zero - 1).
python3 scripts/relay_weights.py SRC DST      writes DST, reads it back and compares every tensor with SRC. Needs numpy and about 23 GB free.
"""
import json, mmap, os, shutil, struct, sys
import numpy as np

src, dst = sys.argv[1:3]
SIZE = {"BF16": 2, "F16": 2, "I32": 4, "I64": 8}


class St:
    def __init__(self, path):
        self.f = open(path, "rb")
        n = struct.unpack("<Q", self.f.read(8))[0]
        self.h = json.loads(self.f.read(n))
        self.h.pop("__metadata__", None)
        self.base = 8 + n

    def raw(self, k):
        a, b = self.h[k]["data_offsets"]
        self.f.seek(self.base + a)
        d = self.f.read(b - a)
        assert len(d) == b - a, k
        return d


def bf16_to_f16(raw, name):
    u = np.frombuffer(raw, "<u2")
    f32 = (u.astype(np.uint32) << 16).view(np.float32)
    h = f32.astype(np.float16)
    assert np.isfinite(f32).all() and (h.astype(np.float32) == f32).all(), f"{name}: a scale is not exact in fp16"
    return h


cfg = json.load(open(f"{src}/config.json"))
q = cfg["quantization_config"]
w = q["config_groups"]["group_0"]["weights"]
assert q["format"] == "pack-quantized" and len(q["config_groups"]) == 1
assert w["num_bits"] == 4 and w["group_size"] == 128 and w["symmetric"] and w["strategy"] == "group", w
shards = [St(f"{src}/{f}") for f in sorted(set(json.load(open(f"{src}/model.safetensors.index.json"))["weight_map"].values()))]
where = {k: s for s in shards for k in s.h}
assert len(where) == sum(len(s.h) for s in shards)

plan, off = [], 0  # (out name, dtype, shape, kind, source name)
def add(name, dtype, shape, kind, source):
    global off
    size = SIZE[dtype] * int(np.prod(shape))
    plan.append((name, dtype, shape, kind, source, off, size))
    off += size

quantized = 0
for k in sorted(where):
    t = where[k].h[k]
    if k.endswith(".weight_shape") or k.endswith(".weight_scale"):
        continue
    if k.endswith(".weight_packed"):
        m = k[: -len(".weight_packed")]
        n, k8 = t["shape"]
        assert k8 % 16 == 0 and n % 8 == 0, k
        assert list(np.frombuffer(where[m + ".weight_shape"].raw(m + ".weight_shape"), "<i8")) == [n, k8 * 8], k
        assert where[m + ".weight_scale"].h[m + ".weight_scale"]["shape"] == [n, k8 // 16], k
        add(m + ".qweight", "I32", [k8, n], "codes", k)
        add(m + ".scales", "F16", [k8 // 16, n], "scales", m + ".weight_scale")
        add(m + ".qzeros", "I32", [k8 // 16, n // 8], "zeros", None)
        quantized += 1
    else:
        add(k, t["dtype"], t["shape"], "copy", k)
print(f"{len(where)} tensors in, {len(plan)} out, {quantized} int4 matrices, {off/1e9:.2f} GB", flush=True)
assert quantized == 52 * 8, quantized


def make(kind, source, shape):
    if kind == "zeros":
        return np.full(shape, 0x77777777, "<i4").tobytes()
    raw = where[source].raw(source)
    if kind == "copy":
        return raw
    if kind == "codes":
        return np.ascontiguousarray(np.frombuffer(raw, "<i4").reshape(shape[1], shape[0]).T).tobytes()
    return np.ascontiguousarray(bf16_to_f16(raw, source).reshape(shape[1], shape[0]).T).astype("<f2").tobytes()


os.makedirs(dst, exist_ok=True)
head = {"__metadata__": {"format": "pt"}}
for name, dtype, shape, _, _, o, size in plan:
    head[name] = {"dtype": dtype, "shape": shape, "data_offsets": [o, o + size]}
hb = json.dumps(head, separators=(",", ":")).encode()
hb += b" " * (-(8 + len(hb)) % 64)
out = f"{dst}/model.safetensors"
with open(out + ".part", "wb") as f:
    f.write(struct.pack("<Q", len(hb)) + hb)
    for name, dtype, shape, kind, source, o, size in plan:
        d = make(kind, source, shape)
        assert len(d) == size, name
        f.write(d)
    f.flush()
    os.fsync(f.fileno())
print("written, reading it back", flush=True)

# independent check: from DST back to SRC's own layout, byte for byte
back, codes8 = St(out + ".part"), 0
for name, dtype, shape, kind, source, o, size in plan:
    d = back.raw(name)
    if kind == "copy":
        ok = d == where[source].raw(source)
    elif kind == "codes":
        a = np.frombuffer(d, "<i4").reshape(shape).T
        ok = a.tobytes() == where[source].raw(source)
    elif kind == "scales":
        a = np.frombuffer(d, "<f2").reshape(shape).T.astype(np.float32)
        ok = ((np.ascontiguousarray(a).view(np.uint32) >> 16).astype("<u2")).tobytes() == where[source].raw(source)
    else:
        ok = (np.frombuffer(d, "<u4") == 0x77777777).all()
    assert ok, f"{name}: differs from the source"
assert os.path.getsize(out + ".part") == back.base + off
os.replace(out + ".part", out)
json.dump({"metadata": {"total_size": off}, "weight_map": {p[0]: "model.safetensors" for p in plan}}, open(f"{dst}/model.safetensors.index.json", "w"))
cfg["quantization_config"] = {"quant_method": "gptq", "format": "gptq", "checkpoint_format": "gptq", "bits": 4, "group_size": 128, "sym": True,
                              "desc_act": False, "lm_head": False, "pack_dtype": "int32"}
json.dump(cfg, open(f"{dst}/config.json", "w"), indent=1)
for f in os.listdir(src):
    if not f.endswith(".safetensors") and f not in ("config.json", "model.safetensors.index.json", ".gitattributes", "recipe.yaml") and not f.endswith(".part"):
        shutil.copy2(f"{src}/{f}", dst)
open(f"{dst}/CONVERTED.txt", "w").write("diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4 @ 839757e57e5904cc076294346d61993b6ad1d006, rearranged by relay_weights.py (same codes and scales)\n")
print("VERIFIED OK: every tensor equals the source", flush=True)
