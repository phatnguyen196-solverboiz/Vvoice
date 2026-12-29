"""Inference for thangquang09/wav2vec2-base-vi-accent-classification, single utterance."""

import torch as t
import torch.nn.functional as f
from safetensors.torch import load_file

t.set_num_threads(1)
w = {
    k.removeprefix("wav2vec2."): v
    for k, v in load_file("accent/model.safetensors").items()
}


def pair(p):
    return (w[p + ".weight"], w[p + ".bias"])


def ln(x, p):
    return f.layer_norm(x, (x.shape[-1],), *pair(p))


def fc(x, p):
    return f.linear(x, *pair(p))


pos = "encoder.pos_conv_embed.conv"
pweight = t._weight_norm(
    w[pos + ".parametrizations.weight.original1"],
    w[pos + ".parametrizations.weight.original0"],
    2,
)


@t.inference_mode()
def predict(y):
    x = t.from_numpy((y - y.mean()) / (y.var() + 1e-7) ** 0.5).float()[None, None]
    for i, s in enumerate((5, 2, 2, 2, 2, 2, 2)):
        p = "feature_extractor.conv_layers.%d." % i
        x = f.conv1d(x, w[p + "conv.weight"], stride=s)
        if not i:
            x = f.group_norm(x, 512, *pair(p + "layer_norm"))
        x = f.gelu(x)
    x = fc(
        ln(x.transpose(1, 2), "feature_projection.layer_norm"),
        "feature_projection.projection",
    )
    z = f.conv1d(x.transpose(1, 2), pweight, w[pos + ".bias"], padding=64, groups=16)
    x = ln(x + f.gelu(z[:, :, :-1]).transpose(1, 2), "encoder.layer_norm")
    for i in range(12):
        p = "encoder.layers.%d." % i
        qkv = [
            fc(x, p + "attention." + a + "_proj").view(1, -1, 12, 64).transpose(1, 2)
            for a in "qkv"
        ]
        y = f.scaled_dot_product_attention(*qkv).transpose(1, 2).reshape(1, -1, 768)
        x = ln(x + fc(y, p + "attention.out_proj"), p + "layer_norm")
        y = fc(
            f.gelu(fc(x, p + "feed_forward.intermediate_dense")),
            p + "feed_forward.output_dense",
        )
        x = ln(x + y, p + "final_layer_norm")
    return fc(fc(x, "projector").mean(1), "classifier").softmax(-1)[0, 2].item()
