#pragma once
#include "common.hpp"
#include <unordered_map>

namespace ty {
using Bits = std::string; // one byte per entry, including dummy characters on bad faces
struct Sector { Bits x,eta,q; };
struct Honeycomb {
    int L,N,E,V;
    vector<std::array<int,3>> vertices;
    vector<std::array<int,6>> rim,legs,corners;
    vector<std::array<int,2>> adjacent,ends;
    static int clock_sign(int k) { return (k==0 || k==1 || k==5) ? 1 : -1; }
    int cell(int x,int y) const { return mod(y,L)*L+mod(x,L); }
    int edge(int x,int y,int k) const { return 3*cell(x,y)+k; }
    explicit Honeycomb(int l) : L(l),N(l*l),E(3*N),V(2*N),adjacent(E),ends(E) {
        vector<int> count(E), degree(E);
        for (int y=0;y<L;++y) for (int x=0;x<L;++x) {
            vertices.push_back({{edge(x,y,0),edge(x,y,1),edge(x,y,2)}});
            vertices.push_back({{edge(x,y,0),edge(x+1,y,1),edge(x,y+1,2)}});
            rim.push_back({{edge(x,y,0),edge(x+1,y,1),edge(x+1,y,2),
                edge(x+1,y-1,0),edge(x+1,y-1,1),edge(x,y,2)}});
            legs.push_back({{edge(x,y,1),edge(x,y+1,2),edge(x+1,y,0),
                edge(x+2,y-1,1),edge(x+1,y-1,2),edge(x,y-1,0)}});
            corners.push_back({{2*cell(x,y),2*cell(x,y)+1,2*cell(x+1,y),
                2*cell(x+1,y-1)+1,2*cell(x+1,y-1),2*cell(x,y-1)+1}});
        }
        for (int v=0;v<V;++v) for (int e:vertices[v]) ends[e][degree[e]++]=v;
        for (int p=0;p<N;++p) for (int e:rim[p]) adjacent[e][count[e]++]=p;
    }
    Bits good_faces(const Bits &q) const {
        Bits good(N,1);
        for (int p=0;p<N;++p) for (int v:corners[p]) good[p]&=q[v];
        return good;
    }
};

// Spanning forest of signed equalities x_i = +/- x_j. Vertex zero is represented
// by the extra fixed node. A negative cycle forces zero over Z3, and imposes
// no restriction over Z2. Each free component supplies one independent seed.
struct Relations {
    int zero,d;
    vector<vector<std::pair<int,int>>> links;
    vector<int> sign;
    vector<vector<int>> free;
    Relations(int n,int order) : zero(n),d(order),links(n+1),sign(n+1) {}
    void link(int i,int j,int s=1) {
        links[i].push_back({j,s}); links[j].push_back({i,s});
    }
    void solve() {
        for (int r=zero;r>=0;--r) {
            if (sign[r]) continue;
            vector<int> nodes(1,r);
            sign[r]=1;
            bool fixed=r==zero;
            for (size_t k=0;k<nodes.size();++k) {
                int i=nodes[k];
                for (auto edge:links[i]) {
                    int j=edge.first, expected=sign[i]*edge.second;
                    if (sign[j]) { if (d==3 && sign[j]!=expected) fixed=true; }
                    else { sign[j]=expected; nodes.push_back(j); }
                }
            }
            if (!fixed) free.push_back(std::move(nodes));
        }
    }
};

// Exact factored integer. For one free seed with k invalid all-even vertices,
// its Fourier sum is (d-1)^k + (-1)^k * c, with c=d-1 for a trivial character
// and c=-1 otherwise. This also accounts for both nonzero Z3 charges.
// Store powers symbolically; their logarithms enter floating-point MH ratios.
struct Rank {
    int d=2, power=0, defect_power=0;
    vector<std::pair<int,int>> factors; // (k, signed correction)
    bool nonzero=false;
    double log_value() const {
        if (!nonzero) return -std::numeric_limits<double>::infinity();
        double l=power*std::log(double(d))+defect_power*std::log(double(d-1));
        for (auto f:factors) {
            double a=f.first*std::log(double(d-1));
            l+=a+std::log1p(f.second*std::exp(-a));
        }
        return l;
    }
    // Decimal export for rank probes. Production ratios never convert large integers.
    string decimal() const {
        if (!nonzero) return "0";
        using Limbs=vector<int64_t>;
        constexpr int64_t base=1000000000;
        Limbs a(1,1);
        auto normalize=[&]() {
            int64_t carry=0;
            for (auto &v:a) {
                int64_t n=v+carry;
                carry=n>=0 ? n/base : -((-n+base-1)/base);
                v=n-carry*base;
            }
            assert(carry>=0);
            while (carry) {a.push_back(carry%base); carry/=base;}
        };
        auto multiply=[&](int b,int n) {
            if (b==1) return;
            for (int i=0;i<n;++i) {for (auto &v:a) v*=b; normalize();}
        };
        multiply(d,power); multiply(d-1,defect_power);
        for (auto f:factors) {
            auto before=a;
            multiply(d-1,f.first);
            for (size_t i=0;i<before.size();++i) a[i]+=f.second*before[i];
            normalize();
        }
        while (a.size()>1 && !a.back()) a.pop_back();
        std::ostringstream out;
        out<<a.back();
        for (size_t i=a.size()-1;i>0;--i) out<<std::setfill('0')<<std::setw(9)<<a[i-1];
        return out.str();
    }
};

struct Fibers {
    const Honeycomb &lat;
    int d;
    size_t capacity;
    struct Entry {
        Rank exact;
        double logarithm;
        explicit Entry(Rank r) : exact(std::move(r)), logarithm(exact.log_value()) {}
    };
    std::unordered_map<string,Entry> cache;
    Entry uncached{Rank{}};
    Fibers(const Honeycomb &l,int order,size_t cap) : lat(l),d(order),capacity(cap) {}

    void shifts(Relations &r,const Sector &s,const Bits &good) const {
        for (int p=0;p<lat.N;++p) if (!good[p]) r.link(p,r.zero);
        for (int e=0;e<lat.E;++e) if (!s.x[e])
            r.link(lat.adjacent[e][0],lat.adjacent[e][1]);
    }
    // Apply the listed face operators in order. At a sigma-sigma corner the
    // external-leg clock reads the label before the six oriented rim shifts.
    int phase(const Sector &s,const vector<int> &nodes,const vector<int> &sign,
              vector<int> &z) const {
        int exponent=0;
        for (int p:nodes) if (p<lat.N) {
            auto &rim=lat.rim[p];
            for (int k=0;k<6;++k) if (s.x[rim[(k+5)%6]] && s.x[rim[k]])
                exponent=mod(exponent+sign[p]*lat.clock_sign(k)*z[lat.legs[p][k]],d);
            for (int k=0;k<6;++k) if (!s.x[rim[k]])
                z[rim[k]]=mod(z[rim[k]]+(k<3 ? -1 : 1)*sign[p],d);
        }
        // The translation of a kernel generator vanishes, restoring z.
        return exponent;
    }
    Rank rank(const Sector &s,const Bits &good) const {
        Rank result;
        result.d=d;
        Relations r(lat.N+lat.V,d);
        shifts(r,s,good);
        int even_vertices=0, defects=0;
        // Clock endpoint on each even edge: divergence at an all-even vertex,
        // the face between sigma legs at degree two, zero at an odd vertex.
        vector<std::array<int,3>> param(lat.V), coeff(lat.V);
        for (int v=0;v<lat.V;++v) {
            const auto &edges=lat.vertices[v];
            int n=s.x[edges[0]]+s.x[edges[1]]+s.x[edges[2]];
            if (n && s.q[v]!=(n==2)) return result;
            if (!n) {++even_vertices; if (!s.q[v]) ++defects;}
            else r.link(lat.N+v,r.zero);
            for (int k=0;k<3;++k) {
                param[v][k]=n ? r.zero : lat.N+v;
                coeff[v][k]=k==1 ? -1 : 1;
            }
        }
        for (int p=0;p<lat.N;++p) for (int k=0;k<6;++k)
            if (s.x[lat.rim[p][(k+5)%6]] && s.x[lat.rim[p][k]]) {
                int v=lat.corners[p][k], leg=lat.legs[p][k]%3;
                param[v][leg]=p; coeff[v][leg]=lat.clock_sign(k);
            }
        for (int e=0;e<lat.E;++e) if (!s.x[e]) {
            auto ends=lat.ends[e]; int k=e%3;
            r.link(param[ends[0]][k],param[ends[1]][k],-coeff[ends[0]][k]*coeff[ends[1]][k]);
        }
        r.solve();
        require(r.free.size()<=2,"fiber kernel exceeds two independent seeds");
        result.power=std::count(s.x.begin(),s.x.end(),0)-std::count(good.begin(),good.end(),1)-even_vertices;
        assert(result.power>=0);
        vector<int> z(lat.E);
        for (const auto &nodes:r.free) {
            int k=0, exponent=phase(s,nodes,r.sign,z);
            for (int i:nodes) {
                if (i<lat.N) exponent=mod(exponent-r.sign[i]*s.eta[i],d);
                else if (!s.q[i-lat.N]) ++k;
            }
            defects-=k;
            int corr=(k%2 ? -1 : 1)*(exponent ? -1 : d-1);
            // d=2: base power always 1. d=3: cancellation possible only at k=0 or 1.
            if ((corr==-1 && (d==2 || k==0)) || (corr==-2 && k==1)) return result;
            result.factors.push_back({k,corr});
        }
        result.defect_power=defects; result.nonzero=true;
        return result;
    }
    const Entry &lookup(const Sector &s,const Bits &good) {
        if (!capacity) {
            uncached=Entry(rank(s,good));
            return uncached;
        }
        string key=s.x+s.eta+s.q;
        for (int p=0;p<lat.N;++p) if (!good[p]) key[lat.E+p]=0;
        auto it=cache.find(key);
        if (it!=cache.end()) return it->second;
        if (cache.size()>=capacity) cache.clear();
        return cache.emplace(std::move(key),Entry(rank(s,good))).first->second;
    }

    // Sample a uniform microscopic labeling. Its translation stabilizer has
    // one generator per unconstrained component of equal face shifts. A
    // character extension fixes exactly one character digit per generator.
    Sector infinite_temperature(Random &rng) const {
        Sector s{Bits(lat.E,0),Bits(lat.N,0),Bits(lat.V,0)};
        vector<int> z(lat.E);
        for (int e=0;e<lat.E;++e) {
            z[e]=rng.index(d+1); s.x[e]=z[e]==d;
        }
        for (int v=0;v<lat.V;++v) {
            auto e=lat.vertices[v]; int n=s.x[e[0]]+s.x[e[1]]+s.x[e[2]];
            s.q[v]=n ? n==2 : mod(z[e[0]]-z[e[1]]+z[e[2]],d)==0;
        }
        for (char &c:s.eta) c=rng.index(d);
        Relations r(lat.N,d);
        shifts(r,s,lat.good_faces(s.q)); r.solve();
        for (const auto &nodes:r.free) {
            int delta=phase(s,nodes,r.sign,z);
            for (int p:nodes) delta=mod(delta-s.eta[p],d);
            int p=nodes.front();
            s.eta[p]=mod(s.eta[p]+delta,d);
        }
        return s;
    }
};
}

