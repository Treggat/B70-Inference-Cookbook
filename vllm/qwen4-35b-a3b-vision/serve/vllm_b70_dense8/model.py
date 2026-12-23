"""Weight-only FP8 (e4m3, one scale per output row, BF16 activations) for Qwen4-35B-A3B's dense layers on XPU.

The int4 checkpoint quantizes only the routed experts. Attention, hyper-connections and the shared expert stay BF16,
3.4 GiB read on every step. This subclass converts them right after the weights load, the same way the seat's fp8
lm_head works (fp8_gemm_w8a16).

  --model-class-overrides {"Qwen4MoeForConditionalGeneration":"vllm_b70_dense8.model:Qwen4EarsDense8"}
  B70_DENSE_FP8=gdn,qsa,hc,shared     which groups to convert; unset or empty = stock behaviour
The MTP drafter is a separate model and is not touched.
"""
from __future__ import annotations

import os
import re
from collections.abc import Iterable

import torch

from vllm.logger import init_logger
from vllm.model_executor.layers.linear import LinearBase, UnquantizedLinearMethod
from vllm.multimodal import MULTIMODAL_REGISTRY
from vllm_qwen4_ears.model import (
    Qwen4EarsDummyInputsBuilder,
    Qwen4EarsForConditionalGeneration,
    Qwen4EarsMultiModalProcessor,
    Qwen4EarsProcessingInfo,
)

logger = init_logger(__name__)

GROUPS = {
    "gdn": re.compile(r"\.linear_attn\.(in_proj_qkvz|in_proj_qkv|in_proj_z|out_proj)$"),
    "qsa": re.compile(r"\.self_attn\.(qkv_proj|o_proj)$"),
    "hc": re.compile(r"hyper_connection(_mixer)?\.input_mix_weight_(down_block_inject|down|up)$"),
    "shared": re.compile(r"\.shared_expert\.(gate_up_proj|gate_proj|up_proj|down_proj)$"),
}


class B70Fp8WeightOnly(UnquantizedLinearMethod):
    """Applies a converted layer. Weights are already in kernel layout, so post-load processing is a no-op."""

    def __init__(self) -> None:  # the parent looks up a BF16 GEMM we do not use
        pass

    def process_weights_after_loading(self, layer: torch.nn.Module) -> None:
        return

    def apply(self, layer, x, bias=None):
        flat = x.reshape(-1, x.shape[-1])
        out = torch.ops._xpu_C.fp8_gemm_w8a16(flat, layer._b70_w, layer._b70_s, bias)
        return out.reshape(*x.shape[:-1], out.shape[-1])


@torch.no_grad()
def to_fp8(w: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    """[out, in] BF16 -> ([in, out] FP8 view, [out] float32 scale)."""
    f = w.float()
    s = f.abs().amax(dim=1).clamp(min=1e-8) / 448.0
    return (f / s[:, None]).to(torch.float8_e4m3fn).t(), s


def convert(model: torch.nn.Module) -> None:
    want = [g for g in os.environ.get("B70_DENSE_FP8", "").replace(" ", "").split(",") if g]
    bad = [g for g in want if g not in GROUPS]
    if bad:
        raise ValueError(f"B70_DENSE_FP8: unknown groups {bad}; choose from {list(GROUPS)}")
    for g in want:
        n = saved = 0
        err = 0.0
        for name, m in model.named_modules():
            if not (isinstance(m, LinearBase) and GROUPS[g].search(name)):
                continue
            w = getattr(m, "weight", None)
            if type(m.quant_method) is not UnquantizedLinearMethod or w is None or w.dtype != torch.bfloat16:
                raise RuntimeError(f"B70_DENSE_FP8: {name} is {type(m.quant_method).__name__}, not plain BF16")
            if getattr(m, "tp_size", 1) != 1:
                raise RuntimeError("B70_DENSE_FP8 is single-card only")
            w = w.data
            q, s = to_fp8(w)
            err += float((q.t().float() * s[:, None] - w.float()).norm() / w.float().norm().clamp(min=1e-12))
            m.register_buffer("_b70_w", q, persistent=False)
            m.register_buffer("_b70_s", s, persistent=False)
            m.weight = torch.nn.Parameter(torch.empty((0, w.shape[1]), dtype=w.dtype, device=w.device), requires_grad=False)
            m.quant_method = B70Fp8WeightOnly()
            n += 1
            saved += w.numel()
            del w
        if n == 0:
            raise RuntimeError(f"B70_DENSE_FP8: group {g} matched no layer")
        logger.info("[B70] dense fp8 %s: %d layers, %.0f MiB freed, mean relative weight error %.4f",
                    g, n, saved / 2**20, err / n)
    if want and torch.xpu.is_available():
        torch.xpu.empty_cache()


@MULTIMODAL_REGISTRY.register_processor(
    Qwen4EarsMultiModalProcessor, info=Qwen4EarsProcessingInfo, dummy_inputs=Qwen4EarsDummyInputsBuilder)
class Qwen4EarsDense8(Qwen4EarsForConditionalGeneration):
    def load_weights(self, weights: Iterable[tuple[str, torch.Tensor]]) -> set[str]:
        loaded = super().load_weights(weights)
        convert(self.language_model)
        return loaded
