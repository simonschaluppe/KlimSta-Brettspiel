// Fast cooperative replay of model 1.1.0. All randomness comes from CPython.
// Row layouts correspond to replay.py. Card IDs are positions in cards.csv.
#include <algorithm>
#include <cstdint>
#include <cassert>

using Mask = uint64_t;
struct Card {
    int64_t cost, heat, slot, requires_any, excludes, min_ws, instant, delta[7];
};
enum Track { W, Efficiency, Demand, PV, Storage, Satisfaction, Operating };
enum Rule { Random, Carbon, Protection, Grid, People, Screened };
struct Tables {
    int heat[5][10], hp[5][10], grid[4][64], future[4][64];
    int heating_income[5][10], bill[64], credit[10][10][2];
};
static_assert(sizeof(Card) == 14*8 && sizeof(Tables) == (150+512+64+200)*4);
struct State {
    int t[7]={0,0,4,0,0,3,9}, slots[6]={-1,-1,-1,-1,-1,-1};
    int heat=0, budget=3;
    Mask active=0;

    void buy(int id, const Card *cards) {
        const Card &c = cards[id];
        int prev = -1;
        if (c.slot >= 0) {
            prev = slots[c.slot];
            if (prev >= 0) active &= ~(Mask(1)<<prev);
            slots[c.slot] = id;
        }
        active |= Mask(1)<<id;
        budget -= c.cost;
        if (c.heat >= 0) heat = c.heat;
        for (int j=0; j<7; ++j) {
            int change = c.delta[j] - (prev<0 ? 0 : cards[prev].delta[j]);
            t[j] = std::clamp(t[j]+change, 0, j==Efficiency ? 5 : 9);
        }
    }
    int imports(const Tables &b, Mask flex) const {
        int wp = heat==4 ? b.hp[(t[Efficiency]+4)%5][t[W]] : 0;
        int credit = b.credit[t[PV]][t[Storage]][bool(active & flex)];
        return std::max(0, 4+t[Demand]+wp-credit);
    }
    int income(const Tables &b, int g) const {
        return b.heating_income[heat][t[W]] + b.bill[g] + t[Satisfaction];
    }
    int direct(const Tables &b) const {
        return b.heat[heat][t[W]] + 5*(t[Operating]-9);
    }
};

// random.choice uses rejection sampling from the high bits, even for one option.
int choose(int n, const uint8_t *words, int &pos) {
    int bits = n<2 ? 1 : n<4 ? 2 : n<8 ? 3 : 4;
    for (;;) {
        assert(pos<512);
        int i = words[pos++] >> (8-bits);
        if (i<n) return i;
    }
}

void play(const Card *cards, const Tables &b, Mask flex, const uint8_t *deal,
          const uint8_t *passes, const uint8_t *words, int rule, int *out) {
    State s;
    int pos=0, tests=0, score=0, buys=0, pump=0, rounds=0, peak=0, imported=0;
    for (int r=0; r<4 && s.budget>=0; ++r) {
        Mask taken=0;
        for (;;) {
            int legal[12], count=0;
            for (int i=0; i<12; ++i) {
                int id = deal[12*r+i];
                const Card &c = cards[id];
                if (!(taken & (Mask(1)<<id)) && c.cost<=s.budget && c.min_ws<=s.t[W]
                    && (!c.requires_any || (s.active & c.requires_any)) && !(s.active & c.excludes))
                    legal[count++]=id;
            }
            if (!count || passes[tests++]) break;
            int tied[12], n=0, best=0, price=0;
            int g=s.imports(b,flex);
            for (int i=0; i<count; ++i) {
                int id = legal[i];
                if (rule==Random) { tied[n++]=id; continue; }
                State trial=s;
                trial.buy(id,cards);
                int gain=0;
                if (rule==Protection) gain=trial.t[W]-s.t[W];
                else if (rule==People) gain=trial.t[Satisfaction]-s.t[Satisfaction];
                else {
                    int after=trial.imports(b,flex);
                    if (rule==Grid) gain=g-after;
                    else {
                        if (rule==Screened && trial.budget+trial.income(b,after)<0) continue;
                        gain=(4-r)*(s.direct(b)-trial.direct(b))
                             + b.future[r][g]-b.future[r][after]-cards[id].instant;
                    }
                }
                if (gain<=0) continue;
                if (gain>best || (gain==best && cards[id].cost<price)) {
                    n=0; best=gain; price=cards[id].cost;
                }
                if (gain==best && cards[id].cost==price) tied[n++]=id;
            }
            if (!n) break;
            int id=tied[choose(n,words,pos)];
            taken |= Mask(1)<<id;
            s.buy(id,cards);
            score += cards[id].instant;
            ++buys;
        }
        int g=s.imports(b,flex);
        peak=std::max(peak,g);
        imported+=g;
        score += s.direct(b)+b.grid[r][g];
        s.budget += s.income(b,g);
        if (!pump && s.heat==4) pump=r+1;
        ++rounds;
    }
    int result[]={score, s.budget>=0, buys, s.budget, s.heat, pump, rounds, peak, imported};
    std::copy(result, result+9, out);
}

extern "C" void run(int size, const Card *cards, const Tables *tables, Mask flex,
                    const uint8_t *streams, int *out) {
    #pragma omp parallel for schedule(static)
    for (int i=0; i<6*size; ++i) {
        auto stream = streams + (i%size)*(48+52+512);
        play(cards, *tables, flex, stream, stream+48, stream+100, i/size, out+i*9);
    }
}
