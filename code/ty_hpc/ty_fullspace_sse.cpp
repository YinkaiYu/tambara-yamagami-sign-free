#include "fiber.hpp"

namespace {
using namespace ty;
struct Event { double time; int p; };
struct History {
    Sector s;
    Bits good;
    vector<int> counts;
    vector<Event> flips; // normalized ordered times
    int active=0, valid=0, bad=0;
    bool odd=false;
    double log_rank=0, z=0, diagonal=0;
};
struct Sampler {
    const Options &o;
    Honeycomb lat;
    Fibers fibers;
    double K;
    Random rng;
    vector<double> beta;
    vector<History> replica;
    vector<vector<int>> incident, neighborhood;
    vector<int> exchanged;
    double pt_power;
    string init;
    Sampler(const Options &opt,int cap) : o(opt),lat(o.L),fibers(lat,o.d,cap),
        K(o.real("Kv",0.75)),rng(o.seed),incident(lat.V),neighborhood(lat.N),
        pt_power(o.real("pt-power",1)),init(o.get("init","alternating")) {
        int R=o.integer("replicas",4);
        require(R>=1,"--replicas must be positive");
        require(pt_power>0,"--pt-power must be positive");
        require(init=="alternating" || init=="valid" || init=="random","invalid --init");
        exchanged.resize(R-1);
        for (int p=0;p<lat.N;++p) {
            for (int v:lat.corners[p]) incident[v].push_back(p);
            auto &faces=neighborhood[p];
            faces.push_back(p);
            for (int e:lat.rim[p]) {
                auto pair=lat.adjacent[e];
                faces.push_back(pair[0]==p ? pair[1] : pair[0]);
            }
            std::sort(faces.begin(),faces.end());
            faces.erase(std::unique(faces.begin(),faces.end()),faces.end());
        }
        for (int r=0;r<R;++r) {
            double b=R==1 ? o.beta : o.beta*std::pow(double(r)/(R-1),pt_power);
            require(r==0 || b>beta.back(),"--pt-power collapses adjacent temperatures");
            beta.push_back(b);
            replica.push_back(empty_history(init=="valid" || (init=="alternating" && r%2==1)));
        }
    }
    bool active(const History &a,int p) const { return a.good[p] && !a.s.eta[p]; }
    double integrated_sign(const History &a) const {
        auto grade=a.s.x;
        double z=lat.E-2*std::count(grade.begin(),grade.end(),1);
        for (const auto &f:a.flips) {
            int delta=0;
            for (int e:lat.rim[f.p]) {delta+=grade[e] ? 2 : -2; grade[e]^=1;}
            z+=(1-f.time)*delta;
        }
        return z;
    }
    void action(History &a) const {
        a.z=integrated_sign(a);
        a.diagonal=K*a.valid+ty::gamma*a.active+o.h*a.z;
    }
    bool set_sector(History &a) {
        for (int v=0;v<lat.V;++v) {
            auto e=lat.vertices[v];
            int n=a.s.x[e[0]]+a.s.x[e[1]]+a.s.x[e[2]];
            if (n && a.s.q[v]!=(n==2)) return false;
        }
        a.good=lat.good_faces(a.s.q);
        a.active=0; a.valid=std::count(a.s.q.begin(),a.s.q.end(),1);
        a.bad=std::count(a.good.begin(),a.good.end(),0);
        for (int p=0;p<lat.N;++p) {
            if (active(a,p)) ++a.active;
            else if (a.counts[p]) return false;
        }
        a.log_rank=fibers.lookup(a.s,a.good).logarithm;
        if (!std::isfinite(a.log_rank)) return false;
        action(a); return true;
    }
    History empty_history(bool valid=false) {
        History a;
        a.s=valid ? Sector{Bits(lat.E,0),Bits(lat.N,0),Bits(lat.V,1)}
                  : fibers.infinite_temperature(rng);
        a.counts.assign(lat.N,0);
        require(set_sector(a),"zero rank for an empty history");
        return a;
    }
    double log_trace(const History &a) const {
        return a.odd ? std::log(double(o.d)) : a.log_rank;
    }
    void accept_sector(History &a,History &next,double b) {
        if (!set_sector(next)) return;
        double ratio=b*(next.diagonal-a.diagonal)+log_trace(next)-log_trace(a)
                    +(a.bad-next.bad)*std::log(double(o.d));
        if (rng.accept(ratio)) a=std::move(next);
    }
    bool kink_free(const History &a,const vector<int> &faces) const {
        return std::none_of(faces.begin(),faces.end(),[&](int p){return a.counts[p]!=0;});
    }
    void edge_joint_move(History &a,double b) {
        int e=rng.index(lat.E);
        auto ends=lat.ends[e];
        if (!kink_free(a,incident[ends[0]]) || !kink_free(a,incident[ends[1]])) return;
        int mask=1+rng.index(7);
        History next=a;
        next.s.x[e]^=mask&1;
        next.s.q[ends[0]]^=(mask>>1)&1;
        next.s.q[ends[1]]^=(mask>>2)&1;
        accept_sector(a,next,b);
    }
    void two_edge_defect_walk(History &a,double b) {
        int v=rng.index(lat.V), omit=rng.index(3);
        int e=lat.vertices[v][(omit+1)%3], f=lat.vertices[v][(omit+2)%3];
        auto other=[&](int edge){auto w=lat.ends[edge]; return w[0]==v ? w[1] : w[0];};
        int u=other(e), w=other(f);
        if (!kink_free(a,incident[u]) || !kink_free(a,incident[w])) return;
        History next=a;
        next.s.x[e]^=1; next.s.x[f]^=1;
        next.s.q[u]^=1; next.s.q[w]^=1;
        accept_sector(a,next,b);
    }
    void plaquette_loop_move(History &a,double b) {
        int p=rng.index(lat.N);
        if (!kink_free(a,neighborhood[p])) return;
        History next=a;
        for (int e:lat.rim[p]) next.s.x[e]^=1;
        accept_sector(a,next,b);
    }
    void winding_move(History &a,double b) {
        // A straight honeycomb zigzag closes after L cells and changes one
        // spatial winding. The gate depends only on q, which the move preserves.
        if (a.valid!=lat.V) return;
        int line=rng.index(lat.L), axis=1+rng.index(2);
        History next=a;
        for (int i=0;i<lat.L;++i) {
            int x=axis==1 ? i : line, y=axis==2 ? i : line;
            next.s.x[lat.edge(x,y,0)]^=1;
            next.s.x[lat.edge(x,y,axis)]^=1;
        }
        accept_sector(a,next,b);
    }
    void sector_move(History &a,double b,int kind) {
        History next=a;
        if (kind==0) {
            int p=rng.index(lat.N);
            if (!a.good[p] || a.counts[p]) return;
            next.s.eta[p]=mod(a.s.eta[p]+1+rng.index(o.d-1),o.d);
            if (rng.index(2)) {
                int e=lat.rim[p][rng.index(6)];
                auto pair=lat.adjacent[e];
                int q=pair[0]==p ? pair[1] : pair[0];
                if (!a.good[q] || a.counts[q]) return;
                next.s.eta[q]=mod(a.s.eta[q]+1+rng.index(o.d-1),o.d);
            }
        } else {
            Bits &bits=kind==1 ? next.s.x : next.s.q;
            int n=bits.size(), i=rng.index(n);
            bits[i]^=1;
            if (rng.index(2)) bits[(i+1+rng.index(n-1))%n]^=1;
        }
        accept_sector(a,next,b);
    }
    static void insert(History &a,int p,double time) {
        auto pos=std::lower_bound(a.flips.begin(),a.flips.end(),time,
            [](const Event &f,double u){return f.time<u;});
        a.flips.insert(pos,{time,p}); ++a.counts[p];
    }
    void remove(History &a,int p) {
        int which=rng.index(a.counts[p]);
        for (auto it=a.flips.begin();it!=a.flips.end();++it)
            if (it->p==p && which--==0) {
                a.flips.erase(it); --a.counts[p]; return;
            }
        throw std::logic_error("missing kink");
    }
    void kink_pair(History &a,double b) {
        int p=rng.index(lat.N);
        if (!active(a,p)) return;
        bool add=rng.index(2)==0;
        if (!add && a.counts[p]<2) return;
        History next=a;
        double ratio=0, log_rate=std::log(b*ty::gamma);
        for (int k=0;k<2;++k) {
            if (add) {
                insert(next,p,rng.unit());
                ratio+=log_rate-std::log(double(next.counts[p]));
            } else {
                ratio+=std::log(double(next.counts[p]))-log_rate;
                remove(next,p);
            }
        }
        // Choose either arc between the two times. The arc through u=0
        // also changes x0. An active face flip is a bijection of its fibers.
        if (rng.index(2)) for (int e:lat.rim[p]) next.s.x[e]^=1;
        action(next);
        ratio+=b*(next.diagonal-a.diagonal);
        if (rng.accept(ratio)) a=std::move(next);
    }
    void temporal_parity_move(History &a,double b) {
        if (a.active!=lat.N) return;
        double rate=b*ty::gamma, ratio=0;
        History next=a;
        for (int p=0;p<lat.N;++p) {
            // Birth density rate/(rate+n), death probability 1/(rate+n)
            // per existing kink. The CT weight supplies rate for each birth.
            double before=rate+a.counts[p];
            if (rng.unit()*before<rate) insert(next,p,rng.unit());
            else remove(next,p);
            ratio+=std::log(before/(rate+next.counts[p]));
        }
        next.odd=!a.odd;
        action(next);
        ratio+=b*(next.diagonal-a.diagonal)+log_trace(next)-log_trace(a);
        if (rng.accept(ratio)) a=std::move(next);
    }
    void zero_order_refresh(History &a,double b) {
        if (!a.flips.empty()) return;
        History next=empty_history();
        if (rng.accept(b*(next.diagonal-a.diagonal))) a=std::move(next);
    }
    void local_sweep(History &a,double b,bool reverse) {
        if (b==0) {a=empty_history(); return;}
        for (int step=0;step<11;++step) {
            int k=reverse ? 10-step : step;
            switch (k) {
                case 0: for (int i=0;i<lat.N;++i) kink_pair(a,b); break;
                case 1: temporal_parity_move(a,b); break;
                case 2: case 3: case 4: sector_move(a,b,k-2); break;
                case 5: for (int p=0;p<lat.N;++p) if (!a.good[p]) a.s.eta[p]=rng.index(o.d); break;
                case 6: for (int i=0;i<lat.N;++i) edge_joint_move(a,b); break;
                case 7: two_edge_defect_walk(a,b); break;
                case 8: plaquette_loop_move(a,b); break;
                case 9: winding_move(a,b); break;
                case 10: zero_order_refresh(a,b); break;
            }
        }
    }
    void exchange(bool reverse) {
        // Unit-interval times stay fixed on exchange. beta^n is their Jacobian.
        for (size_t link=1;link<beta.size();++link) {
            size_t r=reverse ? beta.size()-link : link;
            exchanged[r-1]=0;
            auto &lo=replica[r-1], &hi=replica[r];
            double a=beta[r-1], b=beta[r];
            if (a==0 && !hi.flips.empty()) continue;
            double ratio=(b-a)*(lo.diagonal-hi.diagonal);
            if (a>0) ratio+=(double(lo.flips.size())-double(hi.flips.size()))*std::log(b/a);
            if (rng.accept(ratio)) { std::swap(lo,hi); exchanged[r-1]=1; }
        }
    }
    void sweep() {
        // A product of reversible kernels and its reverse are adjoints.
        // Their equal mixture satisfies detailed balance for the whole sweep.
        bool reverse=rng.index(2);
        if (reverse) exchange(true);
        for (size_t r=0;r<beta.size();++r) local_sweep(replica[r],beta[r],reverse);
        if (!reverse) exchange(false);
    }
    vector<double> sample() {
        sweep();
        const auto &a=replica.back();
        double n=a.flips.size(), e=-a.diagonal-n/o.beta;
        int free_faces=std::count(a.counts.begin(),a.counts.end(),0);
        int free_edges=0;
        for (auto ends:lat.ends)
            if (kink_free(a,incident[ends[0]]) && kink_free(a,incident[ends[1]])) ++free_edges;
        vector<double> row={e,std::pow(o.beta*e,2)-n,double(a.valid)/lat.V,
            (0.5*a.active+n/o.beta)/lat.N,double(a.active)/lat.N,
            a.z/lat.E,double(a.valid==lat.V),double(a.odd),n/lat.N,
            double(free_faces)/lat.N,double(free_edges)/lat.E};
        row.insert(row.end(),exchanged.begin(),exchanged.end());
        return row;
    }
    Stats estimate(const vector<double> &v) const {
        Stats stats={{"E_per_face",v[0]/lat.N},{"Cv_per_face",(v[1]-std::pow(o.beta*v[0],2))/lat.N},
            {"Qv_mean",v[2]},{"Bp_mean",v[3]},{"Bp_ab_mean",v[4]},{"sign_x_mean",v[5]},
            {"x_density",(1-v[5])/2},{"sign",1},{"p_all_valid",v[6]},{"p_all_odd",v[7]},
            {"kinks_per_face",v[8]},{"p_face_no_kinks",v[9]},{"p_edge_neighborhood_no_kinks",v[10]}};
        for (size_t r=0;r<exchanged.size();++r)
            stats.emplace_back("pt_swap_rate_"+std::to_string(r)+"_"+std::to_string(r+1),v[11+r]);
        return stats;
    }
};
void rank_probe(const Options &o,int capacity) {
    Honeycomb lat(o.L);
    Fibers f(lat,o.d,capacity);
    std::ifstream file;
    if (o.args.at("rank-input")!="-") {
        file.open(o.args.at("rank-input")); require(file.good(),"cannot open rank input");
    }
    std::istream &in=file.is_open() ? file : std::cin;
    Sector s;
    auto digits=[](Bits &b,int n,int base) {
        require(int(b.size())==n,"rank input width mismatch");
        for (char &c:b) {
            require(c>='0' && c<'0'+base,"invalid rank input digit");
            c-='0';
        }
    };
    while (in>>s.x) {
        require(bool(in>>s.eta>>s.q),"expected x eta q in rank input");
        digits(s.x,lat.E,2); digits(s.eta,lat.N,o.d); digits(s.q,lat.V,2);
        std::cout<<f.lookup(s,lat.good_faces(s.q)).exact.decimal()<<'\n';
    }
}
}
int main(int argc,char **argv) {
    try {
        ty::Options o(argc,argv,{"Kv","replicas","pt-power","init","rank-input","cache-size"});
        ty::require(o.d==2 || o.d==3,"full-space solver supports d=2,3");
        int cap=o.integer("cache-size",50000);
        ty::require(cap>=0,"negative cache size");
        if (o.args.count("rank-input")) {rank_probe(o,cap); return 0;}
        Sampler s(o,cap);
        for (int i=0;i<o.therm;++i) s.sweep();
        std::ostringstream meta;
        meta<<std::setprecision(16)<<",\"Kv\":"<<s.K<<",\"replicas\":"<<s.beta.size();
        meta<<",\"pt_power\":"<<s.pt_power<<",\"init\":\""<<s.init<<"\",\"pt_betas\":[";
        for (size_t r=0;r<s.beta.size();++r) meta<<(r ? "," : "")<<s.beta[r];
        meta<<"]";
        ty::measure(o,[&](){return s.sample();},[&](const ty::vector<double> &v){return s.estimate(v);},meta.str());
    } catch (const std::exception &e) {std::cerr<<e.what()<<'\n'; return 1;}
}

