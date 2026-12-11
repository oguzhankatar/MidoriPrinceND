"""PyTorch re-implementation of Gohr's residual neural distinguisher (CRYPTO 2019).
Input (n, num_words*word_bits) bits -> reshape (n, num_words, word_bits) -> Conv1d over bit positions."""
import torch
import torch.nn as nn


class ResBlock(nn.Module):
    def __init__(self, ch, ks):
        super().__init__()
        self.body = nn.Sequential(
            nn.Conv1d(ch, ch, ks, padding=ks // 2), nn.BatchNorm1d(ch), nn.ReLU(),
            nn.Conv1d(ch, ch, ks, padding=ks // 2), nn.BatchNorm1d(ch), nn.ReLU())

    def forward(self, x):
        return x + self.body(x)


class GohrNet(nn.Module):
    def __init__(self, num_words=4, word_bits=16, filters=32, depth=10, ks=3, d1=64, d2=64):
        super().__init__()
        self.num_words, self.word_bits = num_words, word_bits
        self.stem = nn.Sequential(nn.Conv1d(num_words, filters, 1), nn.BatchNorm1d(filters), nn.ReLU())
        self.blocks = nn.Sequential(*[ResBlock(filters, ks) for _ in range(depth)])
        self.head = nn.Sequential(
            nn.Flatten(), nn.Linear(filters * word_bits, d1), nn.BatchNorm1d(d1), nn.ReLU(),
            nn.Linear(d1, d2), nn.BatchNorm1d(d2), nn.ReLU(), nn.Linear(d2, 1))

    def forward(self, x):  # x: (n, num_words*word_bits) float
        x = x.view(-1, self.num_words, self.word_bits)
        return self.head(self.blocks(self.stem(x))).squeeze(1)  # logits
