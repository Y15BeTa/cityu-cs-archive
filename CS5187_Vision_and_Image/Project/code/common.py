"""Shared paths/loaders for the CS5187 project (framing study)."""
from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
A1 = Path.home() / "Documents/CS5187/Assignment1/CV_assignment1_guideline_CNN/assignment1_torch_code"
FEAT = A1 / "features_full"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)


def load_feats():
    G = np.load(FEAT / "gallery_feats.npy")
    Q = np.load(FEAT / "query_feats.npy")
    gnames = json.load(open(FEAT / "gallery_names.json"))
    qnames = json.load(open(FEAT / "query_names.json"))
    owner = json.load(open(FEAT / "query_owner.json"))
    boxes = json.load(open(FEAT / "query_boxes.json"))
    return G, Q, gnames, qnames, owner, boxes


def sim_matrix(Q, G, owner, nq):
    sb = Q @ G.T
    S = np.full((nq, G.shape[0]), -1.0, np.float32)
    for i, q in enumerate(owner):
        np.maximum(S[q], sb[i], out=S[q])
    return S


def load_ranklist(path):
    rl = {}
    for line in open(path):
        q, rest = line.split(":")
        rl[int(q.strip()[1:]) - 1] = [int(x) for x in rest.split()]
    return rl


def load_eval(name="eval_A_verified2_rl.json"):
    return json.load(open(FEAT / name))
