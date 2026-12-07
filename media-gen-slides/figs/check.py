"""Recompute and assert every number the deck puts on a slide.

    python3 figs/check.py

The deck quotes footprints that come from published model cards, which this
script cannot re-derive.  What it *can* do — and does — is check every number
that is arithmetic on top of those: the weights-versus-requirement gaps, the
quantisation halving, the streaming percentage, the power sums, and that every
model is filed under a tier its card actually belongs to.

If one of those fails, a slide is wrong and the deck must not be shown.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import scaling as sc

FAILED = []


def check(label, got, want, tol=1e-9):
    ok = abs(got - want) <= tol
    print("%-58s %10.4g  %s" % (label, got, "ok" if ok else "WANT %.4g" % want))
    if not ok:
        FAILED.append(label)


def claim(label, ok, detail=""):
    print("%-58s %s %s" % (label, "ok" if ok else "FAIL", detail))
    if not ok:
        FAILED.append(label)


def main():
    print("== the rule ==")
    check("bytes per weight: FP32", sc.PRECISION[0][1], 4.0)
    check("bytes per weight: BF16", sc.PRECISION[1][1], 2.0)
    check("bytes per weight: FP8", sc.PRECISION[2][1], 1.0)
    check("bytes per weight: NF4", sc.PRECISION[3][1], 0.5)

    print("\n== the same model at four precisions ==")
    for name, b, _ in sc.PRECISION:
        check("14B at %s" % name, sc.weights_gb(sc.EXAMPLE_PARAMS_B, b),
              sc.EXAMPLE_PARAMS_B * b)

    print("\n== weights are a floor ==")
    want = {"Wan 2.1 T2V 1.3B": 2.6, "HunyuanVideo 13B": 26.0,
            "MiniMax H3": 66.0}
    for m in sc.FLOOR:
        check("%s: weights at BF16" % m["name"], m["weights"], want[m["name"]])
    gaps = {m["name"]: (m["need"][0] - m["weights"], m["need"][1] - m["weights"])
            for m in sc.FLOOR}
    check("Wan 1.3B gap (low)", gaps["Wan 2.1 T2V 1.3B"][0], 5.59)
    check("HunyuanVideo gap (low)", gaps["HunyuanVideo 13B"][0], 34.0)
    check("HunyuanVideo gap (high)", gaps["HunyuanVideo 13B"][1], 54.0)
    check("MiniMax H3 gap", gaps["MiniMax H3"][1], 42.0)

    print("\n== what a budget buys ==")
    check("1 GB at 2 bytes (billions of parameters)", sc.params_fit(1, 2), 0.5)
    check("1 GB at 0.5 bytes (billions)", sc.params_fit(1, 0.5), 2.0)
    check("8 GB at 2 bytes (billions)", sc.params_fit(8, 2), 4.0)
    check("8 GB at 1 byte (billions)", sc.params_fit(8, 1), 8.0)
    check("8 GB at 0.5 bytes (billions)", sc.params_fit(8, 0.5), 16.0)
    check("24 GB at 2 bytes (billions)", sc.params_fit(24, 2), 12.0)
    check("48 GB at 2 bytes (billions)", sc.params_fit(48, 2), 24.0)
    check("a five-second clip at 24 fps (frames)", sc.CLIP["frames"], 120)
    claim("HunyuanVideo: the model is under half the bill",
          sc.MODEL_BY_NAME["HunyuanVideo 13B, 720p"]["low"] > 26.0
          and 26.0 / sc.MODEL_BY_NAME["HunyuanVideo 13B, 720p"]["low"] < 0.5,
          "26 / 60 = %.2f" % (26.0 / 60.0))

    print("\n== the two tricks ==")
    check("FLUX: FP8 is half of FP16", sc.FLUX["fp8"] * 2, sc.FLUX["fp16"])
    check("SDXL headroom on an 8 GB card",
          sc.SDXL_MIN_CARD - sc.SDXL_CHECKPOINT, 1.1, tol=1e-6)
    check("PhobosStream: pipeline", sc.PHOBOS["pipeline"], 19.5)
    check("PhobosStream: reduction at 1.25 GB",
          sc.phobos_reduction() * 100, 93.59, tol=0.01)
    check("PhobosStream: reduction at 1.60 GB",
          sc.phobos_reduction(sc.PHOBOS["peak_high"]) * 100, 91.79, tol=0.01)

    print("\n== power ==")
    p = sc.POWER
    check("a 15 A socket at 120 V (kW)", p["socket_kw"], 1.8)
    check("the same socket, continuous at 80% (kW)", p["socket_continuous_kw"], 1.44)
    check("a C19 cord at 230 V, 16 A (kW)", p["cord_kw"], 3.68)
    check("a 208 V feed at 30 A (kW)", p["feed_kw"], 6.24)
    check("one node (kW)", p["node_kw"], 10.2)
    check("a rack of eight (kW)", p["rack_kw"], 81.6)
    check("cords needed per node", p["cords_per_node"], 2.77, tol=0.01)
    claim("so a node needs three cords", math.ceil(p["cords_per_node"]) == 3,
          "ceil(%.2f) = 3" % p["cords_per_node"])
    check("one house, on average (kW)", p["house_kw"], 1.2)
    check("a rack in houses", p["houses_per_rack"], 68.0, tol=0.01)

    print("\n== server memory ==")
    check("8 x H100 (GB)", sc.NODES[0]["total_gb"], 640.0)
    check("8 x B200 (GB)", sc.NODES[1]["total_gb"], 1536.0)
    check("H3 footprint as a fraction of a B200 node (percent)",
          sc.MODEL_BY_NAME["MiniMax H3"]["low"] / sc.NODES[1]["total_gb"] * 100,
          7.03, tol=0.01)

    print("\n== the tiers ==")
    bands = [(t["key"], t["band"]) for t in sc.TIERS]
    for (k1, (lo1, hi1)), (k2, (lo2, hi2)) in zip(bands, bands[1:]):
        claim("%s is below %s" % (k1, k2), hi1 < lo2,
              "%.2f < %.2f" % (hi1, lo2))
    claim("every band is non-empty", all(lo < hi for _, (lo, hi) in bands))

    for m in sc.MODELS:
        claim("%-26s footprint low <= high" % m["name"], m["low"] <= m["high"])
        if m["tier"] is None:
            claim("%-26s wants no single card" % m["name"], m["card"] is None,
                  "footprint %g-%g GB" % (m["low"], m["high"]))
            claim("%-26s falls in a gap between bands" % m["name"],
                  not any(lo <= m["low"] <= hi for _, (lo, hi) in bands))
        else:
            lo, hi = sc.TIER_BY_KEY[m["tier"]]["band"]
            claim("%-26s card %g GB in %s" % (m["name"], m["card"], m["tier"]),
                  lo <= m["card"] <= hi, "band %g-%g" % (lo, hi))


    print("\n== inside the pipeline ==")
    check("SDXL: the four fp16 files add up to the checkpoint",
          sc.PIPELINE_BY_KEY["sdxl"]["total_gb"], 6.937, tol=0.005)
    check("SDXL: checkpoint quoted on the slide",
          sc.MODEL_BY_NAME["SDXL"]["low"], 6.9, tol=0.05)
    check("SDXL: conditioning dim is 768 + 1280", sc.SDXL_SHAPES["cond_dim"],
          2048)
    check("SDXL: a 1024 px image is a 128 px latent",
          sc.SDXL_SHAPES["latent"], 128)
    check("Wan: 36 channels is 16 + 16 + 4", sc.WAN_SHAPES["in_channels_i2v"],
          36)
    check("Wan: 81 frames are 21 latent frames",
          sc.WAN_SHAPES["latent_frames"], 21)
    check("Wan: 480p is a 60 x 104 latent",
          sc.WAN_SHAPES["latent_height"] * sc.WAN_SHAPES["latent_width"], 6240)

    print("\n== the rule, applied to the files ==")
    for key, role in (("wan14b", "backbone"), ("wan13b", "backbone"),
                      ("flux", "backbone"), ("h3", "backbone")):
        p = sc.PIPELINE_BY_KEY[key]
        want = sum(c["params_b"] for c in p["components"]
                   if c["role"] == role and c.get("params_b")
                   and not c.get("variant_only")) * 2.0
        got = sum(c["gb"] for c in p["components"]
                  if c["role"] == role and not c.get("variant_only"))
        check("%s: %s is parameters x 2 bytes" % (key, role), got, want,
              tol=max(0.35, want * 0.02))

    print("\n== fp32 files, halved ==")
    for p in sc.PIPELINES:
        for c in p["components"]:
            if c.get("src_gb"):
                check("%s: %s halved" % (p["key"], c["name"]),
                      c["gb"], c["src_gb"] / 2.0, tol=0.005)

    print("\n== which published number is the whole graph ==")
    for r in sc.REQUIREMENTS:
        p = sc.PIPELINE_BY_KEY[r["key"]]
        fits = p["total_gb"] <= r["published"] * 1.001
        claim("%-8s %6.2f GB of graph vs %6.2f published"
              % (r["key"], p["total_gb"], r["published"]),
              fits == (r["key"] == "sdxl"),
              "BF16 fits" if fits else "needs a quantized box")

    print("\n== the quantization that makes the number true ==")
    check("FLUX: the transformer at FP8 is the quoted 12 GB",
          sc.at_precision(sc.PIPELINE_BY_KEY["flux"]["backbone_gb"], 1.0),
          sc.FLUX["fp8"], tol=0.1)
    check("Wan 1.3B: transformer and encoder at FP8 fit 8.19 GB",
          sc.quantized_total("wan13b"), 7.35, tol=0.05)
    claim("Wan 1.3B: and that is under the published requirement",
          sc.quantized_total("wan13b") <= 8.19,
          "%.2f <= 8.19" % sc.quantized_total("wan13b"))
    check("Wan 14B: transformer and encoder at FP8 is the quoted 20 GiB",
          sc.quantized_total("wan14b"), 20.0, tol=0.5)
    check("MiniMax H3: the encoder at FP8 is the quoted 108 GB",
          sc.quantized_total("h3", roles=("encoder",)), 108.0, tol=3.5)

    print("\n== the steps ==")
    check("SDXL: 30 steps, two passes each",
          sc.PIPELINE_BY_KEY["sdxl"]["passes"], 60)
    check("Wan: 40 steps, two passes each",
          sc.PIPELINE_BY_KEY["wan14b"]["passes"], 80)
    check("Piper: one pass, no loop", sc.PIPELINE_BY_KEY["piper"]["passes"], 1)
    claim("FLUX runs one pass per step (guidance is distilled)",
          sc.PIPELINE_BY_KEY["flux"]["cfg"] is False)

    print("\n== the table the deck prints ==")
    print("%-26s %-7s %-12s %6s %6s" % ("model", "modality", "tier",
                                        "low", "high"))
    for m in sc.MODELS:
        print("%-26s %-7s %-12s %6.2f %6.2f" % (
            m["name"], m["mod"], m["tier"] or "no card", m["low"], m["high"]))

    print()
    if FAILED:
        print("%d CHECK(S) FAILED: %s" % (len(FAILED), ", ".join(FAILED)))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
