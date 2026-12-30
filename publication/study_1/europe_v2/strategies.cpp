// Use the frozen cooperative rules, scoring tables and random streams.
#include "../europe_v1/replay.cpp"
#include <tuple>

namespace planning {
enum Policy { Horizon, Value, Fabric, Pair };

bool legal(const State &s, const Card &c) {
    return c.cost<=s.budget && c.min_ws<=s.t[W]
        && (!c.requires_any || (s.active & c.requires_any)) && !(s.active & c.excludes);
}

// Income stays constant without purchases, so checking the endpoint suffices.
// Include the remainder of this round. The purchase itself must be affordable.
bool safe(const State &s, const Tables &b, Mask flex, int r) {
    return s.budget+(4-r)*s.income(b,s.imports(b,flex))>=0;
}
int future(const State &s, const Tables &b, Mask flex, int r) {
    return (4-r)*s.direct(b)+b.future[r][s.imports(b,flex)];
}

int decide(const Card *cards, const Tables &b, Mask flex, Mask insulation, const uint8_t *offer,
           Mask taken, const State &s, int r, int policy, const uint8_t *words, int &pos) {
    int tied[12], count=0;
    int base=future(s,b,flex,r);
    using Rank=std::tuple<int,int,int,int>;
    Rank best{};
    for (int j=0; j<12; ++j) {
        int id=offer[j];
        const Card &a=cards[id];
        if ((taken & (Mask(1)<<id)) || !legal(s,a)) continue;
        if (policy==Fabric && a.heat==4 && !(s.active & insulation)) continue;
        State first=s;
        first.buy(id,cards);
        if (!safe(first,b,flex,r)) continue;
        int gain=base-future(first,b,flex,r)-a.instant;
        Rank rank={0,gain,-a.cost,gain};
        if (policy==Value && gain>0) {
            // Zero-price improvements first. 12 is divisible by every positive card price.
            rank={a.cost==0, a.cost==0 ? 12*gain : 12*gain/a.cost, gain, -a.cost};
        }
        if (policy==Pair) {
            // Only play the first card. A pass can still end the round before the second.
            for (int k=0; k<12; ++k) {
                int next=offer[k];
                if (k==j || (taken & (Mask(1)<<next))) continue;
                const Card &z=cards[next];
                if (!legal(first,z)) continue;
                State second=first;
                second.buy(next,cards);
                if (!safe(second,b,flex,r)) continue;
                int total=base-future(second,b,flex,r)-a.instant-z.instant;
                rank=std::max(rank,Rank{0,total,-a.cost-z.cost,gain});
            }
        }
        if (std::get<1>(rank)<=0) continue;
        if (rank>best) { best=rank; count=0; }
        if (rank==best) tied[count++]=id;
    }
    return count ? tied[choose(count,words,pos)] : -1;
}

void play_policy(const Card *cards, const Tables &b, Mask flex, Mask insulation,
                 const uint8_t *stream, int policy, int *out) {
    State s;
    int pos=0, tests=0, buys=0, pump=0, peak=0, imports=0;
    int heating=0, grid=0, operating=0, instant=0;
    for (int r=0; r<4; ++r) {
        Mask taken=0;
        const uint8_t *offer=stream+12*r;
        for (;;) {
            bool any=false;
            for (int j=0;j<12;++j) {
                int id=offer[j];
                if (!(taken & (Mask(1)<<id)) && legal(s,cards[id])) { any=true; break; }
            }
            if (!any || stream[48+tests++]) break;
            int id=decide(cards,b,flex,insulation,offer,taken,s,r,policy,stream+100,pos);
            if (id<0) break;
            taken |= Mask(1)<<id;
            s.buy(id,cards);
            instant+=cards[id].instant;
            ++buys;
        }
        int g=s.imports(b,flex);
        peak=std::max(peak,g);
        imports+=g;
        heating+=b.heat[s.heat][s.t[W]];
        operating+=5*(s.t[Operating]-9);
        grid+=b.grid[r][g];
        s.budget+=s.income(b,g);
        assert(s.budget>=0);
        if (!pump && s.heat==4) pump=r+1;
    }
    int result[]={heating+grid+operating+instant,1,buys,s.budget,s.heat,pump,4,peak,imports,
                  heating,grid,operating,instant};
    std::copy(result,result+13,out);
}
}

extern "C" void plan(int size, const Card *cards, const Tables *tables, Mask flex, Mask insulation,
                     const uint8_t *streams, int *out) {
    #pragma omp parallel for schedule(static)
    for (int i=0;i<4*size;++i) {
        planning::play_policy(cards,*tables,flex,insulation,streams+(i%size)*612,i/size,out+i*13);
    }
}
