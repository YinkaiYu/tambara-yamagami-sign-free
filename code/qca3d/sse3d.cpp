#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <vector>

namespace {

struct RNG {
    std::mt19937_64 gen;
    std::uniform_real_distribution<double> uni;
    explicit RNG(uint64_t seed) : gen(seed), uni(0.0, 1.0) {}
    inline double uniform() { return uni(gen); }
    inline int rand_int(int n) {
        return static_cast<int>(gen() % static_cast<uint64_t>(n));
    }
};

enum OpType : uint8_t {
    OP_ID = 0,
    OP_STAR = 1,
    OP_EDGE_DIAG = 2,
    OP_PLAQ_DIAG = 3,
    OP_PLAQ_OFF = 4,
    OP_X1_DIAG = 5,
    OP_X1_OFF = 6,
    OP_X1X2_DIAG = 7,
    OP_X1X2_OFF = 8
};

struct OpEntry {
    uint8_t type;
    int32_t idx;
};

inline bool is_diag(uint8_t t) {
    return t == OP_STAR || t == OP_EDGE_DIAG || t == OP_PLAQ_DIAG || t == OP_X1_DIAG || t == OP_X1X2_DIAG;
}

inline bool is_off(uint8_t t) {
    return t == OP_PLAQ_OFF || t == OP_X1_OFF || t == OP_X1X2_OFF;
}

inline double heatbath_prob(double dlogw) {
    if (dlogw >= 0.0) {
        return 1.0 / (1.0 + std::exp(-dlogw));
    } else {
        double e = std::exp(dlogw);
        return e / (1.0 + e);
    }
}

// ============================================================================
// PART 1: GENERIC MODE (Exact ED cross-check on arbitrary n_qubits <= 32)
// ============================================================================

struct GenericTerm {
    double coeff;
    uint32_t vz;
    uint32_t vx;
    uint8_t kind; // 1=star, 2=diag, 3=plaq, 5=x1, 7=x1x2
};

struct GenericModel {
    int n_qubits;
    std::vector<GenericTerm> diag_ops;
    std::vector<GenericTerm> off_ops;
    std::vector<std::vector<int>> nullspace_cycles;
    std::vector<int> z1_qubits;
    std::vector<int> z2_qubits;
    std::vector<uint32_t> plaq_masks;
    std::vector<uint32_t> star_masks;
    double e_shift;
    double w_tot;
    std::vector<double> w_max;
    std::vector<double> cdf;
};

static inline int parity32(uint32_t x) {
    return __builtin_parity(x);
}

void run_generic_mode(const std::string& input_path, double beta, int therm_sweeps, int meas_sweeps, int n_bins, uint64_t seed) {
    std::ifstream fin(input_path);
    if (!fin) {
        std::cerr << "Failed to open generic spec: " << input_path << "\n";
        std::exit(1);
    }
    GenericModel m;
    int n_terms = 0, n_cycles = 0, nz1 = 0, nz2 = 0, np = 0, ns = 0;
    fin >> m.n_qubits >> n_terms >> n_cycles >> nz1 >> nz2 >> np >> ns;
    for (int i = 0; i < n_terms; ++i) {
        double c;
        uint32_t vz, vx;
        std::string kind;
        fin >> c >> vz >> vx >> kind;
        if (vx == 0) {
            uint8_t k = (kind == "star") ? 1 : 2;
            m.diag_ops.push_back({c, vz, vx, k});
        } else {
            uint8_t k = (kind == "plaq") ? 3 : ((kind == "x1") ? 5 : 7);
            m.off_ops.push_back({c, vz, vx, k});
        }
    }
    m.nullspace_cycles.resize(n_cycles);
    for (int i = 0; i < n_cycles; ++i) {
        int len;
        fin >> len;
        m.nullspace_cycles[i].resize(len);
        for (int j = 0; j < len; ++j) fin >> m.nullspace_cycles[i][j];
    }
    m.z1_qubits.resize(nz1);
    for (int i = 0; i < nz1; ++i) fin >> m.z1_qubits[i];
    m.z2_qubits.resize(nz2);
    for (int i = 0; i < nz2; ++i) fin >> m.z2_qubits[i];
    m.plaq_masks.resize(np);
    for (int i = 0; i < np; ++i) fin >> m.plaq_masks[i];
    m.star_masks.resize(ns);
    for (int i = 0; i < ns; ++i) fin >> m.star_masks[i];

    m.e_shift = 0.0;
    m.w_tot = 0.0;
    int n_d = static_cast<int>(m.diag_ops.size());
    int n_o = static_cast<int>(m.off_ops.size());
    int n_all = n_d + n_o;
    m.w_max.resize(n_all);
    m.cdf.resize(n_all);
    for (int i = 0; i < n_d; ++i) {
        double c = m.diag_ops[i].coeff;
        m.e_shift += c;
        m.w_max[i] = 2.0 * c;
        m.w_tot += m.w_max[i];
        m.cdf[i] = m.w_tot;
    }
    for (int i = 0; i < n_o; ++i) {
        double c = m.off_ops[i].coeff;
        m.e_shift += c;
        m.w_max[n_d + i] = c;
        m.w_tot += m.w_max[n_d + i];
        m.cdf[n_d + i] = m.w_tot;
    }

    auto diag_weight = [&](int d_idx, uint32_t state) -> double {
        double c = m.diag_ops[d_idx].coeff;
        return (parity32(m.diag_ops[d_idx].vz & state) == 0) ? (2.0 * c) : 0.0;
    };

    RNG rng(seed);
    uint32_t state_init = 0;
    int M = std::max(32, static_cast<int>(beta * m.w_tot * 1.5) + 16);
    std::vector<int> op_kind(M, 0);
    std::vector<int> op_idx(M, -1);
    int n_occ = 0;

    auto sample_cand = [&]() -> int {
        double r = rng.uniform() * m.w_tot;
        auto it = std::lower_bound(m.cdf.begin(), m.cdf.end(), r);
        int idx = static_cast<int>(it - m.cdf.begin());
        if (idx >= n_all) idx = n_all - 1;
        return idx;
    };

    std::vector<int> ev_t;
    std::vector<uint32_t> ev_st;
    std::vector<int> b_pos;
    std::vector<uint8_t> seg_flip;

    auto do_sweep = [&]() {
        uint32_t st = state_init;
        for (int t = 0; t < M; ++t) {
            if (op_kind[t] == 0) {
                int cidx = sample_cand();
                double wm = m.w_max[cidx];
                double w = (cidx < n_d) ? diag_weight(cidx, st) : wm;
                if (w > 0.0) {
                    double p = (beta * m.w_tot / static_cast<double>(M - n_occ)) * (w / wm);
                    if (p >= 1.0 || rng.uniform() < p) {
                        op_kind[t] = (cidx < n_d) ? 1 : 2;
                        op_idx[t] = (cidx < n_d) ? cidx : (cidx - n_d);
                        ++n_occ;
                    }
                }
            } else if (op_kind[t] == 1 || op_kind[t] == 2) {
                int cidx = (op_kind[t] == 1) ? op_idx[t] : (n_d + op_idx[t]);
                double wm = m.w_max[cidx];
                double w = (op_kind[t] == 1) ? diag_weight(op_idx[t], st) : wm;
                double p = (static_cast<double>(M - n_occ + 1) / (beta * m.w_tot)) * (wm / w);
                if (p >= 1.0 || rng.uniform() < p) {
                    op_kind[t] = 0;
                    op_idx[t] = -1;
                    --n_occ;
                }
            } else {
                st ^= m.off_ops[op_idx[t]].vx;
            }
        }

        ev_t.clear();
        ev_st.clear();
        st = state_init;
        for (int t = 0; t < M; ++t) {
            if (op_kind[t] != 0) {
                ev_t.push_back(t);
                ev_st.push_back(st);
                if (op_kind[t] == 3) st ^= m.off_ops[op_idx[t]].vx;
            }
        }
        int nev = static_cast<int>(ev_t.size());

        for (int b = 0; b < n_o; ++b) {
            uint32_t flip_mask = m.off_ops[b].vx;
            b_pos.clear();
            for (int k = 0; k < nev; ++k) {
                int t = ev_t[k];
                if ((op_kind[t] == 2 || op_kind[t] == 3) && op_idx[t] == b) {
                    b_pos.push_back(k);
                }
            }
            int kb = static_cast<int>(b_pos.size());
            if (kb <= 1) {
                bool ok = true;
                for (int k = 0; k < nev; ++k) {
                    int t = ev_t[k];
                    if (op_kind[t] == 1 && diag_weight(op_idx[t], ev_st[k] ^ flip_mask) == 0.0) {
                        ok = false; break;
                    }
                }
                if (ok && rng.uniform() < 0.5) {
                    state_init ^= flip_mask;
                    for (int k = 0; k < nev; ++k) ev_st[k] ^= flip_mask;
                }
                continue;
            }
            seg_flip.assign(kb, 0);
            for (int s = 0; s < kb; ++s) {
                int k_start = b_pos[s] + 1;
                int k_end = b_pos[(s + 1) % kb];
                bool ok = true;
                if (k_start <= k_end) {
                    for (int k = k_start; k <= k_end; ++k) {
                        int t = ev_t[k];
                        if (op_kind[t] == 1 && diag_weight(op_idx[t], ev_st[k] ^ flip_mask) == 0.0) {
                            ok = false; break;
                        }
                    }
                } else {
                    for (int k = k_start; k < nev; ++k) {
                        int t = ev_t[k];
                        if (op_kind[t] == 1 && diag_weight(op_idx[t], ev_st[k] ^ flip_mask) == 0.0) {
                            ok = false; break;
                        }
                    }
                    if (ok) {
                        for (int k = 0; k <= k_end; ++k) {
                            int t = ev_t[k];
                            if (op_kind[t] == 1 && diag_weight(op_idx[t], ev_st[k] ^ flip_mask) == 0.0) {
                                ok = false; break;
                            }
                        }
                    }
                }
                if (ok && rng.uniform() < 0.5) {
                    seg_flip[s] = 1;
                    if (k_start <= k_end) {
                        for (int k = k_start; k <= k_end; ++k) ev_st[k] ^= flip_mask;
                    } else {
                        state_init ^= flip_mask;
                        for (int k = k_start; k < nev; ++k) ev_st[k] ^= flip_mask;
                        for (int k = 0; k <= k_end; ++k) ev_st[k] ^= flip_mask;
                    }
                }
            }
            for (int s = 0; s < kb; ++s) {
                int s_prev = (s - 1 + kb) % kb;
                if (seg_flip[s_prev] != seg_flip[s]) {
                    int t = ev_t[b_pos[s]];
                    op_kind[t] = (op_kind[t] == 2) ? 3 : 2;
                }
            }
        }

        for (int q = 0; q < m.n_qubits; ++q) {
            uint32_t mask = 1u << q;
            bool ok = true;
            for (int k = 0; k < nev; ++k) {
                int t = ev_t[k];
                if (op_kind[t] == 1 && diag_weight(op_idx[t], ev_st[k] ^ mask) == 0.0) {
                    ok = false; break;
                }
            }
            if (ok && rng.uniform() < 0.5) {
                state_init ^= mask;
                for (int k = 0; k < nev; ++k) ev_st[k] ^= mask;
            }
        }

        for (int c_rep = 0; c_rep < n_cycles * 2; ++c_rep) {
            if (n_cycles == 0 || nev == 0) break;
            const auto& cyc = m.nullspace_cycles[rng.rand_int(n_cycles)];
            int clen = static_cast<int>(cyc.size());
            int k0 = rng.rand_int(nev);
            int W = (rng.uniform() < 0.5) ? nev : std::max(4, nev / 4);
            std::vector<int> chosen_k(clen, -1);
            std::vector<int> chosen_u(clen, -1);
            bool found_all = true;
            for (int ci = 0; ci < clen; ++ci) {
                int b = cyc[ci];
                std::vector<int> cands;
                for (int u = 0; u < W; ++u) {
                    int k = (k0 + u) % nev;
                    int t = ev_t[k];
                    if ((op_kind[t] == 2 || op_kind[t] == 3) && op_idx[t] == b) cands.push_back(u);
                }
                if (cands.empty()) { found_all = false; break; }
                int u = cands[rng.rand_int(static_cast<int>(cands.size()))];
                chosen_u[ci] = u;
                chosen_k[ci] = (k0 + u) % nev;
            }
            if (!found_all) continue;
            std::vector<uint32_t> delta_mask(W + 1, 0);
            for (int ci = 0; ci < clen; ++ci) delta_mask[chosen_u[ci] + 1] ^= m.off_ops[cyc[ci]].vx;
            uint32_t cur_mask = 0;
            bool ok = true;
            for (int u = 0; u < W; ++u) {
                cur_mask ^= delta_mask[u];
                if (cur_mask != 0) {
                    int k = (k0 + u) % nev;
                    int t = ev_t[k];
                    if (op_kind[t] == 1 && diag_weight(op_idx[t], ev_st[k] ^ cur_mask) == 0.0) {
                        ok = false; break;
                    }
                }
            }
            if (!ok) continue;
            cur_mask = 0;
            for (int u = 0; u < W; ++u) {
                cur_mask ^= delta_mask[u];
                if (cur_mask != 0) {
                    int k = (k0 + u) % nev;
                    ev_st[k] ^= cur_mask;
                    if (k == 0) state_init ^= cur_mask;
                }
            }
            for (int ci = 0; ci < clen; ++ci) {
                int t = ev_t[chosen_k[ci]];
                op_kind[t] = (op_kind[t] == 2) ? 3 : 2;
            }
        }
    };

    for (int s = 0; s < therm_sweeps; ++s) {
        do_sweep();
        if (n_occ * 4 > M * 3) {
            int new_M = static_cast<int>(n_occ * 1.5) + 16;
            op_kind.resize(new_M, 0);
            op_idx.resize(new_M, -1);
            M = new_M;
        }
    }

    int bin_size = std::max(1, meas_sweeps / n_bins);
    std::vector<double> bin_E(n_bins, 0.0), bin_n(n_bins, 0.0), bin_n2(n_bins, 0.0);
    std::vector<double> bin_Z1(n_bins, 0.0), bin_Z2(n_bins, 0.0), bin_Bp(n_bins, 0.0), bin_Av(n_bins, 0.0);

    for (int b = 0; b < n_bins; ++b) {
        double s_n = 0.0, s_n2 = 0.0, s_z1 = 0.0, s_z2 = 0.0, s_bp = 0.0, s_av = 0.0;
        for (int s = 0; s < bin_size; ++s) {
            do_sweep();
            double dn = static_cast<double>(n_occ);
            s_n += dn;
            s_n2 += dn * dn;

            int np_off = 0;
            for (int t = 0; t < M; ++t) {
                if (op_kind[t] == 3 && m.off_ops[op_idx[t]].kind == 3) ++np_off;
            }
            s_bp += static_cast<double>(np_off) / (beta * static_cast<double>(np));

            double z1_acc = 0.0, z2_acc = 0.0, av_acc = 0.0;
            if (n_occ == 0) {
                for (int q : m.z1_qubits) z1_acc += (((state_init >> q) & 1) ? -1.0 : 1.0);
                for (int q : m.z2_qubits) z2_acc += (((state_init >> q) & 1) ? -1.0 : 1.0);
                for (uint32_t sm : m.star_masks) av_acc += (parity32(state_init & sm) ? -1.0 : 1.0);
                z1_acc /= nz1; z2_acc /= nz2; av_acc /= ns;
            } else {
                uint32_t st = state_init;
                for (int t = 0; t < M; ++t) {
                    if (op_kind[t] != 0) {
                        double tz1 = 0.0, tz2 = 0.0, tav = 0.0;
                        for (int q : m.z1_qubits) tz1 += (((st >> q) & 1) ? -1.0 : 1.0);
                        for (int q : m.z2_qubits) tz2 += (((st >> q) & 1) ? -1.0 : 1.0);
                        for (uint32_t sm : m.star_masks) tav += (parity32(st & sm) ? -1.0 : 1.0);
                        z1_acc += tz1 / nz1;
                        z2_acc += tz2 / nz2;
                        av_acc += tav / ns;
                        if (op_kind[t] == 3) st ^= m.off_ops[op_idx[t]].vx;
                    }
                }
                z1_acc /= dn; z2_acc /= dn; av_acc /= dn;
            }
            s_z1 += z1_acc; s_z2 += z2_acc; s_av += av_acc;
        }
        double inv_bs = 1.0 / static_cast<double>(bin_size);
        double mn = s_n * inv_bs, mn2 = s_n2 * inv_bs;
        bin_n[b] = mn; bin_n2[b] = mn2;
        bin_E[b] = m.e_shift - mn / beta;
        bin_Z1[b] = s_z1 * inv_bs; bin_Z2[b] = s_z2 * inv_bs;
        bin_Bp[b] = s_bp * inv_bs; bin_Av[b] = s_av * inv_bs;
    }

    auto mean_err = [&](const std::vector<double>& v) -> std::pair<double, double> {
        double mean = std::accumulate(v.begin(), v.end(), 0.0) / n_bins;
        double var = 0.0;
        for (double x : v) var += (x - mean) * (x - mean);
        return {mean, std::sqrt(var / (static_cast<double>(n_bins) * (n_bins - 1)))};
    };

    double tot_n = std::accumulate(bin_n.begin(), bin_n.end(), 0.0);
    double tot_n2 = std::accumulate(bin_n2.begin(), bin_n2.end(), 0.0);
    double mean_n = tot_n / n_bins, mean_n2 = tot_n2 / n_bins;
    double cv_full = mean_n2 - mean_n * mean_n - mean_n;
    double jk_mean = 0.0;
    std::vector<double> cv_jk(n_bins);
    for (int b = 0; b < n_bins; ++b) {
        double jn = (tot_n - bin_n[b]) / (n_bins - 1);
        double jn2 = (tot_n2 - bin_n2[b]) / (n_bins - 1);
        cv_jk[b] = jn2 - jn * jn - jn;
        jk_mean += cv_jk[b];
    }
    jk_mean /= n_bins;
    double cv_var = 0.0;
    for (int b = 0; b < n_bins; ++b) cv_var += (cv_jk[b] - jk_mean) * (cv_jk[b] - jk_mean);
    double cv_err = std::sqrt((static_cast<double>(n_bins - 1) / n_bins) * cv_var);

    auto e_me = mean_err(bin_E), z1_me = mean_err(bin_Z1), z2_me = mean_err(bin_Z2);
    auto bp_me = mean_err(bin_Bp), av_me = mean_err(bin_Av);
    std::cout << std::setprecision(12)
              << "{\"E\":" << e_me.first << ",\"E_err\":" << e_me.second
              << ",\"CV\":" << cv_full << ",\"CV_err\":" << cv_err
              << ",\"Z1\":" << z1_me.first << ",\"Z1_err\":" << z1_me.second
              << ",\"Z2\":" << z2_me.first << ",\"Z2_err\":" << z2_me.second
              << ",\"Bp\":" << bp_me.first << ",\"Bp_err\":" << bp_me.second
              << ",\"Av\":" << av_me.first << ",\"Av_err\":" << av_me.second
              << ",\"sign\":1.0}\n";
}

// ============================================================================
// PART 2: HIGH-SPEED 3D CUBIC LATTICE SSE + PARALLEL TEMPERING IN LAMBDA_1
// ============================================================================

struct Lattice3D {
    int L, Nv, Ne, Np;
    std::vector<int> star_edges;
    std::vector<int> edge_verts;
    std::vector<int> edge_plaqs;
    std::vector<int> plaq_edges;
    std::vector<int> cube_plaqs;
    std::vector<int> cube_edges;
    std::vector<int> wind_lines;
    std::vector<int> dual_sheets;
    int max_R;
    std::vector<std::vector<int>> rect_membranes;
    std::vector<int> plaq_adj;

    inline int vidx(int x, int y, int z) const {
        return (((x + L) % L) * L + ((y + L) % L)) * L + ((z + L) % L);
    }
    inline int eidx(int mu, int x, int y, int z) const { return vidx(x, y, z) * 3 + mu; }
    inline int pidx(int plane, int x, int y, int z) const { return vidx(x, y, z) * 3 + plane; }

    explicit Lattice3D(int L_) : L(L_), Nv(L_ * L_ * L_), Ne(3 * L_ * L_ * L_), Np(3 * L_ * L_ * L_) {
        star_edges.resize(Nv * 6);
        edge_verts.resize(Ne * 2);
        edge_plaqs.assign(Ne * 4, -1);
        plaq_edges.resize(Np * 4);
        cube_plaqs.resize(Nv * 6);
        cube_edges.resize(Nv * 12);

        std::vector<int> ep_cnt(Ne, 0);
        for (int x = 0; x < L; ++x) {
            for (int y = 0; y < L; ++y) {
                for (int z = 0; z < L; ++z) {
                    int v = vidx(x, y, z);
                    star_edges[v * 6 + 0] = eidx(0, x, y, z);
                    star_edges[v * 6 + 1] = eidx(1, x, y, z);
                    star_edges[v * 6 + 2] = eidx(2, x, y, z);
                    star_edges[v * 6 + 3] = eidx(0, x - 1, y, z);
                    star_edges[v * 6 + 4] = eidx(1, x, y - 1, z);
                    star_edges[v * 6 + 5] = eidx(2, x, y, z - 1);

                    for (int mu = 0; mu < 3; ++mu) {
                        int e = eidx(mu, x, y, z);
                        edge_verts[e * 2 + 0] = v;
                        edge_verts[e * 2 + 1] = vidx(x + (mu == 0), y + (mu == 1), z + (mu == 2));
                    }

                    int pxy = pidx(0, x, y, z);
                    plaq_edges[pxy * 4 + 0] = eidx(0, x, y, z);
                    plaq_edges[pxy * 4 + 1] = eidx(1, x + 1, y, z);
                    plaq_edges[pxy * 4 + 2] = eidx(0, x, y + 1, z);
                    plaq_edges[pxy * 4 + 3] = eidx(1, x, y, z);

                    int pxz = pidx(1, x, y, z);
                    plaq_edges[pxz * 4 + 0] = eidx(0, x, y, z);
                    plaq_edges[pxz * 4 + 1] = eidx(2, x + 1, y, z);
                    plaq_edges[pxz * 4 + 2] = eidx(0, x, y, z + 1);
                    plaq_edges[pxz * 4 + 3] = eidx(2, x, y, z);

                    int pyz = pidx(2, x, y, z);
                    plaq_edges[pyz * 4 + 0] = eidx(1, x, y, z);
                    plaq_edges[pyz * 4 + 1] = eidx(2, x, y + 1, z);
                    plaq_edges[pyz * 4 + 2] = eidx(1, x, y, z + 1);
                    plaq_edges[pyz * 4 + 3] = eidx(2, x, y, z);

                    for (int pl : {pxy, pxz, pyz}) {
                        for (int k = 0; k < 4; ++k) {
                            int e = plaq_edges[pl * 4 + k];
                            edge_plaqs[e * 4 + ep_cnt[e]++] = pl;
                        }
                    }

                    int c = v;
                    cube_plaqs[c * 6 + 0] = pidx(0, x, y, z);
                    cube_plaqs[c * 6 + 1] = pidx(0, x, y, z + 1);
                    cube_plaqs[c * 6 + 2] = pidx(1, x, y, z);
                    cube_plaqs[c * 6 + 3] = pidx(1, x, y + 1, z);
                    cube_plaqs[c * 6 + 4] = pidx(2, x, y, z);
                    cube_plaqs[c * 6 + 5] = pidx(2, x + 1, y, z);

                    cube_edges[c * 12 + 0] = eidx(0, x, y, z);
                    cube_edges[c * 12 + 1] = eidx(0, x, y + 1, z);
                    cube_edges[c * 12 + 2] = eidx(0, x, y, z + 1);
                    cube_edges[c * 12 + 3] = eidx(0, x, y + 1, z + 1);
                    cube_edges[c * 12 + 4] = eidx(1, x, y, z);
                    cube_edges[c * 12 + 5] = eidx(1, x + 1, y, z);
                    cube_edges[c * 12 + 6] = eidx(1, x, y, z + 1);
                    cube_edges[c * 12 + 7] = eidx(1, x + 1, y, z + 1);
                    cube_edges[c * 12 + 8] = eidx(2, x, y, z);
                    cube_edges[c * 12 + 9] = eidx(2, x + 1, y, z);
                    cube_edges[c * 12 + 10] = eidx(2, x, y + 1, z);
                    cube_edges[c * 12 + 11] = eidx(2, x + 1, y + 1, z);
                }
            }
        }

        plaq_adj.resize(Np * 12);
        for (int p = 0; p < Np; ++p) {
            int cnt = 0;
            for (int k = 0; k < 4; ++k) {
                int e = plaq_edges[p * 4 + k];
                for (int j = 0; j < 4; ++j) {
                    int pn = edge_plaqs[e * 4 + j];
                    if (pn != p) plaq_adj[p * 12 + cnt++] = pn;
                }
            }
        }

        wind_lines.resize(3 * L * L * L);
        int wl_off = 0;
        for (int a = 0; a < L; ++a)
            for (int b = 0; b < L; ++b)
                for (int c = 0; c < L; ++c) wind_lines[wl_off++] = eidx(0, c, a, b);
        for (int a = 0; a < L; ++a)
            for (int b = 0; b < L; ++b)
                for (int c = 0; c < L; ++c) wind_lines[wl_off++] = eidx(1, a, c, b);
        for (int a = 0; a < L; ++a)
            for (int b = 0; b < L; ++b)
                for (int c = 0; c < L; ++c) wind_lines[wl_off++] = eidx(2, a, b, c);

        dual_sheets.resize(3 * L * L * L);
        int ds_off = 0;
        for (int x = 0; x < L; ++x)
            for (int y = 0; y < L; ++y)
                for (int z = 0; z < L; ++z) dual_sheets[ds_off++] = eidx(0, x, y, z);
        for (int y = 0; y < L; ++y)
            for (int x = 0; x < L; ++x)
                for (int z = 0; z < L; ++z) dual_sheets[ds_off++] = eidx(1, x, y, z);
        for (int z = 0; z < L; ++z)
            for (int x = 0; x < L; ++x)
                for (int y = 0; y < L; ++y) dual_sheets[ds_off++] = eidx(2, x, y, z);

        max_R = std::min(4, L);
        rect_membranes.resize(max_R * max_R);
        for (int r1 = 1; r1 <= max_R; ++r1) {
            for (int r2 = 1; r2 <= max_R; ++r2) {
                auto& lst = rect_membranes[(r1 - 1) * max_R + (r2 - 1)];
                for (int y = 0; y < r1; ++y)
                    for (int z = 0; z < r2; ++z) lst.push_back(eidx(0, 0, y, z));
            }
        }
    }
};

struct Replica {
    double lam1;
    double c_edge;
    double w_edge_table[4];
    double dlogw_f1[4];
    double dlogw_f2[4];
    double dlogw_f12[4];
    double w_max_edge;
    double w_tot;
    double e_shift;
    double block_cdf[5];

    std::vector<int8_t> z1_init;
    std::vector<int8_t> z2_init;
    std::vector<OpEntry> ops;
    int M;
    int n_occ;

    // Reusable per-sweep scratch buffers (zero heap churn)
    std::vector<int8_t> z1_cur, z2_cur, star_cur;
    std::vector<int> ev_t;
    std::vector<uint8_t> ev_state; // 0:(+1,+1), 1:(+1,-1), 2:(-1,+1), 3:(-1,-1)
    std::vector<std::vector<int>> edge_ev;
    std::vector<std::vector<int>> star_ev;
    std::vector<std::vector<int>> plaq_slots;
    std::vector<std::vector<int>> x1_slots;
    std::vector<std::vector<int>> x1x2_slots;
    std::vector<double> seg_dlogw;
    std::vector<uint8_t> seg_flip;
    std::vector<uint8_t> seg_blocked;
    std::vector<int> cands;
    std::vector<int> u_pl;
    int64_t ev_counts[4];

    void init(const Lattice3D& lat, double beta, double h2, double lam1_, double lam2, double J, double g) {
        lam1 = lam1_;
        double vals[4] = {
            h2 + lam1 + g,
            -h2 + lam1 - g,
            h2 - lam1 - g,
            -h2 - lam1 + g
        };
        double minv = std::min({vals[0], vals[1], vals[2], vals[3]});
        c_edge = -minv + 0.05;
        w_max_edge = 0.0;
        for (int i = 0; i < 4; ++i) {
            w_edge_table[i] = c_edge + vals[i];
            if (w_edge_table[i] > w_max_edge) w_max_edge = w_edge_table[i];
        }
        for (int i = 0; i < 4; ++i) {
            dlogw_f1[i] = std::log(w_edge_table[i ^ 2] / w_edge_table[i]);
            dlogw_f2[i] = std::log(w_edge_table[i ^ 1] / w_edge_table[i]);
            dlogw_f12[i] = std::log(w_edge_table[i ^ 3] / w_edge_table[i]);
        }

        double w0 = 2.0 * lat.Nv;
        double w1 = w_max_edge * lat.Ne;
        double w2 = 1.0 * lat.Np;
        double w3 = (lam2 > 0.0) ? (lam2 * lat.Ne) : 0.0;
        double w4 = (J > 0.0) ? (J * lat.Ne) : 0.0;
        w_tot = w0 + w1 + w2 + w3 + w4;
        block_cdf[0] = w0;
        block_cdf[1] = w0 + w1;
        block_cdf[2] = w0 + w1 + w2;
        block_cdf[3] = w0 + w1 + w2 + w3;
        block_cdf[4] = w_tot;

        e_shift = 1.0 * lat.Nv + c_edge * lat.Ne + 1.0 * lat.Np
                + (lam2 > 0.0 ? lam2 * lat.Ne : 0.0)
                + (J > 0.0 ? J * lat.Ne : 0.0);

        z1_init.assign(lat.Ne, 1);
        z2_init.assign(lat.Ne, 1);
        M = std::max(64, static_cast<int>(beta * w_tot * 1.35) + 32);
        ops.assign(M, OpEntry{OP_ID, -1});
        n_occ = 0;

        z1_cur.resize(lat.Ne);
        z2_cur.resize(lat.Ne);
        star_cur.resize(lat.Nv);
        edge_ev.resize(lat.Ne);
        star_ev.resize(lat.Nv);
        plaq_slots.resize(lat.Np);
        x1_slots.resize(lat.Ne);
        x1x2_slots.resize(lat.Ne);
        u_pl.resize(lat.L * lat.L);
    }

    inline uint8_t state_code(int8_t z1, int8_t z2) const {
        return static_cast<uint8_t>(((z1 < 0) ? 2 : 0) + ((z2 < 0) ? 1 : 0));
    }
};

// Fast binary-search iteration over sorted slot list in circular window [t0, t0+W) mod M
template <typename Callback>
inline void for_each_in_window(const std::vector<int>& slots, int t0, int W, int M, Callback&& cb) {
    if (slots.empty()) return;
    if (t0 + W <= M) {
        auto it = std::lower_bound(slots.begin(), slots.end(), t0);
        auto end = slots.end();
        for (; it != end && *it < t0 + W; ++it) {
            cb(*it - t0);
        }
    } else {
        int lim = t0 + W - M;
        auto it = std::lower_bound(slots.begin(), slots.end(), t0);
        for (; it != slots.end(); ++it) {
            cb(*it - t0);
        }
        for (auto it2 = slots.begin(); it2 != slots.end() && *it2 < lim; ++it2) {
            cb(*it2 + M - t0);
        }
    }
}

template <typename Callback>
inline void for_each_ev_in_window(
    const std::vector<int>& ev_list, const std::vector<int>& ev_t,
    int t0, int W, int M, Callback&& cb
) {
    if (ev_list.empty()) return;
    auto cmp = [&](int evk, int val) { return ev_t[evk] < val; };
    if (t0 + W <= M) {
        auto it = std::lower_bound(ev_list.begin(), ev_list.end(), t0, cmp);
        for (; it != ev_list.end() && ev_t[*it] < t0 + W; ++it) {
            cb(*it, ev_t[*it] - t0);
        }
    } else {
        int lim = t0 + W - M;
        auto it = std::lower_bound(ev_list.begin(), ev_list.end(), t0, cmp);
        for (; it != ev_list.end(); ++it) {
            cb(*it, ev_t[*it] - t0);
        }
        for (auto it2 = ev_list.begin(); it2 != ev_list.end() && ev_t[*it2] < lim; ++it2) {
            cb(*it2, ev_t[*it2] + M - t0);
        }
    }
}

void sweep_replica(
    Replica& rep, const Lattice3D& lat, RNG& rng,
    double beta, double lam2, double J, bool do_extra_global
) {
    int M = rep.M;
    int Nv = lat.Nv, Ne = lat.Ne, Np = lat.Np;

    std::copy(rep.z1_init.begin(), rep.z1_init.end(), rep.z1_cur.begin());
    std::copy(rep.z2_init.begin(), rep.z2_init.end(), rep.z2_cur.begin());
    for (int v = 0; v < Nv; ++v) {
        int s = 1;
        for (int k = 0; k < 6; ++k) s *= rep.z1_cur[lat.star_edges[v * 6 + k]];
        rep.star_cur[v] = static_cast<int8_t>(s);
    }

    // 1. Diagonal Update
    for (int t = 0; t < M; ++t) {
        OpEntry& op = rep.ops[t];
        if (op.type == OP_ID) {
            double r = rng.uniform() * rep.w_tot;
            if (r < rep.block_cdf[0]) {
                int v = rng.rand_int(Nv);
                if (rep.star_cur[v] == 1) {
                    double p = beta * rep.w_tot / static_cast<double>(M - rep.n_occ);
                    if (p >= 1.0 || rng.uniform() < p) {
                        op = OpEntry{OP_STAR, v};
                        ++rep.n_occ;
                    }
                }
            } else if (r < rep.block_cdf[1]) {
                int e = rng.rand_int(Ne);
                double w = rep.w_edge_table[rep.state_code(rep.z1_cur[e], rep.z2_cur[e])];
                double p = (beta * rep.w_tot / static_cast<double>(M - rep.n_occ)) * (w / rep.w_max_edge);
                if (p >= 1.0 || rng.uniform() < p) {
                    op = OpEntry{OP_EDGE_DIAG, e};
                    ++rep.n_occ;
                }
            } else if (r < rep.block_cdf[2]) {
                int pl = rng.rand_int(Np);
                double p = beta * rep.w_tot / static_cast<double>(M - rep.n_occ);
                if (p >= 1.0 || rng.uniform() < p) {
                    op = OpEntry{OP_PLAQ_DIAG, pl};
                    ++rep.n_occ;
                }
            } else if (r < rep.block_cdf[3]) {
                int e = rng.rand_int(Ne);
                double p = beta * rep.w_tot / static_cast<double>(M - rep.n_occ);
                if (p >= 1.0 || rng.uniform() < p) {
                    op = OpEntry{OP_X1_DIAG, e};
                    ++rep.n_occ;
                }
            } else {
                int e = rng.rand_int(Ne);
                double p = beta * rep.w_tot / static_cast<double>(M - rep.n_occ);
                if (p >= 1.0 || rng.uniform() < p) {
                    op = OpEntry{OP_X1X2_DIAG, e};
                    ++rep.n_occ;
                }
            }
        } else if (is_diag(op.type)) {
            double p;
            if (op.type == OP_EDGE_DIAG) {
                int e = op.idx;
                double w = rep.w_edge_table[rep.state_code(rep.z1_cur[e], rep.z2_cur[e])];
                p = (static_cast<double>(M - rep.n_occ + 1) / (beta * rep.w_tot)) * (rep.w_max_edge / w);
            } else {
                p = static_cast<double>(M - rep.n_occ + 1) / (beta * rep.w_tot);
            }
            if (p >= 1.0 || rng.uniform() < p) {
                op = OpEntry{OP_ID, -1};
                --rep.n_occ;
            }
        } else {
            if (op.type == OP_PLAQ_OFF) {
                const int* pe = &lat.plaq_edges[op.idx * 4];
                for (int k = 0; k < 4; ++k) rep.z1_cur[pe[k]] *= -1;
            } else if (op.type == OP_X1_OFF) {
                int e = op.idx;
                rep.z1_cur[e] *= -1;
                rep.star_cur[lat.edge_verts[e * 2 + 0]] *= -1;
                rep.star_cur[lat.edge_verts[e * 2 + 1]] *= -1;
            } else if (op.type == OP_X1X2_OFF) {
                int e = op.idx;
                rep.z1_cur[e] *= -1;
                rep.z2_cur[e] *= -1;
                rep.star_cur[lat.edge_verts[e * 2 + 0]] *= -1;
                rep.star_cur[lat.edge_verts[e * 2 + 1]] *= -1;
            }
        }
    }

    // 2. Build sparse per-object event index lists
    rep.ev_t.clear();
    rep.ev_state.clear();
    for (int e = 0; e < Ne; ++e) {
        rep.edge_ev[e].clear();
        rep.x1_slots[e].clear();
        rep.x1x2_slots[e].clear();
    }
    for (int v = 0; v < Nv; ++v) rep.star_ev[v].clear();
    for (int p = 0; p < Np; ++p) rep.plaq_slots[p].clear();

    std::copy(rep.z1_init.begin(), rep.z1_init.end(), rep.z1_cur.begin());
    std::copy(rep.z2_init.begin(), rep.z2_init.end(), rep.z2_cur.begin());
    int n_plaq_total = 0;
    for (int t = 0; t < M; ++t) {
        const OpEntry& op = rep.ops[t];
        if (op.type == OP_ID) continue;
        if (op.type == OP_EDGE_DIAG) {
            int k = static_cast<int>(rep.ev_t.size());
            int e = op.idx;
            rep.ev_t.push_back(t);
            rep.ev_state.push_back(rep.state_code(rep.z1_cur[e], rep.z2_cur[e]));
            rep.edge_ev[e].push_back(k);
        } else if (op.type == OP_STAR) {
            rep.star_ev[op.idx].push_back(t);
        } else if (op.type == OP_PLAQ_DIAG || op.type == OP_PLAQ_OFF) {
            rep.plaq_slots[op.idx].push_back(t);
            ++n_plaq_total;
            if (op.type == OP_PLAQ_OFF) {
                const int* pe = &lat.plaq_edges[op.idx * 4];
                for (int k = 0; k < 4; ++k) rep.z1_cur[pe[k]] *= -1;
            }
        } else if (op.type == OP_X1_DIAG || op.type == OP_X1_OFF) {
            rep.x1_slots[op.idx].push_back(t);
            if (op.type == OP_X1_OFF) rep.z1_cur[op.idx] *= -1;
        } else if (op.type == OP_X1X2_DIAG || op.type == OP_X1X2_OFF) {
            rep.x1x2_slots[op.idx].push_back(t);
            if (op.type == OP_X1X2_OFF) {
                rep.z1_cur[op.idx] *= -1;
                rep.z2_cur[op.idx] *= -1;
            }
        }
    }

    // 3. Plaquette Segment Heat-Bath Sweep (all Np plaquettes)
    for (int p = 0; p < Np; ++p) {
        const int* pe = &lat.plaq_edges[p * 4];
        const auto& pslots = rep.plaq_slots[p];
        int kp = static_cast<int>(pslots.size());
        if (kp <= 1) {
            double dlogw = 0.0;
            for (int k = 0; k < 4; ++k) {
                for (int evk : rep.edge_ev[pe[k]]) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
            }
            if (rng.uniform() < heatbath_prob(dlogw)) {
                for (int k = 0; k < 4; ++k) {
                    int e = pe[k];
                    rep.z1_init[e] *= -1;
                    for (int evk : rep.edge_ev[e]) rep.ev_state[evk] ^= 2;
                }
            }
            continue;
        }
        rep.seg_dlogw.assign(kp, 0.0);
        for (int k = 0; k < 4; ++k) {
            const auto& elist = rep.edge_ev[pe[k]];
            int si = 0;
            for (int evk : elist) {
                int t = rep.ev_t[evk];
                while (si < kp && pslots[si] < t) ++si;
                int seg = (si == 0) ? (kp - 1) : (si - 1);
                rep.seg_dlogw[seg] += rep.dlogw_f1[rep.ev_state[evk]];
            }
        }
        rep.seg_flip.assign(kp, 0);
        for (int s = 0; s < kp; ++s) {
            if (rng.uniform() < heatbath_prob(rep.seg_dlogw[s])) rep.seg_flip[s] = 1;
        }
        if (rep.seg_flip[kp - 1]) {
            for (int k = 0; k < 4; ++k) rep.z1_init[pe[k]] *= -1;
        }
        for (int k = 0; k < 4; ++k) {
            const auto& elist = rep.edge_ev[pe[k]];
            int si = 0;
            for (int evk : elist) {
                int t = rep.ev_t[evk];
                while (si < kp && pslots[si] < t) ++si;
                int seg = (si == 0) ? (kp - 1) : (si - 1);
                if (rep.seg_flip[seg]) rep.ev_state[evk] ^= 2;
            }
        }
        for (int s = 0; s < kp; ++s) {
            int sprev = (s == 0) ? (kp - 1) : (s - 1);
            if (rep.seg_flip[sprev] != rep.seg_flip[s]) {
                int t = pslots[s];
                rep.ops[t].type = (rep.ops[t].type == OP_PLAQ_DIAG) ? OP_PLAQ_OFF : OP_PLAQ_DIAG;
            }
        }
    }

    // 4. Compact-Window Cube 6-face parity update using O(log n) lower_bound
    double avg_kp = static_cast<double>(n_plaq_total) / static_cast<double>(Np);
    int W_cube = (avg_kp > 0.5) ? std::min(M, std::max(16, static_cast<int>(3.5 * M / avg_kp))) : M;
    static const int e2f[12][2] = {
        {0,2}, {0,3}, {1,2}, {1,3},
        {0,4}, {0,5}, {1,4}, {1,5},
        {2,4}, {2,5}, {3,4}, {3,5}
    };
    for (int ctr = 0; ctr < Nv; ++ctr) {
        int c = rng.rand_int(Nv);
        int t0 = rng.rand_int(M);
        int chosen_t[6], chosen_u[6];
        bool ok = true;
        for (int fi = 0; fi < 6; ++fi) {
            int p = lat.cube_plaqs[c * 6 + fi];
            rep.cands.clear();
            for_each_in_window(rep.plaq_slots[p], t0, W_cube, M, [&](int u) {
                rep.cands.push_back(u);
            });
            if (rep.cands.empty()) { ok = false; break; }
            int u = rep.cands[rng.rand_int(static_cast<int>(rep.cands.size()))];
            chosen_u[fi] = u;
            chosen_t[fi] = (t0 + u) % M;
        }
        if (!ok) continue;

        double dlogw = 0.0;
        int u_lo[12], u_hi[12];
        for (int ek = 0; ek < 12; ++ek) {
            int ua = chosen_u[e2f[ek][0]], ub = chosen_u[e2f[ek][1]];
            u_lo[ek] = std::min(ua, ub);
            u_hi[ek] = std::max(ua, ub);
            if (u_lo[ek] == u_hi[ek]) continue;
            int e = lat.cube_edges[c * 12 + ek];
            for_each_ev_in_window(rep.edge_ev[e], rep.ev_t, t0, W_cube, M, [&](int evk, int u) {
                if (u > u_lo[ek] && u <= u_hi[ek]) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
            });
        }
        if (dlogw >= 0.0 || rng.uniform() < std::exp(dlogw)) {
            int u0 = (M - t0) % M;
            for (int ek = 0; ek < 12; ++ek) {
                if (u_lo[ek] == u_hi[ek]) continue;
                int e = lat.cube_edges[c * 12 + ek];
                if (u_lo[ek] < u0 && u0 <= u_hi[ek]) rep.z1_init[e] *= -1;
                for_each_ev_in_window(rep.edge_ev[e], rep.ev_t, t0, W_cube, M, [&](int evk, int u) {
                    if (u > u_lo[ek] && u <= u_hi[ek]) rep.ev_state[evk] ^= 2;
                });
            }
            for (int fi = 0; fi < 6; ++fi) {
                int t = chosen_t[fi];
                rep.ops[t].type = (rep.ops[t].type == OP_PLAQ_DIAG) ? OP_PLAQ_OFF : OP_PLAQ_DIAG;
            }
        }
    }

    // 5. X1 Segment Heat-Bath + Hybrid 5-operator update (when lam2 > 0)
    if (lam2 > 0.0) {
        for (int e = 0; e < Ne; ++e) {
            const auto& xslots = rep.x1_slots[e];
            int kx = static_cast<int>(xslots.size());
            int v0 = lat.edge_verts[e * 2 + 0], v1 = lat.edge_verts[e * 2 + 1];
            const auto& s0 = rep.star_ev[v0];
            const auto& s1 = rep.star_ev[v1];
            if (kx <= 1) {
                if (!s0.empty() || !s1.empty()) continue;
                double dlogw = 0.0;
                for (int evk : rep.edge_ev[e]) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
                if (rng.uniform() < heatbath_prob(dlogw)) {
                    rep.z1_init[e] *= -1;
                    for (int evk : rep.edge_ev[e]) rep.ev_state[evk] ^= 2;
                }
                continue;
            }
            rep.seg_blocked.assign(kx, 0);
            auto mark_blocked = [&](const std::vector<int>& slist) {
                int si = 0;
                for (int ts : slist) {
                    while (si < kx && xslots[si] < ts) ++si;
                    rep.seg_blocked[(si == 0) ? (kx - 1) : (si - 1)] = 1;
                }
            };
            mark_blocked(s0);
            mark_blocked(s1);

            rep.seg_dlogw.assign(kx, 0.0);
            int si = 0;
            for (int evk : rep.edge_ev[e]) {
                int t = rep.ev_t[evk];
                while (si < kx && xslots[si] < t) ++si;
                int seg = (si == 0) ? (kx - 1) : (si - 1);
                if (!rep.seg_blocked[seg]) rep.seg_dlogw[seg] += rep.dlogw_f1[rep.ev_state[evk]];
            }
            rep.seg_flip.assign(kx, 0);
            for (int s = 0; s < kx; ++s) {
                if (!rep.seg_blocked[s] && rng.uniform() < heatbath_prob(rep.seg_dlogw[s])) rep.seg_flip[s] = 1;
            }
            if (rep.seg_flip[kx - 1]) rep.z1_init[e] *= -1;
            si = 0;
            for (int evk : rep.edge_ev[e]) {
                int t = rep.ev_t[evk];
                while (si < kx && xslots[si] < t) ++si;
                if (rep.seg_flip[(si == 0) ? (kx - 1) : (si - 1)]) rep.ev_state[evk] ^= 2;
            }
            for (int s = 0; s < kx; ++s) {
                int sprev = (s == 0) ? (kx - 1) : (s - 1);
                if (rep.seg_flip[sprev] != rep.seg_flip[s]) {
                    int t = xslots[s];
                    rep.ops[t].type = (rep.ops[t].type == OP_X1_DIAG) ? OP_X1_OFF : OP_X1_DIAG;
                }
            }
        }

        int W_hyb = std::min(M, std::max(16, static_cast<int>(2.0 * M / std::max(1.0, beta * lam2))));
        for (int p = 0; p < Np; ++p) {
            int t0 = rng.rand_int(M);
            rep.cands.clear();
            for_each_in_window(rep.plaq_slots[p], t0, W_hyb, M, [&](int u) {
                rep.cands.push_back(u);
            });
            if (rep.cands.empty()) continue;
            int u_p = rep.cands[rng.rand_int(static_cast<int>(rep.cands.size()))];
            int t_p = (t0 + u_p) % M;

            const int* pe = &lat.plaq_edges[p * 4];
            int u_e[4], t_e[4];
            bool ok = true;
            for (int k = 0; k < 4; ++k) {
                rep.cands.clear();
                for_each_in_window(rep.x1_slots[pe[k]], t0, W_hyb, M, [&](int u) {
                    rep.cands.push_back(u);
                });
                if (rep.cands.empty()) { ok = false; break; }
                u_e[k] = rep.cands[rng.rand_int(static_cast<int>(rep.cands.size()))];
                t_e[k] = (t0 + u_e[k]) % M;
            }
            if (!ok) continue;

            double dlogw = 0.0;
            for (int k = 0; k < 4 && ok; ++k) {
                int e = pe[k];
                int ulo = std::min(u_p, u_e[k]), uhi = std::max(u_p, u_e[k]);
                if (ulo == uhi) continue;
                int v0 = lat.edge_verts[e * 2 + 0], v1 = lat.edge_verts[e * 2 + 1];
                for_each_in_window(rep.star_ev[v0], t0, W_hyb, M, [&](int u) {
                    if (u > ulo && u <= uhi) ok = false;
                });
                if (!ok) break;
                for_each_in_window(rep.star_ev[v1], t0, W_hyb, M, [&](int u) {
                    if (u > ulo && u <= uhi) ok = false;
                });
                if (!ok) break;
                for_each_ev_in_window(rep.edge_ev[e], rep.ev_t, t0, W_hyb, M, [&](int evk, int u) {
                    if (u > ulo && u <= uhi) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
                });
            }
            if (!ok) continue;
            if (dlogw >= 0.0 || rng.uniform() < std::exp(dlogw)) {
                int u0 = (M - t0) % M;
                for (int k = 0; k < 4; ++k) {
                    int e = pe[k];
                    int ulo = std::min(u_p, u_e[k]), uhi = std::max(u_p, u_e[k]);
                    if (ulo == uhi) continue;
                    if (ulo < u0 && u0 <= uhi) rep.z1_init[e] *= -1;
                    for_each_ev_in_window(rep.edge_ev[e], rep.ev_t, t0, W_hyb, M, [&](int evk, int u) {
                        if (u > ulo && u <= uhi) rep.ev_state[evk] ^= 2;
                    });
                }
                rep.ops[t_p].type = (rep.ops[t_p].type == OP_PLAQ_DIAG) ? OP_PLAQ_OFF : OP_PLAQ_DIAG;
                for (int k = 0; k < 4; ++k) {
                    int t = t_e[k];
                    rep.ops[t].type = (rep.ops[t].type == OP_X1_DIAG) ? OP_X1_OFF : OP_X1_DIAG;
                }
            }
        }
    }

    // 6. X1X2 Segment Heat-Bath (when J > 0)
    if (J > 0.0) {
        for (int e = 0; e < Ne; ++e) {
            const auto& jslots = rep.x1x2_slots[e];
            int kj = static_cast<int>(jslots.size());
            int v0 = lat.edge_verts[e * 2 + 0], v1 = lat.edge_verts[e * 2 + 1];
            const auto& s0 = rep.star_ev[v0];
            const auto& s1 = rep.star_ev[v1];
            if (kj <= 1) {
                if (!s0.empty() || !s1.empty()) continue;
                double dlogw = 0.0;
                for (int evk : rep.edge_ev[e]) dlogw += rep.dlogw_f12[rep.ev_state[evk]];
                if (rng.uniform() < heatbath_prob(dlogw)) {
                    rep.z1_init[e] *= -1;
                    rep.z2_init[e] *= -1;
                    for (int evk : rep.edge_ev[e]) rep.ev_state[evk] ^= 3;
                }
                continue;
            }
            rep.seg_blocked.assign(kj, 0);
            auto mark_blocked = [&](const std::vector<int>& slist) {
                int si = 0;
                for (int ts : slist) {
                    while (si < kj && jslots[si] < ts) ++si;
                    rep.seg_blocked[(si == 0) ? (kj - 1) : (si - 1)] = 1;
                }
            };
            mark_blocked(s0);
            mark_blocked(s1);

            rep.seg_dlogw.assign(kj, 0.0);
            int si = 0;
            for (int evk : rep.edge_ev[e]) {
                int t = rep.ev_t[evk];
                while (si < kj && jslots[si] < t) ++si;
                int seg = (si == 0) ? (kj - 1) : (si - 1);
                if (!rep.seg_blocked[seg]) rep.seg_dlogw[seg] += rep.dlogw_f12[rep.ev_state[evk]];
            }
            rep.seg_flip.assign(kj, 0);
            for (int s = 0; s < kj; ++s) {
                if (!rep.seg_blocked[s] && rng.uniform() < heatbath_prob(rep.seg_dlogw[s])) rep.seg_flip[s] = 1;
            }
            if (rep.seg_flip[kj - 1]) {
                rep.z1_init[e] *= -1;
                rep.z2_init[e] *= -1;
            }
            si = 0;
            for (int evk : rep.edge_ev[e]) {
                int t = rep.ev_t[evk];
                while (si < kj && jslots[si] < t) ++si;
                if (rep.seg_flip[(si == 0) ? (kj - 1) : (si - 1)]) rep.ev_state[evk] ^= 3;
            }
            for (int s = 0; s < kj; ++s) {
                int sprev = (s == 0) ? (kj - 1) : (s - 1);
                if (rep.seg_flip[sprev] != rep.seg_flip[s]) {
                    int t = jslots[s];
                    rep.ops[t].type = (rep.ops[t].type == OP_X1X2_DIAG) ? OP_X1X2_OFF : OP_X1X2_DIAG;
                }
            }
        }
    }

    // 7. Global-in-tau Z2 single-edge Heat-Bath
    for (int e = 0; e < Ne; ++e) {
        double dlogw = 0.0;
        for (int evk : rep.edge_ev[e]) dlogw += rep.dlogw_f2[rep.ev_state[evk]];
        if (rng.uniform() < heatbath_prob(dlogw)) {
            rep.z2_init[e] *= -1;
            for (int evk : rep.edge_ev[e]) rep.ev_state[evk] ^= 1;
        }
    }

    // 7b. Global-in-tau single-edge Z1 Heat-Bath when endpoint stars have 0 star events
    for (int e = 0; e < Ne; ++e) {
        int v0 = lat.edge_verts[e * 2 + 0], v1 = lat.edge_verts[e * 2 + 1];
        if (!rep.star_ev[v0].empty() || !rep.star_ev[v1].empty()) continue;
        double dlogw = 0.0;
        for (int evk : rep.edge_ev[e]) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
        if (rng.uniform() < heatbath_prob(dlogw)) {
            rep.z1_init[e] *= -1;
            for (int evk : rep.edge_ev[e]) rep.ev_state[evk] ^= 2;
        }
    }

    // 8. Global-in-tau topological winding line updates + 2-torus sheet updates
    if (do_extra_global) {
        int L = lat.L;
        int n_lines = 3 * L * L;
        for (int li = 0; li < n_lines; ++li) {
            const int* line = &lat.wind_lines[li * L];
            double dlogw = 0.0;
            for (int i = 0; i < L; ++i) {
                for (int evk : rep.edge_ev[line[i]]) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
            }
            if (dlogw >= 0.0 || rng.uniform() < std::exp(dlogw)) {
                for (int i = 0; i < L; ++i) {
                    int e = line[i];
                    rep.z1_init[e] *= -1;
                    for (int evk : rep.edge_ev[e]) rep.ev_state[evk] ^= 2;
                }
            }
        }

        // 8b. 2-torus plaquette sheet update
        for (int ax = 0; ax < 3; ++ax) {
            int t0 = rng.rand_int(M);
            bool ok = true;
            for (int a = 0; a < L && ok; ++a) {
                for (int b = 0; b < L; ++b) {
                    int p = (ax == 0) ? lat.pidx(0, a, b, 0)
                          : (ax == 1) ? lat.pidx(1, a, 0, b)
                                      : lat.pidx(2, 0, a, b);
                    rep.cands.clear();
                    for_each_in_window(rep.plaq_slots[p], t0, W_cube, M, [&](int u) {
                        rep.cands.push_back(u);
                    });
                    if (rep.cands.empty()) { ok = false; break; }
                    rep.u_pl[a * L + b] = rep.cands[rng.rand_int(static_cast<int>(rep.cands.size()))];
                }
            }
            if (!ok) continue;
            double dlogw = 0.0;
            for (int a = 0; a < L; ++a) {
                for (int b = 0; b < L; ++b) {
                    int u_cur = rep.u_pl[a * L + b];
                    int u_bm = rep.u_pl[a * L + ((b - 1 + L) % L)];
                    int u_am = rep.u_pl[((a - 1 + L) % L) * L + b];
                    int eA = (ax == 0) ? lat.eidx(0, a, b, 0) : ((ax == 1) ? lat.eidx(0, a, 0, b) : lat.eidx(1, 0, a, b));
                    int eB = (ax == 0) ? lat.eidx(1, a, b, 0) : ((ax == 1) ? lat.eidx(2, a, 0, b) : lat.eidx(2, 0, a, b));
                    int loA = std::min(u_cur, u_bm), hiA = std::max(u_cur, u_bm);
                    int loB = std::min(u_cur, u_am), hiB = std::max(u_cur, u_am);
                    if (loA != hiA) {
                        for_each_ev_in_window(rep.edge_ev[eA], rep.ev_t, t0, W_cube, M, [&](int evk, int u) {
                            if (u > loA && u <= hiA) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
                        });
                    }
                    if (loB != hiB) {
                        for_each_ev_in_window(rep.edge_ev[eB], rep.ev_t, t0, W_cube, M, [&](int evk, int u) {
                            if (u > loB && u <= hiB) dlogw += rep.dlogw_f1[rep.ev_state[evk]];
                        });
                    }
                }
            }
            if (dlogw >= 0.0 || rng.uniform() < std::exp(dlogw)) {
                int u0 = (M - t0) % M;
                for (int a = 0; a < L; ++a) {
                    for (int b = 0; b < L; ++b) {
                        int u_cur = rep.u_pl[a * L + b];
                        int u_bm = rep.u_pl[a * L + ((b - 1 + L) % L)];
                        int u_am = rep.u_pl[((a - 1 + L) % L) * L + b];
                        int eA = (ax == 0) ? lat.eidx(0, a, b, 0) : ((ax == 1) ? lat.eidx(0, a, 0, b) : lat.eidx(1, 0, a, b));
                        int eB = (ax == 0) ? lat.eidx(1, a, b, 0) : ((ax == 1) ? lat.eidx(2, a, 0, b) : lat.eidx(2, 0, a, b));
                        int loA = std::min(u_cur, u_bm), hiA = std::max(u_cur, u_bm);
                        int loB = std::min(u_cur, u_am), hiB = std::max(u_cur, u_am);
                        if (loA != hiA) {
                            if (loA < u0 && u0 <= hiA) rep.z1_init[eA] *= -1;
                            for_each_ev_in_window(rep.edge_ev[eA], rep.ev_t, t0, W_cube, M, [&](int evk, int u) {
                                if (u > loA && u <= hiA) rep.ev_state[evk] ^= 2;
                            });
                        }
                        if (loB != hiB) {
                            if (loB < u0 && u0 <= hiB) rep.z1_init[eB] *= -1;
                            for_each_ev_in_window(rep.edge_ev[eB], rep.ev_t, t0, W_cube, M, [&](int evk, int u) {
                                if (u > loB && u <= hiB) rep.ev_state[evk] ^= 2;
                            });
                        }
                        int t = (t0 + u_cur) % M;
                        rep.ops[t].type = (rep.ops[t].type == OP_PLAQ_DIAG) ? OP_PLAQ_OFF : OP_PLAQ_DIAG;
                    }
                }
            }
        }
    }
    // 9. Update cached O(1) edge_state counts for PT swaps
    rep.ev_counts[0] = rep.ev_counts[1] = rep.ev_counts[2] = rep.ev_counts[3] = 0;
    for (uint8_t sc : rep.ev_state) ++rep.ev_counts[sc];
}

void run_lattice3d_mode(
    int L, double beta, double h2, double lam2, double J, double g,
    const std::vector<double>& lam1_grid,
    int therm_sweeps, int meas_sweeps, int n_bins, uint64_t seed,
    const std::string& out_csv, int init_mode = 2
) {
    Lattice3D lat(L);
    int R = static_cast<int>(lam1_grid.size());
    std::vector<Replica> reps(R);
    RNG rng(seed);
    for (int r = 0; r < R; ++r) {
        reps[r].init(lat, beta, h2, lam1_grid[r], lam2, J, g);
        bool make_deconf = (init_mode == 1) || (init_mode == 2 && r < R / 2);
        if (make_deconf) {
            // Apply random plaquette flips and random non-contractible winding flips
            // to start deep in the A_v=+1 deconfined loop-gas manifold with mixed winding
            for (int p = 0; p < lat.Np; ++p) {
                if (rng.uniform() < 0.5) {
                    const int* pe = &lat.plaq_edges[p * 4];
                    for (int k = 0; k < 4; ++k) reps[r].z1_init[pe[k]] *= -1;
                }
            }
            for (int ax = 0; ax < 3; ++ax) {
                if (rng.uniform() < 0.5) {
                    int li = ax * L * L;
                    for (int i = 0; i < L; ++i) reps[r].z1_init[lat.wind_lines[li * L + i]] *= -1;
                }
            }
        }
    }

    // Precompute PT pair dlogw tables: swap_dlogw[r][code] = log(w_{r+1}(code) / w_r(code))
    std::vector<std::array<double, 4>> pt_dlogw_fwd(std::max(0, R - 1));
    for (int r = 0; r + 1 < R; ++r) {
        for (int c = 0; c < 4; ++c) {
            pt_dlogw_fwd[r][c] = std::log(reps[r + 1].w_edge_table[c] / reps[r].w_edge_table[c]);
        }
    }

    std::vector<int8_t> z1(lat.Ne), z2(lat.Ne), st_v(lat.Nv);
    int pt_attempts = 0, pt_accepts = 0;

    auto do_pt_swaps = [&](int parity) {
        for (int r = parity; r + 1 < R; r += 2) {
            Replica& A = reps[r];
            Replica& B = reps[r + 1];
            const auto& fwd = pt_dlogw_fwd[r];
            double dl = 0.0;
            for (int c = 0; c < 4; ++c) {
                dl += static_cast<double>(A.ev_counts[c] - B.ev_counts[c]) * fwd[c];
            }
            ++pt_attempts;
            if (dl >= 0.0 || rng.uniform() < std::exp(dl)) {
                ++pt_accepts;
                std::swap(A.z1_init, B.z1_init);
                std::swap(A.z2_init, B.z2_init);
                std::swap(A.ops, B.ops);
                std::swap(A.M, B.M);
                std::swap(A.n_occ, B.n_occ);
                for (int c = 0; c < 4; ++c) std::swap(A.ev_counts[c], B.ev_counts[c]);
            }
        }
    };

    for (int s = 0; s < therm_sweeps; ++s) {
        for (int r = 0; r < R; ++r) {
            sweep_replica(reps[r], lat, rng, beta, lam2, J, true);
            if (reps[r].n_occ * 4 > reps[r].M * 3) {
                int new_M = static_cast<int>(reps[r].n_occ * 1.4) + 32;
                reps[r].ops.resize(new_M, OpEntry{OP_ID, -1});
                reps[r].M = new_M;
            }
        }
        if (R > 1) {
            do_pt_swaps(s & 1);
            do_pt_swaps((s + 1) & 1);
        }
    }
    pt_attempts = 0;
    pt_accepts = 0;

    int bin_size = std::max(1, meas_sweeps / n_bins);
    int n_rect = lat.max_R * lat.max_R;
    struct BinObs {
        std::vector<double> n, n2, Z1, Z2, Av, Bp, noff, noff2;
        std::vector<double> chiZ, M_torus, M2_torus, absM_torus, W2x1;
        std::vector<std::vector<double>> M_rect;
        void init(int nb, int nr) {
            n.assign(nb, 0.0); n2.assign(nb, 0.0);
            Z1.assign(nb, 0.0); Z2.assign(nb, 0.0);
            Av.assign(nb, 0.0); Bp.assign(nb, 0.0);
            noff.assign(nb, 0.0); noff2.assign(nb, 0.0);
            chiZ.assign(nb, 0.0);
            M_torus.assign(nb, 0.0); M2_torus.assign(nb, 0.0); absM_torus.assign(nb, 0.0);
            W2x1.assign(nb, 0.0);
            M_rect.assign(nr, std::vector<double>(nb, 0.0));
        }
    };
    std::vector<BinObs> obs(R);
    for (int r = 0; r < R; ++r) obs[r].init(n_bins, n_rect);

    const std::vector<int>& adj_map = lat.plaq_adj;

    for (int b = 0; b < n_bins; ++b) {
        for (int s = 0; s < bin_size; ++s) {
            for (int r = 0; r < R; ++r) {
                sweep_replica(reps[r], lat, rng, beta, lam2, J, (s % 2 == 0));
            }
            if (R > 1) {
            do_pt_swaps(s & 1);
            do_pt_swaps((s + 1) & 1);
        }

            for (int r = 0; r < R; ++r) {
                Replica& rep = reps[r];
                double dn = static_cast<double>(rep.n_occ);
                obs[r].n[b] += dn;
                obs[r].n2[b] += dn * dn;

                std::copy(rep.z1_init.begin(), rep.z1_init.end(), z1.begin());
                std::copy(rep.z2_init.begin(), rep.z2_init.end(), z2.begin());

                int sum_z1 = 0, sum_z2 = 0;
                for (int e = 0; e < lat.Ne; ++e) {
                    sum_z1 += z1[e];
                    sum_z2 += z2[e];
                }
                int sum_av = 0;
                for (int v = 0; v < lat.Nv; ++v) {
                    int sv = 1;
                    for (int k = 0; k < 6; ++k) sv *= z1[lat.star_edges[v * 6 + k]];
                    st_v[v] = static_cast<int8_t>(sv);
                    sum_av += sv;
                }

                double z1_acc = 0.0, z2_acc = 0.0, av_acc = 0.0;
                double sum_MZ = 0.0, sum_MZ2 = 0.0;
                int np_off = 0, w2x1_strict = 0;
                int first_type = -1, first_pl = -1, last_type = -1, last_pl = -1;

                int n_top_samples = 0;
                double mt_acc = 0.0, mt2_acc = 0.0, amt_acc = 0.0;
                double rect_acc[16] = {0.0};
                int mid_ev = rep.n_occ / 2;

                auto sample_membranes = [&]() {
                    int L2 = L * L;
                    double mt = 0.0, mt2 = 0.0, amt = 0.0;
                    for (int ax = 0; ax < 3; ++ax) {
                        double ax_mean = 0.0;
                        for (int sh = 0; sh < L; ++sh) {
                            int prod = 1;
                            const int* ptr = &lat.dual_sheets[(ax * L + sh) * L2];
                            for (int idx = 0; idx < L2; ++idx) prod *= z1[ptr[idx]];
                            ax_mean += static_cast<double>(prod);
                        }
                        ax_mean /= static_cast<double>(L);
                        mt += ax_mean;
                        mt2 += ax_mean * ax_mean;
                        amt += std::abs(ax_mean);
                    }
                    mt_acc += mt / 3.0;
                    mt2_acc += mt2 / 3.0;
                    amt_acc += amt / 3.0;
                    for (int idx = 0; idx < n_rect; ++idx) {
                        int prod = 1;
                        for (int e : lat.rect_membranes[idx]) prod *= z1[e];
                        rect_acc[idx] += static_cast<double>(prod);
                    }
                    ++n_top_samples;
                };

                if (rep.n_occ == 0) {
                    z1_acc = static_cast<double>(sum_z1) / lat.Ne;
                    z2_acc = static_cast<double>(sum_z2) / lat.Ne;
                    av_acc = static_cast<double>(sum_av) / lat.Nv;
                    sample_membranes();
                    obs[r].chiZ[b] += beta * static_cast<double>(sum_z1) * static_cast<double>(sum_z1) / lat.Ne;
                } else {
                    int ev_idx = 0;
                    for (int t = 0; t < rep.M; ++t) {
                        const OpEntry& op = rep.ops[t];
                        if (op.type == OP_ID) continue;

                        if (first_type == -1) { first_type = op.type; first_pl = op.idx; }
                        if (last_type == OP_PLAQ_OFF && op.type == OP_PLAQ_OFF) {
                            for (int k = 0; k < 12; ++k) {
                                if (adj_map[last_pl * 12 + k] == op.idx) { ++w2x1_strict; break; }
                            }
                        }
                        last_type = op.type;
                        last_pl = op.idx;

                        z1_acc += static_cast<double>(sum_z1);
                        z2_acc += static_cast<double>(sum_z2);
                        av_acc += static_cast<double>(sum_av);
                        double mz = static_cast<double>(sum_z1);
                        sum_MZ += mz;
                        sum_MZ2 += mz * mz;

                        if (ev_idx == 0 || ev_idx == mid_ev) sample_membranes();
                        ++ev_idx;

                        if (op.type == OP_PLAQ_OFF) {
                            int pl = op.idx;
                            ++np_off;
                            const int* pe = &lat.plaq_edges[pl * 4];
                            for (int k = 0; k < 4; ++k) {
                                int e = pe[k];
                                sum_z1 -= 2 * z1[e];
                                z1[e] *= -1;
                            }
                        } else if (op.type == OP_X1_OFF) {
                            int e = op.idx;
                            sum_z1 -= 2 * z1[e];
                            z1[e] *= -1;
                            int v0 = lat.edge_verts[e * 2 + 0], v1 = lat.edge_verts[e * 2 + 1];
                            sum_av -= 2 * (st_v[v0] + st_v[v1]);
                            st_v[v0] *= -1; st_v[v1] *= -1;
                        } else if (op.type == OP_X1X2_OFF) {
                            int e = op.idx;
                            sum_z1 -= 2 * z1[e]; sum_z2 -= 2 * z2[e];
                            z1[e] *= -1; z2[e] *= -1;
                            int v0 = lat.edge_verts[e * 2 + 0], v1 = lat.edge_verts[e * 2 + 1];
                            sum_av -= 2 * (st_v[v0] + st_v[v1]);
                            st_v[v0] *= -1; st_v[v1] *= -1;
                        }
                    }
                    if (rep.n_occ >= 2 && last_type == OP_PLAQ_OFF && first_type == OP_PLAQ_OFF) {
                        for (int k = 0; k < 12; ++k) {
                            if (adj_map[last_pl * 12 + k] == first_pl) { ++w2x1_strict; break; }
                        }
                    }
                    z1_acc /= (dn * lat.Ne);
                    z2_acc /= (dn * lat.Ne);
                    av_acc /= (dn * lat.Nv);
                    obs[r].chiZ[b] += (beta / (dn * (dn + 1.0) * lat.Ne)) * (sum_MZ * sum_MZ + sum_MZ2);
                }

                obs[r].Z1[b] += z1_acc;
                obs[r].Z2[b] += z2_acc;
                obs[r].Av[b] += av_acc;
                obs[r].Bp[b] += static_cast<double>(np_off) / (beta * lat.Np);
                obs[r].noff[b] += static_cast<double>(np_off);
                obs[r].noff2[b] += static_cast<double>(np_off) * static_cast<double>(np_off);
                if (rep.n_occ >= 2) {
                    obs[r].W2x1[b] += (static_cast<double>(rep.n_occ - 1) * w2x1_strict) / (beta * beta * 12.0 * lat.Np);
                }
                obs[r].M_torus[b] += mt_acc / n_top_samples;
                obs[r].M2_torus[b] += mt2_acc / n_top_samples;
                obs[r].absM_torus[b] += amt_acc / n_top_samples;
                for (int idx = 0; idx < n_rect; ++idx) obs[r].M_rect[idx][b] += rect_acc[idx] / n_top_samples;
            }
        }
        double inv_bs = 1.0 / static_cast<double>(bin_size);
        for (int r = 0; r < R; ++r) {
            obs[r].n[b] *= inv_bs; obs[r].n2[b] *= inv_bs;
            obs[r].Z1[b] *= inv_bs; obs[r].Z2[b] *= inv_bs;
            obs[r].Av[b] *= inv_bs; obs[r].Bp[b] *= inv_bs;
            obs[r].noff[b] *= inv_bs; obs[r].noff2[b] *= inv_bs;
            obs[r].chiZ[b] *= inv_bs; obs[r].W2x1[b] *= inv_bs;
            obs[r].M_torus[b] *= inv_bs; obs[r].M2_torus[b] *= inv_bs;
            obs[r].absM_torus[b] *= inv_bs;
            for (int idx = 0; idx < n_rect; ++idx) obs[r].M_rect[idx][b] *= inv_bs;
        }
    }

    std::ofstream fout(out_csv);
    fout << "L,beta,h2,lam1,lam2,J,g,"
         << "E_per_site,E_err,CV_per_site,CV_err,"
         << "Z1,Z1_err,Z2,Z2_err,Bp,Bp_err,Av,Av_err,"
         << "chiZ,chiZ_err,chiB,chiB_err,"
         << "M_torus,M_torus_err,M2_torus,M2_torus_err,absM_torus,absM_torus_err,"
         << "W2x1,W2x1_err";
    for (int r1 = 1; r1 <= lat.max_R; ++r1)
        for (int r2 = 1; r2 <= lat.max_R; ++r2)
            fout << ",M" << r1 << "x" << r2 << ",M" << r1 << "x" << r2 << "_err";
    fout << ",sign,pt_acc\n";

    double inv_V = 1.0 / static_cast<double>(lat.Nv);
    double pt_rate = (pt_attempts > 0) ? (static_cast<double>(pt_accepts) / pt_attempts) : 1.0;

    auto mean_err = [&](const std::vector<double>& v) -> std::pair<double, double> {
        double mean = std::accumulate(v.begin(), v.end(), 0.0) / n_bins;
        double var = 0.0;
        for (double x : v) var += (x - mean) * (x - mean);
        return {mean, std::sqrt(var / (static_cast<double>(n_bins) * (n_bins - 1)))};
    };

    for (int r = 0; r < R; ++r) {
        double e_shift = reps[r].e_shift;
        std::vector<double> e_bins(n_bins);
        for (int b = 0; b < n_bins; ++b) e_bins[b] = (e_shift - obs[r].n[b] / beta) * inv_V;
        auto e_me = mean_err(e_bins);

        double tn = std::accumulate(obs[r].n.begin(), obs[r].n.end(), 0.0);
        double tn2 = std::accumulate(obs[r].n2.begin(), obs[r].n2.end(), 0.0);
        double mn = tn / n_bins, mn2 = tn2 / n_bins;
        double cv_full = (mn2 - mn * mn - mn) * inv_V;
        std::vector<double> cv_jk(n_bins);
        double jkm = 0.0;
        for (int b = 0; b < n_bins; ++b) {
            double jn = (tn - obs[r].n[b]) / (n_bins - 1);
            double jn2 = (tn2 - obs[r].n2[b]) / (n_bins - 1);
            cv_jk[b] = (jn2 - jn * jn - jn) * inv_V;
            jkm += cv_jk[b];
        }
        jkm /= n_bins;
        double cv_var = 0.0;
        for (int b = 0; b < n_bins; ++b) cv_var += (cv_jk[b] - jkm) * (cv_jk[b] - jkm);
        double cv_err = std::sqrt((static_cast<double>(n_bins - 1) / n_bins) * cv_var);

        double tcz = std::accumulate(obs[r].chiZ.begin(), obs[r].chiZ.end(), 0.0);
        double tz1 = std::accumulate(obs[r].Z1.begin(), obs[r].Z1.end(), 0.0);
        double mcz = tcz / n_bins, mz1 = tz1 / n_bins;
        double chiZ_full = mcz - beta * lat.Ne * mz1 * mz1;
        std::vector<double> cz_jk(n_bins);
        double czm = 0.0;
        for (int b = 0; b < n_bins; ++b) {
            double jcz = (tcz - obs[r].chiZ[b]) / (n_bins - 1);
            double jz1 = (tz1 - obs[r].Z1[b]) / (n_bins - 1);
            cz_jk[b] = jcz - beta * lat.Ne * jz1 * jz1;
            czm += cz_jk[b];
        }
        czm /= n_bins;
        double cz_var = 0.0;
        for (int b = 0; b < n_bins; ++b) cz_var += (cz_jk[b] - czm) * (cz_jk[b] - czm);
        double chiZ_err = std::sqrt((static_cast<double>(n_bins - 1) / n_bins) * cz_var);

        double tno = std::accumulate(obs[r].noff.begin(), obs[r].noff.end(), 0.0);
        double tno2 = std::accumulate(obs[r].noff2.begin(), obs[r].noff2.end(), 0.0);
        double mno = tno / n_bins, mno2 = tno2 / n_bins;
        double chiB_full = (mno2 - mno * mno - mno) / (beta * lat.Np);
        std::vector<double> cb_jk(n_bins);
        double cbm = 0.0;
        for (int b = 0; b < n_bins; ++b) {
            double jno = (tno - obs[r].noff[b]) / (n_bins - 1);
            double jno2 = (tno2 - obs[r].noff2[b]) / (n_bins - 1);
            cb_jk[b] = (jno2 - jno * jno - jno) / (beta * lat.Np);
            cbm += cb_jk[b];
        }
        cbm /= n_bins;
        double cb_var = 0.0;
        for (int b = 0; b < n_bins; ++b) cb_var += (cb_jk[b] - cbm) * (cb_jk[b] - cbm);
        double chiB_err = std::sqrt((static_cast<double>(n_bins - 1) / n_bins) * cb_var);

        auto z1_me = mean_err(obs[r].Z1), z2_me = mean_err(obs[r].Z2);
        auto bp_me = mean_err(obs[r].Bp), av_me = mean_err(obs[r].Av);
        auto mt_me = mean_err(obs[r].M_torus), mt2_me = mean_err(obs[r].M2_torus);
        auto amt_me = mean_err(obs[r].absM_torus), w2x1_me = mean_err(obs[r].W2x1);

        fout << std::setprecision(10)
             << L << "," << beta << "," << h2 << "," << reps[r].lam1 << "," << lam2 << "," << J << "," << g << ","
             << e_me.first << "," << e_me.second << "," << cv_full << "," << cv_err << ","
             << z1_me.first << "," << z1_me.second << "," << z2_me.first << "," << z2_me.second << ","
             << bp_me.first << "," << bp_me.second << "," << av_me.first << "," << av_me.second << ","
             << chiZ_full << "," << chiZ_err << "," << chiB_full << "," << chiB_err << ","
             << mt_me.first << "," << mt_me.second << "," << mt2_me.first << "," << mt2_me.second << ","
             << amt_me.first << "," << amt_me.second << "," << w2x1_me.first << "," << w2x1_me.second;
        for (int idx = 0; idx < n_rect; ++idx) {
            auto r_me = mean_err(obs[r].M_rect[idx]);
            fout << "," << r_me.first << "," << r_me.second;
        }
        fout << ",1.0," << pt_rate << "\n";
    }
    std::cout << "DONE L=" << L << " R=" << R << " pt_acc=" << pt_rate << " -> " << out_csv << "\n";
}

} // namespace

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Usage: sse3d <generic|lattice3d> ...\n";
        return 1;
    }
    std::string mode = argv[1];
    if (mode == "generic") {
        if (argc < 8) return 1;
        run_generic_mode(argv[2], std::atof(argv[3]), std::atoi(argv[4]), std::atoi(argv[5]),
                         std::atoi(argv[6]), std::strtoull(argv[7], nullptr, 10));
    } else if (mode == "lattice3d") {
        if (argc < 14) return 1;
        int L = std::atoi(argv[2]);
        double beta = std::atof(argv[3]);
        double h2 = std::atof(argv[4]);
        double lam2 = std::atof(argv[5]);
        double J = std::atof(argv[6]);
        double g = std::atof(argv[7]);
        std::vector<double> lam1_grid;
        std::stringstream ss(argv[8]);
        std::string item;
        while (std::getline(ss, item, ',')) {
            if (!item.empty()) lam1_grid.push_back(std::atof(item.c_str()));
        }
        int init_mode = (argc >= 15) ? std::atoi(argv[14]) : 2;
        run_lattice3d_mode(L, beta, h2, lam2, J, g, lam1_grid,
                           std::atoi(argv[9]), std::atoi(argv[10]), std::atoi(argv[11]),
                           std::strtoull(argv[12], nullptr, 10), argv[13], init_mode);
    } else {
        return 1;
    }
    return 0;
}
