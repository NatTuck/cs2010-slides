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

# ---------------------------------------------------------------------------
# Inside the pipeline.  A model name names one box in a graph.
#
# Every pipeline in this lecture is a tokenizer or two, a text encoder, a
# backbone with a sampler loop around it, and a decoder — plus the boxes that
# are not models at all: a scheduler, a phonemiser, an image processor.
#
# Sizes are the BF16 size of the published files.  Where a repository ships
# fp32 (both Wan repos do) the number here is half the file, and `src_gb`
# records what the file actually is.  `params_b` is set only where the
# parameter count is published independently of the file, so that check.py
# can hold the file to the deck's own rule — bytes = parameters x bytes per
# weight — rather than to itself.
#
# Every row was measured from the Hugging Face repository file listing; the
# repository is named in `source`.
# ---------------------------------------------------------------------------

PIPELINES = [
    dict(
        key="piper", name="Piper TTS", task="text to speech", tier="potato",
        source="rhasspy/piper-voices, en_US-lessac-medium",
        steps=1, cfg=False,
        components=[
            dict(role="encoder", name="espeak-ng", gb=0.0, params_b=None,
                 neural=False, note="a rule table, not weights"),
            dict(role="backbone", name="VITS", gb=0.063, params_b=None,
                 neural=True,
                 note="text encoder, duration predictor, flow and HiFi-GAN "
                      "in one ONNX graph"),
        ]),
    dict(
        key="sdxl", name="SDXL", task="text to image", tier="consumer",
        source="stabilityai/stable-diffusion-xl-base-1.0",
        steps=30, cfg=True,
        components=[
            dict(role="tokenizer", name="2 x CLIP tokenizer", gb=0.0,
                 params_b=None, neural=False, note="77 tokens each"),
            dict(role="encoder", name="CLIP ViT-L", gb=0.246, params_b=None,
                 neural=True, note="768-dim"),
            dict(role="encoder", name="OpenCLIP ViT-bigG", gb=1.389,
                 params_b=None, neural=True, note="1280-dim"),
            dict(role="backbone", name="UNet", gb=5.135, params_b=None,
                 neural=True, note="2.6B parameters"),
            dict(role="decoder", name="VAE", gb=0.167, params_b=None,
                 neural=True, note="8x compression, 4 channels"),
            dict(role="scheduler", name="Euler", gb=0.0, params_b=None,
                 neural=False, note="no weights"),
        ]),
    dict(
        key="flux", name="FLUX.1 dev", task="text to image", tier="consumer",
        source="black-forest-labs/FLUX.1-dev",
        steps=28, cfg=False,
        components=[
            dict(role="encoder", name="CLIP ViT-L", gb=0.25, params_b=None,
                 neural=True, note="768-dim"),
            dict(role="encoder", name="T5-XXL", gb=9.52, params_b=None,
                 neural=True, note="the second biggest box in the pipeline"),
            dict(role="backbone", name="DiT", gb=23.80, params_b=12.0,
                 neural=True, note="12B parameters, guidance distilled"),
            dict(role="decoder", name="VAE", gb=0.17, params_b=None,
                 neural=True, note="8x compression, 16 channels"),
        ]),
    dict(
        key="wan13b", name="Wan 2.1 1.3B", task="text to video", tier="consumer",
        source="Wan-AI/Wan2.1-T2V-1.3B-Diffusers",
        steps=40, cfg=True,
        components=[
            dict(role="encoder", name="umT5-XXL", gb=11.36, src_gb=22.72,
                 params_b=None, neural=True,
                 note="4096-dim; ships fp32"),
            dict(role="backbone", name="WanTransformer3DModel", gb=2.84,
                 src_gb=5.68, params_b=1.32, neural=True,
                 note="1.3B parameters; ships fp32"),
            dict(role="decoder", name="3D causal VAE", gb=0.254, src_gb=0.508,
                 params_b=None, neural=True,
                 note="8x space, 4x time, 16 channels; ships fp32"),
        ]),
    dict(
        key="wan14b", name="Wan 2.1 14B", task="text to video",
        tier="workstation", source="Wan-AI/Wan2.1-T2V-14B-Diffusers",
        steps=40, cfg=True,
        components=[
            dict(role="encoder", name="umT5-XXL", gb=11.36, src_gb=22.72,
                 params_b=None, neural=True,
                 note="4096-dim, 512 tokens; ships fp32"),
            dict(role="backbone", name="WanTransformer3DModel", gb=28.58,
                 src_gb=57.16, params_b=14.29, neural=True,
                 note="40 layers, patch (1,2,2); ships fp32"),
            dict(role="decoder", name="3D causal VAE", gb=0.254, src_gb=0.508,
                 params_b=None, neural=True,
                 note="8x space, 4x time, 16 channels; ships fp32"),
        ]),
    dict(
        key="h3", name="MiniMax H3", task="text and image to video and audio",
        tier="server", source="MiniMaxAI/MiniMax-H3 (FL2VA variant)",
        steps=None, cfg=None,
        components=[
            dict(role="encoder", name="Qwen3-VL", gb=66.73, params_b=None,
                 neural=True,
                 note="a whole vision-language model as the prompt reader"),
            dict(role="backbone", name="video transformer", gb=66.28,
                 params_b=33.1, neural=True, note="33B parameters"),
            dict(role="decoder", name="video VAE", gb=10.42, params_b=None,
                 neural=True, note="the largest decoder in the lecture"),
            dict(role="decoder", name="audio VAE", gb=0.61, params_b=None,
                 neural=True, note="a second decoder, for the sound"),
            dict(role="backbone", name="reference transformer", gb=66.28,
                 params_b=33.1, neural=True, variant_only=True,
                 note="only the Ref2VA variant loads it"),
            dict(role="scheduler", name="2 schedulers", gb=0.0, params_b=None,
                 neural=False, note="one for video, one for audio"),
        ]),
]

PIPELINE_BY_KEY = {p["key"]: p for p in PIPELINES}
PIPELINE_ROLES = ("encoder", "backbone", "decoder")

for _p in PIPELINES:
    _p["total_gb"] = sum(c["gb"] for c in _p["components"]
                         if not c.get("variant_only"))
    for _r in PIPELINE_ROLES:
        _p[_r + "_gb"] = sum(c["gb"] for c in _p["components"]
                             if c["role"] == _r and not c.get("variant_only"))
        _p["share_" + _r] = _p[_r + "_gb"] / _p["total_gb"]
    _p["passes"] = (None if _p["steps"] is None
                    else _p["steps"] * (2 if _p["cfg"] else 1))


def at_precision(gb, bytes_per_weight, from_bytes=2.0):
    """A BF16 size, re-stated at another precision."""
    return gb * bytes_per_weight / from_bytes


def quantized_total(key, roles=("backbone", "encoder"), bytes_per_weight=1.0):
    """The pipeline with some of its boxes at a narrower precision.

    This is the deck's third dial, applied to a whole graph: the boxes named
    in `roles` get fewer bytes per weight, everything else keeps its BF16
    size.
    """
    total = 0.0
    for c in PIPELINE_BY_KEY[key]["components"]:
        if c.get("variant_only"):
            continue
        if c["role"] in roles:
            total += at_precision(c["gb"], bytes_per_weight)
        else:
            total += c["gb"]
    return total


# ---------------------------------------------------------------------------
# What each published memory requirement turns out to be.  A published number
# below the BF16 graph is the graph with a box quantized — which is Part II's
# lesson, applied to the numbers the deck already quotes.
# ---------------------------------------------------------------------------

REQUIREMENTS = [
    dict(key="sdxl", published=8.0,
         note="the whole graph at BF16 fits, which is why SDXL is the "
              "consumer exemplar"),
    dict(key="flux", published=24.0,
         note="the transformer alone at FP16; the graph is 33.7 GB"),
    dict(key="wan13b", published=8.19,
         note="the graph with the transformer and encoder at FP8"),
    dict(key="wan14b", published=20.0,
         note="the graph with the transformer and encoder at FP8"),
    dict(key="h3", published=108.0,
         note="the graph with the 66.7 GB encoder at FP8"),
]

REQUIREMENT_BY_KEY = {r["key"]: r for r in REQUIREMENTS}

# ---------------------------------------------------------------------------
# The shapes the steps move around.  These are the numbers on the
# "how it works" slides, and every one of them is derived, not typed.
# ---------------------------------------------------------------------------

SDXL_SHAPES = dict(
    size=1024, compression=8, latent_channels=4, tokens=77,
    clip_l_dim=768, bigg_dim=1280,
)
SDXL_SHAPES["latent"] = SDXL_SHAPES["size"] // SDXL_SHAPES["compression"]
SDXL_SHAPES["cond_dim"] = SDXL_SHAPES["clip_l_dim"] + SDXL_SHAPES["bigg_dim"]

WAN_SHAPES = dict(
    frames=81, fps=16, latent_channels=16, space=8, time=4,
    image_channels=16, mask_channels=4,
    height=480, width=832,
)
WAN_SHAPES["latent_frames"] = (WAN_SHAPES["frames"] - 1) // WAN_SHAPES["time"] + 1
WAN_SHAPES["latent_height"] = WAN_SHAPES["height"] // WAN_SHAPES["space"]
WAN_SHAPES["latent_width"] = WAN_SHAPES["width"] // WAN_SHAPES["space"]
WAN_SHAPES["in_channels_i2v"] = (WAN_SHAPES["latent_channels"]
                                 + WAN_SHAPES["image_channels"]
                                 + WAN_SHAPES["mask_channels"])
