"""Every number the deck quotes, in one place.

The deck, the figures and the checks all read this module, so a number cannot
appear on a slide that this file does not hold, and a number computed here
cannot disagree with the arithmetic that produced it.

Sources. Footprints, parameter counts and the power figures come from
`../gen-lab/model-scaling.md`; where that note is silent, `8gb-models.md` in
the same directory fills the gap (the SDXL checkpoint size, the attention
slicing saving, MusicGen small/medium, the Wan 1.3B requirement, and the 33B
parameter count for MiniMax H3). Nothing here is invented: `check.py` asserts
that every derived value is the stated arithmetic, and every model's card
falls in the tier it is filed under.
"""

# ---------------------------------------------------------------------------
# The rule: a weight is stored in some number of bytes.
# ---------------------------------------------------------------------------

PRECISION = [
    # (name, bytes per weight, what it is)
    ("FP32", 4.0, "the default in a textbook"),
    ("BF16 / FP16", 2.0, "what almost everything ships in"),
    ("FP8 / INT8", 1.0, "what fits on a consumer card"),
    ("NF4", 0.5, "four bits, for the tightest squeeze"),
]

# The worked example on the "same model, four sizes" slide.
EXAMPLE_PARAMS_B = 14.0          # billions of parameters


def weights_gb(params_b, bytes_per_weight):
    """Memory for the weights alone, in GB (decimal, as the notes quote)."""
    return params_b * 1e9 * bytes_per_weight / 1e9


def params_fit(budget_gb, bytes_per_weight):
    """Billions of parameters that fit a memory budget, weights alone."""
    return budget_gb * 1e9 / bytes_per_weight / 1e9


# ---------------------------------------------------------------------------
# The four tiers.  A tier is a *card*, not a model: it is the memory you can
# put in one machine.  The gaps between the bands are real — nothing is sold
# there — and two models in this lecture land in them.
# ---------------------------------------------------------------------------

TIERS = [
    dict(key="potato", name="Potato", band=(0.0, 1.0),
         memory="under 1 GB",
         hardware="a $50 single-board computer, no GPU",
         proof="speech is a solved problem on a CPU"),
    dict(key="consumer", name="Consumer card", band=(8.0, 16.0),
         memory="8 to 16 GB",
         hardware="one graphics card: RTX 4060, 4070, 4080",
         proof="image and music are interactive"),
    dict(key="workstation", name="Workstation", band=(24.0, 48.0),
         memory="24 to 48 GB",
         hardware="one big card: RTX 4090, A6000, L40S",
         proof="video, at a resolution you can live with"),
    dict(key="server", name="Server", band=(100.0, 2000.0),
         memory="100 GB and up",
         hardware="a node of 4 or 8 datacentre GPUs",
         proof="the model is easy; the power is not"),
]

TIER_BY_KEY = {t["key"]: t for t in TIERS}

# ---------------------------------------------------------------------------
# Every model the deck names, with the memory it needs and the card it needs.
#
#   low, high   the footprint, in GB (high == low when the note gives one
#               number); a range is drawn as a range, never as a point.
#   card        the smallest card it runs on, in GB; None when no single card
#               holds it (it wants a server card or two cards).
#   tier        which band the card falls in; None when it falls in a gap.
# ---------------------------------------------------------------------------

MODELS = [
    dict(name="Piper TTS", mod="speech", low=0.06, high=0.06, card=1,
         tier="potato", label="60 MB",
         note="ONNX model 60 MB; about 200 MB of RAM while it speaks"),
    dict(name="Soprano TTS", mod="speech", low=0.3, high=1.0, card=1,
         tier="potato", label="under 1 GB",
         note="80M parameters, designed for a device"),
    dict(name="SD 1.5", mod="image", low=4.0, high=8.0, card=8,
         tier="consumer", label="4 to 8 GB",
         note="8 GB with FP16 and slicing; 4 GB with full offload"),
    dict(name="SDXL", mod="image", low=6.9, high=12.0, card=8,
         tier="consumer", label="6.9 to 12 GB",
         note="6.9 GB checkpoint; 8 GB minimum, 12 GB comfortable"),
    dict(name="Z-Image Turbo", mod="image", low=8.0, high=16.0, card=8,
         tier="consumer", label="8 to 16 GB",
         note="8 GB in FP8; 12 to 16 GB for the full model"),
    dict(name="FLUX.1 dev", mod="image", low=12.0, high=24.0, card=12,
         tier="consumer", label="12 to 24 GB",
         note="24 GB at FP16; 12 GB at FP8 or GGUF"),
    dict(name="MusicGen small", mod="music", low=2.0, high=2.0, card=8,
         tier="consumer", label="2 GB", note="FP16"),
    dict(name="MusicGen medium", mod="music", low=4.0, high=4.0, card=8,
         tier="consumer", label="4 GB", note="FP16"),
    dict(name="Stable Audio 3 Medium", mod="music", low=6.5, high=6.5, card=8,
         tier="consumer", label="6.5 GB",
         note="1.4B parameters; 6.5 GB peak"),
    dict(name="ACE-Step 2B Turbo", mod="music", low=8.0, high=16.0, card=8,
         tier="consumer", label="8 to 16 GB",
         note="depends on whether the planner model is loaded"),
    dict(name="MusicGen 3.3B", mod="music", low=16.0, high=16.0, card=16,
         tier="consumer", label="16 GB+",
         note="the first model that wants the whole card"),
    dict(name="Wan 2.1 T2V 1.3B", mod="video", low=8.19, high=8.19, card=8,
         tier="consumer", label="8.19 GB",
         note="official requirement; 480p, five seconds, minutes to render"),
    dict(name="Wan 2.1 14B", mod="video", low=20.0, high=20.0, card=24,
         tier="workstation", label="20 GiB",
         note="with VAE tiling"),
    dict(name="Wan 2.1 14B, 5 s at 720p", mod="video", low=65.0, high=70.0,
         card=None, tier=None, label="65 to 70 GB",
         note="the same model, asked for more: no single card holds it"),
    dict(name="HunyuanVideo 13B, 720p", mod="video", low=60.0, high=80.0,
         card=None, tier=None, label="60 to 80 GB",
         note="unquantised; tiling and FP8 bring it down"),
    dict(name="MiniMax H3", mod="video", low=108.0, high=108.0, card=1536,
         tier="server", label="108 GB",
         note="33B parameters; reference deployment is 8 x B200"),
]

MODEL_BY_NAME = {m["name"]: m for m in MODELS}

MODALITY_COLOUR = {
    "speech": "#0f766e",
    "music": "#b45309",
    "image": "#6d28d9",
    "video": "#be185d",
}

# ---------------------------------------------------------------------------
# The models whose weights and requirements are both quoted, so the deck can
# show the gap between them.  `weights` is parameters x 2 bytes (BF16).
# ---------------------------------------------------------------------------

FLOOR = [
    dict(name="Wan 2.1 T2V 1.3B", params_b=1.3, need=(8.19, 8.19)),
    dict(name="HunyuanVideo 13B", params_b=13.0, need=(60.0, 80.0)),
    dict(name="MiniMax H3", params_b=33.0, need=(108.0, 108.0)),
]

for _m in FLOOR:
    _m["weights"] = weights_gb(_m["params_b"], 2.0)

# ---------------------------------------------------------------------------
# The two tricks, quoted as the notes give them.
# ---------------------------------------------------------------------------

FLUX = dict(fp16=24.0, fp8=12.0)
SDXL_CHECKPOINT = 6.9
SDXL_MIN_CARD = 8.0
SDXL_RESOLUTION = 1024
ATTENTION_SLICING_SAVES = 1.5

# The clip on the "why video costs more than its weights" slide.
CLIP = dict(seconds=5, fps=24)
CLIP["frames"] = CLIP["seconds"] * CLIP["fps"]

PHOBOS = dict(pipeline=19.5, peak_low=1.25, peak_high=1.60)


def phobos_reduction(peak=PHOBOS["peak_low"]):
    """Fraction of the pipeline's memory that streaming removes."""
    return 1.0 - peak / PHOBOS["pipeline"]


# ---------------------------------------------------------------------------
# Power.  A node, a rack, a cord, a socket, a house.
# ---------------------------------------------------------------------------

POWER = dict(
    node_kw=10.2,               # DGX H100, maximum draw
    nodes_in_rack=8,
    socket_v=120.0,
    socket_a=15.0,
    continuous_derate=0.80,     # a branch circuit is rated for 80% continuous
    heater_kw=1.5,              # a plug-in space heater
    cord_v=230.0,               # a C19 cord, at the top of the 200-240 band
    cord_a=16.0,
    feed_v=208.0,               # US three-phase line to line
    feed_a=30.0,
    house_kw=1.2,               # average US home, about 10,500 kWh a year
)

POWER["rack_kw"] = POWER["node_kw"] * POWER["nodes_in_rack"]
POWER["socket_kw"] = POWER["socket_v"] * POWER["socket_a"] / 1000.0
POWER["socket_continuous_kw"] = POWER["socket_kw"] * POWER["continuous_derate"]
POWER["cord_kw"] = POWER["cord_v"] * POWER["cord_a"] / 1000.0
POWER["feed_kw"] = POWER["feed_v"] * POWER["feed_a"] / 1000.0
POWER["cords_per_node"] = POWER["node_kw"] / POWER["cord_kw"]
POWER["houses_per_rack"] = POWER["rack_kw"] / POWER["house_kw"]

# ---------------------------------------------------------------------------
# The server tier's memory, for the "one model, eight GPUs" slide.
# ---------------------------------------------------------------------------

NODES = [
    dict(name="8 x H100", per_card_gb=80.0, cards=8),
    dict(name="8 x B200", per_card_gb=192.0, cards=8),
]

for _n in NODES:
    _n["total_gb"] = _n["per_card_gb"] * _n["cards"]
