#pragma once
#include "common.hpp"

namespace ty {
inline int parity(int mask) { return (0x6996 >> mask) & 1; }

struct Graph {
    vector<int> parent, size, mask;
    unsigned forbidden = 0;
    void reset(int n) {
        parent.resize(n); std::iota(parent.begin(),parent.end(),0);
        size.assign(n,1); mask.assign(n,0); forbidden = 0;
    }
    int root(int i) {
        if (parent[i] == i) return i;
        int p = parent[i];
        parent[i] = root(p); mask[i] ^= mask[p];
        return parent[i];
    }
    void join(int i, int j, int relation) {
        int a = root(i), b = root(j), delta = mask[i] ^ mask[j] ^ relation;
        if (a == b) { forbidden |= 1u << delta; return; }
        if (size[a] < size[b]) std::swap(a,b);
        parent[b] = a; mask[b] = delta; size[a] += size[b];
    }
    bool allowed(int twist) const {
        for (int k=1; k<16; ++k)
            if ((forbidden & (1u<<k)) && parity(k & (twist|8))) return false;
        return true;
    }
};
}

