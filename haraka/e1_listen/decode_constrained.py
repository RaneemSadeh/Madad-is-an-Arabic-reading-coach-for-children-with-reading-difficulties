"""S1 (free CTC decoding) and S4 (constrained error-graph decoding). See design.md."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from haraka.e1_listen.confusions import DEFAULT_PENALTIES, alternatives, is_sukun_slot
from haraka.e1_listen.vocab import IDX, VOCAB
from haraka.taxonomy import ErrorType
from haraka.text.alignment import category
from haraka.text.phonetiser import PHONES

NEG = -1e30
_PH = set(PHONES)


# ---------------------------------------------------------------------------
# S1: free decoding
# ---------------------------------------------------------------------------
def free_decode(logp: np.ndarray) -> list[str]:
    """Greedy CTC decoding: argmax per frame, collapse repeats, drop blanks."""
    ids = logp.argmax(-1)
    out, prev = [], -1
    for i in ids:
        if i != prev and i != 0:
            out.append(VOCAB[i])
        prev = i
    return out


# ---------------------------------------------------------------------------
# S4: error-graph decoding
# ---------------------------------------------------------------------------
@dataclass
class Node:
    label: int
    slot: int                 # slot index; insertion nodes use slot of the preceding phone
    phone: str
    type: ErrorType | None    # None = expected phone (or accepted allophone)
    cost: float
    insertion: bool = False


@dataclass
class SlotVerdict:
    k: int
    expected: str
    said: str | None          # None = deleted
    type: ErrorType | None    # None = correct; DIALECT_OK = accepted variant
    margin: float = 0.0       # nats: forced-canonical score minus best score (>= 0)


@dataclass
class DecodeResult:
    prediction: list[str]
    slots: list[SlotVerdict]
    insertions: list[tuple[int, str]] = field(default_factory=list)  # (after slot k, phone)
    score: float = 0.0

    def errors(self) -> list[SlotVerdict]:
        return [s for s in self.slots if s.type not in (None, ErrorType.DIALECT_OK)]


def _variants(ph: str) -> list[str]:
    """Phone plus its emphatic/plain allophone (vowels only)."""
    if category(ph) in ("short", "long"):
        alt = ph.upper() if ph.islower() else ph.lower()
        return [ph] + ([alt] if alt in _PH and alt != ph else [])
    return [ph]


class ErrorGraphDecoder:
    def __init__(self, penalties: dict | None = None, mode: str = "fluency",
                 dialect: str | None = None, word_skip: bool = True, insertions: bool = True,
                 penalty_scale: float = 1.0):
        self.pen = {**DEFAULT_PENALTIES, **(penalties or {})}
        self.mode, self.dialect = mode, dialect
        self.word_skip, self.insertions = word_skip, insertions
        self.scale = penalty_scale

    # -- graph ---------------------------------------------------------------
    def _build(self, canon: list[str], word_of: list[int] | None, forced: set[int],
               no_ins: set[int]):
        nodes: list[Node] = []
        slot_nodes: list[list[int]] = []
        del_cost: list[float | None] = []
        del_type: list[ErrorType | None] = []
        ins_nodes: dict[int, list[int]] = {}
        for k, ph in enumerate(canon):
            ids = []
            for v in _variants(ph):
                nodes.append(Node(IDX[v], k, v, None, 0.0))
                ids.append(len(nodes) - 1)
            dc, dt = None, None
            if k not in forced:
                for a in alternatives(ph, self.mode, self.dialect):
                    c = self.pen[a.cost_class] * (self.scale if a.type != ErrorType.DIALECT_OK else 1)
                    if a.phone is None:
                        dc, dt = c, a.type
                        continue
                    for v in _variants(a.phone):
                        nodes.append(Node(IDX[v], k, v, a.type, c))
                        ids.append(len(nodes) - 1)
            slot_nodes.append(ids)
            del_cost.append(dc)
            del_type.append(dt)
            if self.insertions and k not in no_ins and is_sukun_slot(canon, k):
                ins_nodes[k] = []
                for v in ("a", "u", "i"):
                    nodes.append(Node(IDX[v], k, v, ErrorType.SUKUN_ADD,
                                      self.pen["insert_vowel"] * self.scale, insertion=True))
                    ins_nodes[k].append(len(nodes) - 1)
        N = len(canon)
        edges: dict[int, list[tuple[int, float]]] = {i: [] for i in range(len(nodes))}
        start: list[tuple[int, float]] = []
        end: dict[int, float] = {}

        def connect(srcs, k_dst, cost):
            """srcs = list of node ids (or None for START); connect into slot k_dst."""
            if k_dst >= N:
                for s in srcs:
                    if s is not None:
                        end[s] = max(end.get(s, NEG), -cost)
                return
            for d in slot_nodes[k_dst]:
                for s in srcs:
                    if s is None:
                        start.append((d, cost))
                    else:
                        edges[s].append((d, cost))

        for k in range(-1, N):
            srcs = [None] if k == -1 else slot_nodes[k]
            connect(srcs, k + 1, 0.0)
            if k >= 0 and k in ins_nodes:
                for s in srcs:
                    for i in ins_nodes[k]:
                        edges[s].append((i, 0.0))
                connect(ins_nodes[k], k + 1, 0.0)
            if k + 1 < N and del_cost[k + 1] is not None:   # delete slot k+1
                connect(srcs, k + 2, del_cost[k + 1])
        # word skips
        if self.word_skip and word_of:
            W = max(word_of) + 1
            first = {w: word_of.index(w) for w in range(W)}
            last = {w: len(word_of) - 1 - word_of[::-1].index(w) for w in range(W)}
            for w in range(W):
                if any(k in forced for k in range(first[w], last[w] + 1)):
                    continue
                c = self.pen["word_skip"] * self.scale
                srcs = [None] if w == 0 else slot_nodes[last[w - 1]]
                connect(srcs, last[w] + 1, c)
        return nodes, edges, start, end, slot_nodes, del_type

    # -- viterbi ---------------------------------------------------------------
    @staticmethod
    def _viterbi(logp, nodes, edges, start, end):
        n = len(nodes)
        S = 2 * n + 1          # b_a = 2a, l_a = 2a+1, final blank = 2n
        F = 2 * n
        emit_idx = np.zeros(S, dtype=np.int64)
        for a, nd in enumerate(nodes):
            emit_idx[2 * a + 1] = nd.label
        preds: list[list[tuple[int, float]]] = [[] for _ in range(S)]
        for a in range(n):
            preds[2 * a].append((2 * a, 0.0))
            preds[2 * a + 1].append((2 * a + 1, 0.0))
            preds[2 * a + 1].append((2 * a, 0.0))
        for p, succ in edges.items():
            for a, ec in succ:
                c = -(ec + nodes[a].cost)
                preds[2 * a].append((2 * p + 1, c))
                if nodes[a].label != nodes[p].label:
                    preds[2 * a + 1].append((2 * p + 1, c))
        preds[F].append((F, 0.0))
        for a, ec in end.items():
            preds[F].append((2 * a + 1, ec))
        M = max(len(x) for x in preds)
        P = np.zeros((S, M), dtype=np.int64)
        C = np.full((S, M), NEG)
        for s, lst in enumerate(preds):
            for m, (q, c) in enumerate(lst):
                P[s, m], C[s, m] = q, c
        T = logp.shape[0]
        delta = np.full(S, NEG)
        for a, sc in start:
            c = -(sc + nodes[a].cost)
            delta[2 * a] = max(delta[2 * a], c)
            delta[2 * a + 1] = max(delta[2 * a + 1], c)
        delta = delta + logp[0, emit_idx]
        bp = np.zeros((T, S), dtype=np.int32)
        bp[0] = -1
        for t in range(1, T):
            cand = delta[P] + C
            m = cand.argmax(1)
            bp[t] = P[np.arange(S), m]
            delta = cand[np.arange(S), m] + logp[t, emit_idx]
        finals = [F] + list(2 * a + 1 for a in end)
        fscore = [delta[F]] + [delta[2 * a + 1] + end[a] for a in end]
        j = int(np.argmax(fscore))
        best, s = float(fscore[j]), finals[j]
        path = [s]
        for t in range(T - 1, 0, -1):
            s = int(bp[t, s])
            path.append(s)
        path.reverse()
        visited = []
        for s in path:
            if s == F:
                continue
            a = s // 2
            if not visited or visited[-1] != a:
                visited.append(a)
        return best, visited

    # -- public ----------------------------------------------------------------
    def decode(self, logp: np.ndarray, canon: list[str], word_of: list[int] | None = None,
               with_margins: bool = True) -> DecodeResult:
        res = self._decode(logp, canon, word_of, set(), set())
        if with_margins:
            for sv in res.slots:
                if sv.type is not None and sv.type != ErrorType.DIALECT_OK:
                    alt = self._decode(logp, canon, word_of, {sv.k}, set())
                    sv.margin = max(0.0, res.score - alt.score)
            for k, _ in res.insertions:
                alt = self._decode(logp, canon, word_of, set(), {k})
                res.slots[k].margin = max(res.slots[k].margin, res.score - alt.score)
        return res

    def _decode(self, logp, canon, word_of, forced, no_ins) -> DecodeResult:
        nodes, edges, start, end, slot_nodes, del_type = self._build(canon, word_of, forced, no_ins)
        score, visited = self._viterbi(logp, nodes, edges, start, end)
        chosen: dict[int, Node] = {}
        ins: list[tuple[int, str]] = []
        for a in visited:
            nd = nodes[a]
            if nd.insertion:
                ins.append((nd.slot, nd.phone))
            else:
                chosen[nd.slot] = nd
        slots, pred = [], []
        ins_after = {k: p for k, p in ins}
        for k, ph in enumerate(canon):
            if k in chosen:
                nd = chosen[k]
                said = ph if nd.type in (None, ErrorType.DIALECT_OK) else nd.phone
                slots.append(SlotVerdict(k, ph, nd.phone, nd.type))
                pred.append(ph if nd.type == ErrorType.DIALECT_OK else said)
            else:
                t = del_type[k] if del_type[k] is not None else ErrorType.WORD_SKIP
                slots.append(SlotVerdict(k, ph, None, t))
            if k in ins_after:
                pred.append(ins_after[k])
                if slots[-1].type is None:
                    slots[-1].type = ErrorType.SUKUN_ADD
        if word_of:
            for w in set(word_of):
                ks = [k for k in range(len(canon)) if word_of[k] == w]
                if all(slots[k].said is None for k in ks):
                    for k in ks:
                        slots[k].type = ErrorType.WORD_SKIP
        return DecodeResult(pred, slots, ins, score)
