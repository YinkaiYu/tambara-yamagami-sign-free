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
    Sampler(const Options &opt,int cap) : o(opt),lat(o.L),fibers(lat,o.d,cap),
        K(o.real("Kv",0.75)),rng(o.seed) {
        int R=o.integer("replicas",4);
        require(R>=1,"--replicas must be positive");
        for (int r=0;r<R;++r) {
            beta.push_back(R==1 ? o.beta : o.beta*(double(r)/(R-1)));
            replica.push_back(empty_history());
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
    History empty_history() {
        History a;
        a.s=fibers.infinite_temperature(rng); a.counts.assign(lat.N,0);
        require(set_sector(a),"zero rank from microscopic refresh");
        return a;
    }
    double log_trace(const History &a) const {
        return a.odd ? std::log(double(o.d)) : a.log_rank;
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
        if (!set_sector(next)) return;
        double ratio=b*(next.diagonal-a.diagonal)+log_trace(next)-log_trace(a)
                    -(next.bad-a.bad)*std::log(double(o.d));
        if (rng.accept(ratio)) a=std::move(next);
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
    void kinks(History &a,double b,bool global) {
        int p=global ? 0 : rng.index(lat.N);
        if (!active(a,p) || (global && a.active!=lat.N)) return;
        bool add=global ? !a.odd : rng.index(2)==0;
        if (!add && !global && a.counts[p]<2) return;
        History next=a;
        double ratio=0, log_rate=std::log(b*ty::gamma);
        int stop=global ? lat.N : p+1;
        for (;p<stop;++p) {
            for (int k=0;k<(global ? 1 : 2);++k) {
                if (add) {
                    insert(next,p,rng.unit());
                    ratio+=log_rate-std::log(double(next.counts[p]));
                } else {
                    ratio+=std::log(double(next.counts[p]))-log_rate;
                    remove(next,p);
                }
            }
        }
        if (global) next.odd=!a.odd;
        action(next);
        ratio+=b*(next.diagonal-a.diagonal)+log_trace(next)-log_trace(a);
        if (rng.accept(ratio)) a=std::move(next);
    }
    void sweep() {
        for (size_t r=0;r<beta.size();++r) {
            auto &a=replica[r]; double b=beta[r];
            if (b==0) {a=empty_history(); continue;}
            for (int i=0;i<lat.N;++i) kinks(a,b,false);
            kinks(a,b,true);
            for (int kind=0;kind<3;++kind) sector_move(a,b,kind);
            if (a.flips.empty()) {
                History next=empty_history();
                if (rng.accept(b*(next.diagonal-a.diagonal))) a=std::move(next);
            }
        }
        // Unit-interval times stay fixed on exchange. beta^n is their Jacobian.
        for (size_t r=1;r<beta.size();++r) {
            auto &lo=replica[r-1], &hi=replica[r];
            double a=beta[r-1], b=beta[r];
            if (a==0 && !hi.flips.empty()) continue;
            double ratio=(b-a)*(lo.diagonal-hi.diagonal);
            if (a>0) ratio+=(double(lo.flips.size())-double(hi.flips.size()))*std::log(b/a);
            if (rng.accept(ratio)) std::swap(lo,hi);
        }
    }
    vector<double> sample() {
        sweep();
        const auto &a=replica.back();
        double n=a.flips.size(), e=-a.diagonal-n/o.beta;
        return {e,std::pow(o.beta*e,2)-n,double(a.valid)/lat.V,
            (0.5*a.active+n/o.beta)/lat.N,double(a.active)/lat.N,
            a.z/lat.E,double(a.valid==lat.V),double(a.odd)};
    }
    Stats estimate(const vector<double> &v) const {
        return {{"E_per_face",v[0]/lat.N},{"Cv_per_face",(v[1]-std::pow(o.beta*v[0],2))/lat.N},
            {"Qv_mean",v[2]},{"Bp_mean",v[3]},{"Bp_ab_mean",v[4]},{"sign_x_mean",v[5]},
            {"x_density",(1-v[5])/2},{"sign",1},{"p_all_valid",v[6]},{"p_all_odd",v[7]}};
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
        ty::Options o(argc,argv,{"Kv","replicas","rank-input","cache-size"});
        ty::require(o.d==2 || o.d==3,"full-space solver supports d=2,3");
        int cap=o.integer("cache-size",50000);
        ty::require(cap>=0,"negative cache size");
        if (o.args.count("rank-input")) {rank_probe(o,cap); return 0;}
        Sampler s(o,cap);
        for (int i=0;i<o.therm;++i) s.sweep();
        std::ostringstream meta;
        meta<<std::setprecision(16)<<",\"Kv\":"<<s.K<<",\"replicas\":"<<s.beta.size();
        ty::measure(o,[&](){return s.sample();},[&](const ty::vector<double> &v){return s.estimate(v);},meta.str());
    } catch (const std::exception &e) {std::cerr<<e.what()<<'\n'; return 1;}
}

