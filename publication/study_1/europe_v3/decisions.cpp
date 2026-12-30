// Instrument the previous planning policies without changing their definitions.
#include "../europe_v2/strategies.cpp"

namespace timing {
using planning::legal;
using planning::safe;
using planning::future;
enum Rule { Horizon, Strict, Opening, Protection, Visible, Running, Pairs, StrictPairs };
enum Event { None, Absent, Unaffordable, Available, TieStream };
constexpr int Width=20;

bool blocked(const State &s, const Card &a, Mask fabric) {
    return a.heat==4 && !(s.active & fabric);
}

// Apply the insulation gate to both steps of the existing two-card search.
int pair_choice(const Card *cards, const Tables &b, Mask flex, Mask fabric, const uint8_t *offer,
                Mask taken, const State &s, int r, const uint8_t *words, int &pos, bool gate) {
    using Rank=std::tuple<int,int,int>;
    Rank best{};
    int tied[12], count=0, base=future(s,b,flex,r);
    for (int j=0;j<12;++j) {
        int id=offer[j];
        const Card &a=cards[id];
        if ((taken & (Mask(1)<<id)) || !legal(s,a) || (gate && blocked(s,a,fabric))) continue;
        State first=s;
        first.buy(id,cards);
        if (!safe(first,b,flex,r)) continue;
        int gain=base-future(first,b,flex,r)-a.instant;
        Rank rank={gain,-a.cost,gain};
        for (int k=0;k<12;++k) {
            int id2=offer[k];
            const Card &z=cards[id2];
            if (j==k || (taken & (Mask(1)<<id2)) || !legal(first,z)
                || (gate && blocked(first,z,fabric))) continue;
            State second=first;
            second.buy(id2,cards);
            if (!safe(second,b,flex,r)) continue;
            int both=base-future(second,b,flex,r)-a.instant-z.instant;
            rank=std::max(rank,Rank{both,-a.cost-z.cost,gain});
        }
        if (std::get<0>(rank)<=0) continue;
        if (rank>best) { best=rank; count=0; }
        if (rank==best) tied[count++]=id;
    }
    return count ? tied[choose(count,words,pos)] : -1;
}

int operating(const State &s, const Tables &b, Mask flex, int r) {
    return s.direct(b)+b.grid[r][s.imports(b,flex)];
}

void play(const Card *cards,const Tables &b,Mask flex,Mask fabric,const uint8_t *stream,
          int rule,int *out) {
    State s;
    int pos=0,tests=0,buys=0,pump=0,peak=0,imports=0,heat=0,grid=0,other=0,instant=0;
    int first_gate=0,reason=0,first_buy=0,first_ins=0;
    for (int r=0;r<4;++r) {
        Mask taken=0;
        const uint8_t *offer=stream+12*r;
        for (;;) {
            bool any=false;
            for (int j=0;j<12;++j) {
                int id=offer[j];
                if (!(taken & (Mask(1)<<id)) && legal(s,cards[id])) { any=true; break; }
            }
            if (!any || stream[48+tests++]) break;
            auto next = [&](bool gate, int &cursor, Mask ignore=0) {
                return planning::decide(cards,b,flex,fabric,offer,taken|ignore,s,r,
                    gate ? planning::Fabric : planning::Horizon,stream+100,cursor);
            };
            bool gate = rule==Strict || (rule==Opening && r==0) ||
                        (rule==Protection && s.t[W]==0);
            int start=pos;
            int id=rule>=Pairs ? pair_choice(cards,b,flex,fabric,offer,taken,s,r,stream+100,pos,
                                              rule==StrictPairs) : next(gate,pos);
            if (rule==Horizon && !first_gate && !(s.active & fabric)) {
                // A filtered tie can alter the stream even if both choose the same card.
                int probe=start;
                int gated=next(true,probe);
                if (gated!=id || probe!=pos) {
                    first_gate=r+1;
                    reason=(id>=0 && cards[id].heat==4) ? Absent : TieStream;
                }
            }
            if (id<0) break;
            if (blocked(s,cards[id],fabric) && (rule==Visible || rule==Running ||
                (rule==Horizon && reason==Absent && first_gate==r+1 && !first_buy))) {
                State hp=s;
                hp.buy(id,cards);
                Mask alternatives=0;
                for (int j=0;j<12;++j) {
                    int z=offer[j];
                    Mask bit=Mask(1)<<z;
                    if (!(fabric & bit) || (taken & bit)) continue;
                    if (reason==Absent) reason=Unaffordable;
                    if (!legal(s,cards[z])) continue;
                    State a=s;
                    a.buy(z,cards);
                    if (!safe(a,b,flex,r)) continue;
                    if (rule==Horizon) reason=Available;
                    if (rule==Running && operating(a,b,flex,r)>=operating(hp,b,flex,r)) continue;
                    alternatives|=bit;
                }
                // Compare only positive-saving insulation choices. Reuse the pre-choice tie stream.
                if (rule!=Horizon && alternatives) {
                    int cursor=start;
                    int alt=next(false,cursor,~alternatives);
                    if (alt>=0) { id=alt; pos=cursor; }
                }
            }
            if (cards[id].heat==4 && !first_buy) first_buy=r+1;
            if ((fabric & (Mask(1)<<id)) && !first_ins) first_ins=r+1;
            taken|=Mask(1)<<id;
            s.buy(id,cards);
            instant+=cards[id].instant;
            ++buys;
        }
        int g=s.imports(b,flex);
        peak=std::max(peak,g);
        imports+=g;
        heat+=b.heat[s.heat][s.t[W]];
        other+=5*(s.t[Operating]-9);
        grid+=b.grid[r][g];
        s.budget+=s.income(b,g);
        assert(s.budget>=0);
        if (!pump && s.heat==4) pump=r+1;
        if (!r) {
            out[17]=heat+grid+other+instant;
            out[18]=s.budget;
            out[19]=s.heat;
        }
    }
    int result[]={heat+grid+other+instant,1,buys,s.budget,s.heat,pump,4,peak,imports,
                  heat,grid,other,instant,first_gate,reason,first_buy,first_ins};
    std::copy(result,result+17,out);
}
}

extern "C" void compare(int size,int rules,const Card *cards,const Tables *table,Mask flex,Mask fabric,
                        const uint8_t *streams,int *out) {
    #pragma omp parallel for schedule(static)
    for (int i=0;i<rules*size;++i) {
        timing::play(cards,*table,flex,fabric,streams+(i%size)*612,i/size,out+i*timing::Width);
    }
}
