import torch

from haraka.e1_listen.cached import HeadModel
from haraka.e1_listen.vocab import VOCAB


def test_head_model_shapes_all_heads():
    x = torch.randn(2, 30, 1024, dtype=torch.float16)
    lens = torch.tensor([30, 20])
    for head in ("linear", "bilstm", "tcn", "transformer"):
        m = HeadModel(1024, head, 32).eval()
        lp, ol = m(x, lens)
        assert lp.shape == (2, 30, len(VOCAB)) and torch.equal(ol, lens)
        assert torch.allclose(lp.exp().sum(-1), torch.ones(2, 30), atol=1e-4)
