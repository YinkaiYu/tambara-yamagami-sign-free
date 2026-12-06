/** Continuous-time SSE of the triangular TFIM with annealed torus twists.
 * Site vertices have matrix 0.5*(1+X), bond vertices h*(1+tau*Zi*Zj).
 * Imaginary times are normalized to [0,1). */
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>

using std::vector;
struct Event {
  double time;
  int site;
};
struct Bond {
  int i, j, seam;
};
const int parity[8] = {0, 1, 1, 0, 1, 0, 0, 1};
struct Graph {
  vector<int> parent, mask, size;
  int forbidden;
  void reset(int n) {
    parent.resize(n);
    std::iota(parent.begin(), parent.end(), 0);
    mask.assign(n, 0);
    size.assign(n, 1);
    forbidden = 0;
  }
  int add() {
    int i = parent.size();
    parent.push_back(i);
    mask.push_back(0);
    size.push_back(1);
    return i;
  }
  int find(int i) {
    if (parent[i] == i)
      return i;
    int p = parent[i];
    parent[i] = find(p);
    mask[i] ^= mask[p];
    return parent[i];
  }
  void join(int i, int j, int seam) {
    int a = find(i), b = find(j), delta = mask[i] ^ mask[j] ^ seam;
    if (a == b) {
      forbidden |= 1 << delta;
      return;
    }
    if (size[a] < size[b])
      std::swap(a, b);
    parent[b] = a;
    mask[b] = delta;
    size[a] += size[b];
  }
  bool allowed(int t) const {
    for (int k = 1; k < 8; k++)
      if ((forbidden & (1 << k)) && parity[t & k])
        return false;
    return true;
  }
};
struct Sampler {
  int L, N, twist = 0, fixedSpace = -1;
  double beta, h;
  std::mt19937_64 rng;
  vector<Bond> bonds;
  vector<int> initial, spin, current, cutSite, cutLeft, cutRight, color;
  vector<double> cutTime;
  vector<Event> flips, nextFlips;
  Graph graph;
  Sampler(int l, double b, double coupling, unsigned long long seed)
      : L(l), N(l * l), beta(b), h(coupling), rng(seed), initial(N) {
    for (int y = 0; y < L; y++)
      for (int x = 0; x < L; x++)
        for (auto dir :
             std::vector<std::pair<int, int>>{{1, 0}, {0, 1}, {1, -1}}) {
          int u = x + dir.first, v = y + dir.second;
          bonds.push_back({y * L + x, ((v + L) % L) * L + (u % L),
                           int(u >= L) | ((v < 0 || v >= L) ? 2 : 0)});
        }
  }
  double uniform() { return std::generate_canonical<double, 53>(rng); }
  std::array<double, 14> step() {
    const int oldTwist = twist;
    graph.reset(N);
    spin = initial;
    current.resize(N);
    std::iota(current.begin(), current.end(), 0);
    cutSite.clear();
    cutLeft.clear();
    cutRight.clear();
    cutTime.clear();
    size_t f = 0;
    int nb = 0;
    double rate = beta * (0.5 * N + 2 * h * bonds.size());
    std::exponential_distribution<double> exp(rate);
    double proposal = exp(rng);
    while (proposal < 1 || f < flips.size()) {
      bool kink = f < flips.size() && flips[f].time < proposal;
      double time = kink ? flips[f].time : proposal;
      int site;
      if (kink) {
        site = flips[f++].site;
        spin[site] ^= 1;
      } else {
        proposal += exp(rng);
        double pick = uniform() * (0.5 * N + 2 * h * bonds.size());
        if (pick >= 0.5 * N) {
          const Bond &e = bonds[int((pick - 0.5 * N) / (2 * h))];
          if ((spin[e.i] ^ spin[e.j]) == parity[twist & e.seam]) {
            graph.join(current[e.i], current[e.j], e.seam);
            ++nb;
          }
          continue;
        }
        site = int(2 * pick);
      }
      cutTime.push_back(time);
      cutSite.push_back(site);
      cutLeft.push_back(current[site]);
      current[site] = graph.add();
      cutRight.push_back(current[site]);
    }
    for (int i = 0; i < N; i++)
      graph.join(i, current[i], 4);
    int choices[18], nc = 0;
    for (int t = 0; t < 8; t++)
      if ((fixedSpace < 0 || (t & 3) == fixedSpace) && graph.allowed(t)) {
        choices[nc++] = t;
        if (t == 0)
          choices[nc++] = t; // multiplicity 4 vs 2 for every other twist
      }
    twist = choices[std::uniform_int_distribution<int>(0, nc - 1)(rng)];
    color.resize(graph.parent.size());
    for (size_t i = 0; i < color.size(); i++)
      if (graph.parent[i] == int(i))
        color[i] = int(rng() & 1);
    for (size_t i = 0; i < color.size(); i++) {
      int root = graph.find(i);
      color[i] = color[root] ^ parity[twist & graph.mask[i]];
    }
    std::copy_n(color.begin(), N, initial.begin());
    nextFlips.clear();
    int mag = N - 2 * std::accumulate(initial.begin(), initial.end(), 0);
    double integral = 0, prev = 0, m2integral = 0, m4integral = 0;
    for (size_t k = 0; k < cutSite.size(); k++) {
      int before = color[cutLeft[k]], after = color[cutRight[k]];
      if (before != after) {
        double dt = cutTime[k] - prev, m = double(mag) / N;
        integral += dt * m;
        m2integral += dt * m * m;
        m4integral += dt * m * m * m * m;
        prev = cutTime[k];
        mag += 2 * (before - after);
        nextFlips.push_back({prev, cutSite[k]});
      }
    }
    double m = double(mag) / N, dt = 1 - prev;
    integral += dt * m;
    m2integral += dt * m * m;
    m4integral += dt * m * m * m * m;
    flips.swap(nextFlips);
    double order = nb + cutSite.size(), a0 = (twist & 3) == 0;
    // Fixed seam defines the magnetization including spatially twisted samples.
    return {{order, order * order, double(nb), double(cutSite.size()),
             m2integral, m4integral, integral * integral, a0, a0 * m2integral,
             a0 * m4integral, a0 * integral * integral, double(twist >> 2),
             double((oldTwist & 3) != (twist & 3)), double(twist == 0)}};
  }
};
int main(int argc, char **argv) {
  if (argc != 8 && argc != 9)
    return 2;
  int L = std::stoi(argv[1]), warm = std::stoi(argv[5]),
      bins = std::stoi(argv[6]), binSize = std::stoi(argv[7]);
  double beta = std::stod(argv[2]), h = std::stod(argv[3]);
  if (L < 2 || beta <= 0 || h < 0 || bins < 1 || binSize < 1 || warm < 0)
    return 2;
  Sampler s(L, beta, h, std::stoull(argv[4]));
  bool histogram = argc == 9 && std::stoi(argv[8]) == -1;
  if (argc == 9 && !histogram) {
    s.fixedSpace = std::stoi(argv[8]);
    if (s.fixedSpace < 0 || s.fixedSpace > 3)
      return 2;
    s.twist = s.fixedSpace;
  }
  for (int i = 0; i < warm; i++)
    s.step();
  std::cout << std::setprecision(16);
  for (int b = 0; b < bins; b++) {
    std::array<double, 14> sum{};
    std::array<int, 8> sectors{};
    for (int i = 0; i < binSize; i++) {
      auto row = s.step();
      if (histogram) {
        ++sectors[s.twist];
        continue;
      }
      if (argc == 9) {
        std::cout << int(row[2]) << "\n";
        continue;
      }
      for (size_t k = 0; k < sum.size(); k++)
        sum[k] += row[k];
    }
    if (histogram) {
      for (int t = 0; t < 8; t++)
        std::cout << (t ? " " : "") << sectors[t];
      std::cout << "\n";
    }
    if (argc == 9)
      continue;
    for (size_t k = 0; k < sum.size(); k++)
      std::cout << (k ? " " : "") << sum[k] / binSize;
    std::cout << "\n";
  }
}
