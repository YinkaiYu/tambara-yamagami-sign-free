#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace ty {
using std::vector;
using std::string;
constexpr double gamma = 0.5;
inline void require(bool ok, const string &message) {
    if (!ok) throw std::runtime_error(message);
}
struct Options {
    std::map<string,string> args;
    int L, d, sweeps, therm, bins;
    double beta, h;
    uint64_t seed;
    Options(int argc, char **argv, vector<string> extra) {
        vector<string> keys = {"L","d","beta","h","sweeps","therm","bins","seed","out"};
        keys.insert(keys.end(), extra.begin(), extra.end());
        for (int i = 1; i < argc; i += 2) {
            string k = argv[i];
            require(k.substr(0,2) == "--" && i+1 < argc, "expected --option value");
            k = k.substr(2);
            require(std::find(keys.begin(),keys.end(),k) != keys.end(), "unknown option --"+k);
            require(args.emplace(k, argv[i+1]).second, "duplicate option --"+k);
        }
        L = integer("L", 3); d = integer("d", 2);
        beta = real("beta", 1); h = real("h", 0);
        sweeps = integer("sweeps", 10000); therm = integer("therm", 1000);
        bins = integer("bins", 32);
        string s = get("seed","1");
        size_t end;
        seed = std::stoull(s, &end);
        require(end == s.size() && s[0] != '-', "invalid seed");
        require(L >= 2 && int64_t(L)*L <= INT32_MAX/6 && d >= 2 && beta > 0
                && sweeps >= bins && bins >= 2 && therm >= 0, "invalid simulation parameters");
    }
    string get(const string &k, const string &fallback) const {
        auto it = args.find(k);
        return it == args.end() ? fallback : it->second;
    }
    int integer(const string &k, int fallback) const {
        string s = get(k,std::to_string(fallback));
        size_t end;
        int v = std::stoi(s,&end);
        require(end == s.size(),"invalid integer --"+k);
        return v;
    }
    double real(const string &k, double fallback) const {
        string s = get(k,std::to_string(fallback));
        size_t end;
        double v = std::stod(s,&end);
        require(end == s.size() && std::isfinite(v),"invalid real --"+k);
        return v;
    }
};
struct Random {
    std::mt19937_64 engine;
    explicit Random(uint64_t seed) : engine(seed) {}
    // Explicit conversions keep seeded histories reproducible across libstdc++ versions.
    double unit() { return (engine()>>11)*(1.0/9007199254740992.0); }
    uint64_t below(uint64_t n) {
        uint64_t u, threshold=(-n)%n;
        do { u=engine(); } while (u<threshold);
        return u%n;
    }
    int index(int n) { return static_cast<int>(below(n)); }
    bool accept(double log_ratio) {
        // A ratio mathematically equal to one can round to either side.
        // Consume the same variate in both cases to preserve the seeded stream.
        double u=unit();
        return log_ratio >= 0 || std::log(u) < log_ratio;
    }
};
inline int mod(int a, int n) { int r = a%n; return r < 0 ? r+n : r; }
inline double ratio(double a, double b) {
    return b > 0 ? a/b : std::numeric_limits<double>::quiet_NaN();
}
using Stats = vector<std::pair<string,double>>;
inline void number(std::ostream &out, double x) {
    if (std::isfinite(x)) out << x; else out << "null";
}

// Delete consecutive bins. Pseudovalue weights handle a final short/long bin.
// Apply nonlinear transformations only after pooling the sufficient statistics.
template<class Step, class Estimate>
void measure(const Options &o, Step step, Estimate estimate, const string &metadata) {
    vector<vector<double>> totals(o.bins);
    vector<int> counts(o.bins);
    vector<double> total;
    for (int i=0; i<o.sweeps; ++i) {
        auto row = step();
        int b = static_cast<int>(int64_t(i)*o.bins/o.sweeps);
        if (total.empty()) total.resize(row.size());
        if (totals[b].empty()) totals[b].resize(row.size());
        ++counts[b];
        for (size_t j=0; j<row.size(); ++j) totals[b][j] += row[j];
    }
    for (const auto &bin : totals)
        for (size_t j=0; j<total.size(); ++j) total[j] += bin[j];
    vector<double> avg = total;
    for (double &v : avg) v /= o.sweeps;
    Stats est = estimate(avg);
    vector<vector<double>> pseudo(o.bins,vector<double>(est.size()));
    vector<double> center(est.size()), variance(est.size());
    for (int b=0; b<o.bins; ++b) {
        vector<double> leave(total.size());
        for (size_t j=0; j<total.size(); ++j)
            leave[j] = (total[j]-totals[b][j])/(o.sweeps-counts[b]);
        auto del = estimate(leave);
        double w = double(counts[b])/o.sweeps;
        for (size_t j=0; j<est.size(); ++j) {
            pseudo[b][j] = est[j].second + (1/w-1)*(est[j].second-del[j].second);
            center[j] += w*(pseudo[b][j]-est[j].second);
        }
    }
    for (int b=0; b<o.bins; ++b)
        for (size_t j=0; j<est.size(); ++j)
            variance[j] += (double(counts[b])/o.sweeps)*std::pow((pseudo[b][j]-est[j].second)-center[j],2);
    std::ofstream file;
    if (o.args.count("out")) {
        file.open(o.args.at("out"));
        require(file.good(),"cannot open --out");
    }
    std::ostream &out = file.is_open() ? file : std::cout;
    out << std::setprecision(16) << "{\"L\":" << o.L << ",\"d\":" << o.d
        << ",\"beta\":" << o.beta << ",\"h\":" << o.h << ",\"seed\":" << o.seed
        << ",\"sweeps\":" << o.sweeps << ",\"therm\":" << o.therm << ",\"bins\":" << o.bins
        << metadata;
    for (size_t j=0; j<est.size(); ++j) {
        out << ",\n\"" << est[j].first << "\":"; number(out,est[j].second);
        out << ",\"" << est[j].first << "_se\":"; number(out,std::sqrt(variance[j]/(o.bins-1)));
    }
    out << "}\n";
    out.flush();
    require(out.good(),"summary write failed");
}
}

