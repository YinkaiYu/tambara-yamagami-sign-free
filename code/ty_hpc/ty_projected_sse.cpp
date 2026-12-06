#include "cluster_graph.hpp"

namespace {
using namespace ty;

struct Edge { int a,b,seam; };
struct Cut { double time; int site; bool kink; };
struct Segment { double start; int node, spin; };
struct Sampler {
    enum Column {
        energy, heat_moment, density, plaquette, w00, w10, w01, w11, time_one, time_one_w0,
        fm2, fm4, clock2, clock4, clock_re6, clock_angle, clock_abs, sampled_w0,
        sampled_time_one_w0, first_swap_rate
    };
    const Options &o;
    const double beta;
    int L,N,fixed_space,fixed_time,twist;
    bool initial_slice;
    Random rng;
    Graph graph;
    vector<Edge> edges;
    vector<std::array<int,3>> triangles;
    vector<vector<int>> incident;
    vector<int> initial, sub;
    vector<vector<Segment>> lines;
    vector<Cut> flips, cuts;
    std::array<double,8> seam_prob{};
    std::ofstream clock_file;
    Sampler(const Options &opt, double beta_slot, uint64_t seed, bool target) :
        o(opt), beta(beta_slot), L(o.L), N(L*L), fixed_space(o.integer("fixed-space",-1)),
        fixed_time(o.integer("fixed-time",-1)), twist(0), initial_slice(o.get("slice","average")=="initial"),
        rng(seed), incident(N), initial(N), sub(N), lines(N) {
        require(fixed_space>=-1 && fixed_space<=3, "--fixed-space must be 0..3 or -1");
        require(fixed_time>=-1 && fixed_time<=1, "--fixed-time must be 0, 1 or -1");
        twist=std::max(0,fixed_space) | (std::max(0,fixed_time)<<2);
        require(initial_slice || o.get("slice","average")=="average","--slice must be initial or average");
        if (target && o.args.count("dump-clock")) {
            require(L%3==0 && fixed_space<=0, "clock dump requires commensurate L and access to w=0");
            require(o.get("out","") != o.args.at("dump-clock"),"clock and summary require different paths");
            clock_file.open(o.args.at("dump-clock"));
            require(clock_file.good(),"cannot open --dump-clock");
            clock_file << "sweep,w,t,Re_mK,Im_mK\n" << std::setprecision(16);
        }
        const int dx[]={1,0,1}, dy[]={0,1,-1};
        for (int y=0; y<L; ++y) for (int x=0; x<L; ++x) {
            int a=y*L+x;
            sub[a]=mod(x-y,3);
            for (int k=0; k<3; ++k) {
                int u=x+dx[k], v=y+dy[k], b=mod(v,L)*L+mod(u,L);
                int id=edges.size();
                incident[a].push_back(id); incident[b].push_back(id);
                edges.push_back({a,b,int(u>=L) | (v<0 || v>=L ? 2 : 0)});
            }
        }
        vector<int> used(edges.size());
        for (int a=0; a<N; ++a) {
            int b=edges[3*a].b, c=edges[3*a+1].b;
            std::array<int,3> ids={{3*a,3*c+2,3*a+1}};
            assert(edges[ids[1]].a==c && edges[ids[1]].b==b);
            assert((edges[ids[0]].seam ^ edges[ids[1]].seam ^ edges[ids[2]].seam)==0);
            assert(L%3 || (sub[a]!=sub[b] && sub[b]!=sub[c] && sub[c]!=sub[a]));
            for (int e:ids) ++used[e];
            triangles.push_back(ids);
        }
        assert(std::count(used.begin(),used.end(),1)==int(edges.size()));
        if (o.h<0) {
            for (int i=0;i<N;++i)
                initial[i]=L%3==0 ? sub[i]!=0 : ((i%L+i/L)&1);
            if (L%3!=0) for (int i=0;i<N;++i) {
                int local=0;
                for (int e:incident[i]) local+=bond(edges[e],initial);
                if (local>0) initial[i]^=1; // Delta E = -2 |h| local.
            }
        }
        // Antiperiodic time requires odd kink parity on every worldline.
        if (fixed_time==1) for (int i=0;i<N;++i)
            flips.push_back({(i+0.5)/N,i,true});
    }

    bool allowed(int sector) const {
        return (fixed_space<0 || (sector&3)==fixed_space) &&
               (fixed_time<0 || (sector>>2)==fixed_time);
    }
    int bond(const Edge &e, const vector<int> &spin) const {
        return 1-2*(spin[e.a]^spin[e.b]^parity(twist&e.seam));
    }
    double integrated_bonds() const {
        auto spin=initial;
        double z=0;
        for (const auto &e:edges) z+=bond(e,spin);
        for (const auto &f:flips) {
            // A kink reverses its six signed bonds for the remaining time 1-u.
            for (int e:incident[f.site]) z-=2*(1-f.time)*bond(edges[e],spin);
            spin[f.site]^=1;
        }
        return z;
    }

    void cut_lines() {
        cuts=flips;
        auto next=[&]() {return -std::log1p(-rng.unit())/(beta*ty::gamma*N);};
        for (double t=next(); t<1; t+=next())
            cuts.push_back({t,rng.index(N),false});
        std::sort(cuts.begin(),cuts.end(),[](const Cut &a,const Cut &b){return a.time<b.time;});
        graph.reset(N+cuts.size());
        for (int i=0; i<N; ++i) {
            lines[i].clear(); lines[i].push_back({0,i,initial[i]});
        }
        for (size_t k=0; k<cuts.size(); ++k) {
            const Cut &c=cuts[k];
            auto &line=lines[c.site];
            line.push_back({c.time,N+int(k),line.back().spin ^ int(c.kink)});
        }
        for (int i=0; i<N; ++i) graph.join(i,lines[i].back().node,4);
    }

    // Auxiliary-cut heat bath before placing bridges. With cuts fixed, their
    // I+X matrix elements are all one. Flipping each final segment is an
    // involution between time seams if every line has a cut. The spatial
    // seam is free at this stage. Integrate the physical bond action on all
    // eight images, including the d-fold enhancement of (0,0).
    void seam_heat_bath() {
        bool can_toggle=true;
        for (auto &line:lines) if (line.size()==1) {can_toggle=false; break;}
        double signed_time[2][4]={};
        for (const auto &e:edges) {
            const auto &a=lines[e.a], &b=lines[e.b];
            size_t i=0,j=0;
            double start=0;
            while (start<1) {
                bool tail_a=i+1==a.size(), tail_b=j+1==b.size();
                double u=tail_a ? 1 : a[i+1].start, v=tail_b ? 1 : b[j+1].start;
                double end=std::min(u,v);
                double integral=(end-start)*(1-2*(a[i].spin^b[j].spin));
                signed_time[0][e.seam]+=integral;
                signed_time[1][e.seam]+=tail_a!=tail_b ? -integral : integral;
                i+=(u==end); j+=(v==end); start=end;
            }
        }
        double largest=-std::numeric_limits<double>::infinity();
        for (int t=0;t<8;++t) {
            int toggle=(t^twist)>>2;
            double log_w=-std::numeric_limits<double>::infinity();
            if ((!toggle || can_toggle) && allowed(t)) {
                double z=0;
                for (int k=0;k<4;++k) z+=(1-2*parity(t&k))*signed_time[toggle][k];
                log_w=beta*o.h*z+(t==0 ? std::log(double(o.d)) : 0.);
            }
            seam_prob[t]=log_w; largest=std::max(largest,log_w);
        }
        double total=0;
        for (double &v:seam_prob) {v=std::exp(v-largest); total+=v;}
        double pick=rng.unit(), cumulative=0;
        int selected=twist;
        for (int t=0;t<8;++t) {
            seam_prob[t]/=total;
            if (pick>=cumulative && pick<cumulative+seam_prob[t]) selected=t;
            cumulative+=seam_prob[t];
        }
        if ((selected^twist)&4) for (auto &line:lines) line.back().spin^=1;
        twist=selected;
    }

    void bridges() {
        // Vertex order A,B,C. Stored diagonal edge points C -> B.
        for (const auto &tri:triangles) {
            int sites[]={edges[tri[0]].a,edges[tri[0]].b,edges[tri[1]].a};
            size_t pos[3]={};
            double start=0;
            while (start<1) {
                double stop=1;
                Segment seg[3];
                for (int j=0;j<3;++j) {
                    const auto &line=lines[sites[j]];
                    seg[j]=line[pos[j]];
                    if (pos[j]+1<line.size()) stop=std::min(stop,line[pos[j]+1].start);
                }
                double dt=beta*(stop-start);
                int satisfied[3], count=0;
                for (int j=0;j<3;++j) {
                    int k=(j+1)%3, seam=edges[tri[j]].seam;
                    int opposite=seg[j].spin ^ seg[k].spin ^ parity(twist & seam);
                    if (o.h<0) {
                        if (opposite) satisfied[count++]=j;
                    } else if (!opposite && rng.unit() < -std::expm1(-2*o.h*dt))
                        graph.join(seg[j].node,seg[k].node,seam);
                }
                if (o.h<0) {
                    // exp(-3K dt) [1 + (exp(4K dt)-1) sum_j I_sat(j)/2].
                    assert(count==0 || count==2);
                    if (count && rng.unit() < -std::expm1(4*o.h*dt)) {
                        int j=satisfied[rng.index(2)];
                        graph.join(seg[j].node,seg[(j+1)%3].node,edges[tri[j]].seam|8);
                    }
                }
                start=stop;
                for (int j=0;j<3;++j) {
                    const auto &line=lines[sites[j]];
                    if (pos[j]+1<line.size() && line[pos[j]+1].start==stop) ++pos[j];
                }
            }
        }
    }
    void step() {
        cut_lines(); seam_heat_bath(); bridges();
        assert(graph.allowed(twist));
        // Divide Eq. (12) by its common d/2. Every allowed seam has 2^components colorings.
        std::array<uint64_t,8> cumulative{};
        uint64_t total=0;
        for (int t=0;t<8;++t) {
            if (allowed(t) && graph.allowed(t)) total+=t==0 ? o.d : 1;
            cumulative[t]=total;
        }
        twist=std::upper_bound(cumulative.begin(),cumulative.end(),rng.below(total))-cumulative.begin();
        vector<int> color(graph.parent.size());
        for (size_t i=0;i<color.size();++i)
            if (graph.parent[i]==int(i)) color[i]=rng.index(2);
        for (size_t i=0;i<color.size();++i) {
            int r=graph.root(i);
            color[i]=color[r] ^ parity((twist|8) & graph.mask[i]);
        }
        std::copy_n(color.begin(),N,initial.begin());
        auto last=initial;
        flips.clear();
        for (size_t k=0;k<cuts.size();++k) {
            auto c=cuts[k];
            if (color[N+k]!=last[c.site]) {
                last[c.site]^=1; flips.push_back({c.time,c.site,true});
            }
        }
    }
    // Integer sublattice sums identify m_K=0 exactly even for the three complex phases.
    std::array<double,8> moments(const std::array<int,3> &s) const {
        double m=double(s[0]+s[1]+s[2])/N;
        double re=(2.*s[0]-s[1]-s[2])/(2*N), im=std::sqrt(3.)*(s[1]-s[2])/(2*N);
        double r2=re*re+im*im;
        double re3=re*(re*re-3*im*im), im3=im*(3*re*re-im*im);
        double re6=re3*re3-im3*im3;
        return {{m*m,m*m*m*m,r2,r2*r2,re6,r2 ? re6/(r2*r2*r2) : 0.,std::sqrt(r2),re}};
    }
    vector<double> sample(int sweep, double z) {
        int w=twist&3, t=twist>>2;
        std::array<double,7> avg{};
        if (!w) {
            std::array<int,3> s{};
            for (int i=0;i<N;++i) s[sub[i]]+=1-2*initial[i];
            if (clock_file.is_open())
                clock_file<<sweep<<",0,"<<t<<','<<moments(s)[7]<<','<<std::sqrt(3.)*(s[1]-s[2])/(2*N)<<'\n';
            auto accumulate=[&](double dt) {
                auto v=moments(s);
                for (size_t j=0;j<avg.size();++j) avg[j]+=dt*v[j];
            };
            double prev=0;
            if (!initial_slice) {
                auto spin=initial;
                for (const auto &f:flips) {
                    accumulate(f.time-prev);
                    prev=f.time;
                    s[sub[f.site]]-=2*(1-2*spin[f.site]); spin[f.site]^=1;
                }
            }
            accumulate(1-prev);
        }
        double n=double(flips.size()), B=0.5+n/(beta*N);
        double E=-B*N-o.h*z;
        // Conditional seam probabilities at the cut heat bath average over
        // rare seam draws. Use the actual w=0 sample count for spin moments.
        vector<double> v={E,beta*beta*E*E-n,(1-z/(3*N))/2,B};
        for (int a=0;a<4;++a) v.push_back(seam_prob[a]+seam_prob[a+4]);
        v.push_back(std::accumulate(seam_prob.begin()+4,seam_prob.end(),0.));
        v.push_back(seam_prob[4]);
        v.insert(v.end(),avg.begin(),avg.end());
        v.push_back(double(!w));
        return v;
    }
    Stats estimate(const vector<double> &v) const {
        double p=v[sampled_w0], m2=ratio(v[fm2],p), m4=ratio(v[fm4],p);
        double k2=ratio(v[clock2],p), k4=ratio(v[clock4],p);
        Stats s={{"E_per_face",v[energy]/N},{"Cv_per_face",(v[heat_moment]-std::pow(beta*v[energy],2))/N},
            {"x_density",v[density]},{"Bp",v[plaquette]},{"P_w_nonzero",v[w10]+v[w01]+v[w11]},
            {"P_w00",v[w00]},{"P_w10",v[w10]},{"P_w01",v[w01]},{"P_w11",v[w11]},
            {"P_t1",v[time_one]},{"P_t1_given_w0",ratio(v[time_one_w0],v[w00])},{"M2_w0",m2},{"M4_w0",m4},
            {"U4_FM_w0",1-ratio(m4,3*m2*m2)}};
        if (L%3==0) s.insert(s.end(),{{"mK2_w0",k2},{"mK4_w0",k4},
            {"U4_clock_w0",1-ratio(k4,2*k2*k2)},{"Re_mK6_w0",ratio(v[clock_re6],p)},
            {"cos6theta_w0",ratio(v[clock_angle],p)},{"abs_mK_w0",ratio(v[clock_abs],p)}});
        return s;
    }
};

struct Tempering {
    vector<Sampler> replicas;
    vector<double> log_beta_ratio, bonds;

    explicit Tempering(const Options &o) {
        int count=o.integer("pt-replicas",1);
        double minimum=o.real("pt-beta-min",1.2);
        require(count>=1,"--pt-replicas must be positive");
        require(minimum>0 && (count==1 || minimum<=o.beta),
                "--pt-beta-min must be positive and at most --beta for multiple replicas");
        replicas.reserve(count);
        bonds.resize(count);
        for (int r=0;r<count;++r) {
            bool target=r==count-1;
            double beta=o.beta;
            if (!target) beta=r==0 ? minimum : std::exp(std::log(minimum) +
                (std::log(o.beta)-std::log(minimum))*r/(count-1));
            replicas.emplace_back(o,beta,o.seed+r,target);
            if (r>0) log_beta_ratio.push_back(std::log(replicas[r-1].beta)-std::log(beta));
        }
    }

    // A negative sweep denotes thermalization. All slots advance once, and
    // all adjacent pairs are visited once, including during thermalization.
    vector<double> step(int sweep=-1) {
        const bool measure=sweep>=0;
        for (size_t r=0;r<replicas.size();++r) {
            replicas[r].step();
            if (measure || replicas.size()>1) bonds[r]=replicas[r].integrated_bonds();
        }
        auto &target=replicas.back();
        vector<double> row;
        if (measure) row=target.sample(sweep,bonds.back());
        if (replicas.size()==1) return row;

        // Record actual target-sector visits alongside its conditional seam estimator.
        if (measure) {
            row.push_back(double(target.twist==4));
            row.resize(Sampler::first_swap_rate+log_beta_ratio.size());
        }
        for (int phase=0;phase<2;++phase) for (size_t r=phase;r+1<replicas.size();r+=2) {
            auto &a=replicas[r], &b=replicas[r+1];
            double dn=double(b.flips.size())-double(a.flips.size());
            double dE=-a.o.h*(bonds[r]-bonds[r+1]);
            if (a.rng.accept(dn*log_beta_ratio[r]+(a.beta-b.beta)*dE)) {
                std::swap(a.initial,b.initial);
                std::swap(a.flips,b.flips);
                std::swap(a.twist,b.twist);
                std::swap(bonds[r],bonds[r+1]); // The odd phase uses the exchanged energies.
                if (measure) row[Sampler::first_swap_rate+r]=1;
            }
        }
        return row;
    }

    Stats estimate(const vector<double> &v) const {
        Stats result=replicas.back().estimate(v);
        if (replicas.size()>1) {
            double w0=v[Sampler::sampled_w0];
            result.emplace_back("sampled_P_w00",w0);
            result.emplace_back("sampled_P_t1_given_w0",ratio(v[Sampler::sampled_time_one_w0],w0));
            auto rates=v.begin()+Sampler::first_swap_rate;
            result.emplace_back("pt_swap_rate",std::accumulate(rates,v.end(),0.)/log_beta_ratio.size());
            for (size_t r=0;r<log_beta_ratio.size();++r)
                result.emplace_back("pt_swap_rate_"+std::to_string(r)+"_"+std::to_string(r+1),rates[r]);
        }
        return result;
    }
};
}
int main(int argc,char **argv) {
    try {
        ty::Options o(argc,argv,{"fixed-space","fixed-time","pt-replicas","pt-beta-min","dump-clock","slice"});
        Tempering pt(o);
        auto &target=pt.replicas.back();
        std::ostringstream metadata;
        metadata<<",\"fixed_space\":"<<target.fixed_space<<",\"slice\":\""<<o.get("slice","average")<<"\"";
        if (target.fixed_time>=0) metadata<<",\"fixed_time\":"<<target.fixed_time;
        if (pt.replicas.size()>1) metadata<<",\"pt_replicas\":"<<pt.replicas.size()
            <<",\"pt_beta_min\":"<<std::setprecision(17)<<pt.replicas.front().beta;
        for (int i=0;i<o.therm;++i) pt.step();
        int i=0;
        ty::measure(o,[&](){return pt.step(i++);},[&](const ty::vector<double> &v){return pt.estimate(v);},
                    metadata.str());
        if (target.clock_file.is_open()) {
            target.clock_file.flush(); ty::require(target.clock_file.good(),"clock write failed");
        }
    } catch (const std::exception &e) { std::cerr<<e.what()<<'\n'; return 1; }
}

