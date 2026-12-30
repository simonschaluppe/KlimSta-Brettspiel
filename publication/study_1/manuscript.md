% Computational Playtesting of The Renovation Game: Engineering Fidelity, Strategic Trade-offs and Learning Objectives

Should a team insulate a building before replacing its gas boiler? The Renovation Game lets players compare electricity demand, cumulative emissions and operating costs. We tested whether its rules reward the reasoning that designers intend to teach. We checked scoring equations, reversed purchases and simulated 246,000 games, followed by 240,000 starts in alternative settings and 50,000 focused on heat pumps. On 10,000 matched deals, choosing the largest projected carbon saving at each step led to a solvent finish below 300 points in 33.28% of games. Checking the next bill raised this share to 97.61%. Final scores agreed on 3,345 of 3,366 common completions. In the reference building, installing the pump first increased electricity imports yet saved 55–130 points across all 85 affordable order comparisons. With higher initial protection and deep insulation, the preferred sequence could reverse. The game makes the cost of delaying fuel switching visible but gives little incentive to assess whether the building is ready for a heat pump. We propose asking players to explain when the preferred order changes. Transfer to an unfamiliar building remains untested.

# Introduction

A team can insulate a building this round and replace its gas boiler next round, or reverse the order. Insulation reduces the heat that any future system must supply. Changing the fuel first alters the emissions avoided by every subsequent unit of insulation. Both paths lead to the same building. Can the order alone decide whether the team meets a cumulative emissions target? A card that awards a fixed number of points for insulation would conceal this decision.

In The Renovation Game, players share a building, move markers and consult printed tables. One of the cheapest ways to eliminate direct heating points is to switch to green gas. Its high running cost is deliberate. The group must ask a second question before buying the card. Will enough money remain to pay the bill? A playtest can establish whether the consequences of overlooking that question are visible. It can also reveal when a group receives a misleading reward despite reasoning correctly about the building.

Serious games can organise activity around repeated judgements, actions and feedback [1]. Constructive alignment asks how a particular action relates to an intended learning outcome and to its assessment [2]. For a renovation game, a useful design test is whether a player who understands a dependency could make a different prediction from one who treats technologies independently. A battery provides a simple example. If the board rewards a battery equally with and without rooftop generation, it offers little reason to ask where the stored electricity comes from. Even a reward that depends on generation can mislead players if it counts the same energy twice.

## Related games and the design problem

GO2Zero places energy retrofitting in a district where participants represent parties with different interests and resources [3]. Net-Zero Home Race brings technical, financial and behavioural considerations together in a residential retrofit board game [4]. These examples establish both the multi-actor setting and the individual building as productive scales for game design. The present study takes the building as its unit of analysis and asks how to examine the calculations that connect a move to its consequences. It treats the group as a single decision maker to isolate the effects of card availability, timing and scoring.

Two engineering relationships motivate this focus. In existing buildings, the temperature required by the heat emitters affects heat-pump performance. Both the envelope and individual radiators can influence that temperature [5]. Likewise, the share of photovoltaic (PV) generation consumed on site depends on the coincidence of supply and demand. Storage can increase this share by shifting energy to a later use [6]. The physical mechanisms operate at finer resolution than a board with ten marker positions. A game can preserve the direction of a relationship while losing a distinction between adjacent choices. It can also introduce a reward that the physical mechanism would preclude.

Automated playtesting provides a way to investigate these risks before studying what people learn. For example, de Mesentier Silva and colleagues used agents with different strategies to expose unexpected situations in a commercial board game [7]. Computational tests of an educational game can also ask whether the scoring rules reward the reasoning that designers hope to encourage. An especially important case arises when a strategy produces attractive scores by failing on difficult deals. Comparing its surviving games with a more reliable strategy can give a misleading account of the choices available to a group.

## Research questions

RQ1 asks which relationships between heat demand, technology, generation and storage survive translation to tabletop rules. We compare the board with explicit engineering equations and test combinations of cards. RQ2 asks how purchase order and a check of the next operating budget affect the probability of finishing below the game’s benchmark. We reverse purchases and compare decision rules on matched deals. Exploratory analyses examine changes in the starting conditions and a specific design question. If the intended lesson is to assess the building before installing a heat pump, when does the game actually reward insulating first?

# Methods and material

## A cooperative renovation in four rounds

We used the November print file of the KlimSta rulebook [8, pp. 6–21] and the corresponding version 1.1.0 implementation [9]. The game is designed for ages 14 and above. A group renovates a residential building of approximately 1,000 m² over four rounds representing roughly five years each. The building initially has gas heating, no improvements to thermal protection, no local generation or storage and a budget of three. The group seeks the lowest cumulative greenhouse-gas score. The manual offers a total below 300 as a challenging benchmark. A solvent team can complete the game above this value.

The deck contains 56 distinct measures. Insulation, windows, ventilation, heat generation, heat distribution and roof use each occupy one slot. Efficiency, flexibility and occupant satisfaction each allow several cards. The cooperative group receives twelve new cards per round from one shuffled deck. It may install any number of affordable cards subject to prerequisites and exclusions. Unused offers are discarded. Eight cards never appear. The end of each round separates a purchase decision from its financial consequences (Figure 1).

@1 The building board, the standard insulation card and one cooperative round. The shield adds three protection levels and the cloud adds 20 installation points once. The price is one budget unit. German print components from the KlimSta set [9].

Replacing a card costs its full price and changes each persistent marker by the difference between the new and old effects. Previously charged installation points remain in the total. For example, replacing standard insulation with protection +3 and installation +20 by conventional insulation with +4 and +30 moves protection by one and leaves a cumulative installation charge of 50. The model allows a replacement even if one attribute declines, since there is no complete ordering of multi-attribute cards. It checks prerequisites at installation. Markers stop at their limits after each change, so reversing a previous move need not restore the original state.

The print material and the calculation workbook differ in a few places. The implementation uses the printed prices of three for conventional ambitious insulation and one for the lift. Either shared or private charging infrastructure permits bidirectional charging. Where illustrations conflict, the card symbols and worked arithmetic govern. In particular, the decentralised air-source heat pump adds one efficiency level. In the worked example the three protection levels come from insulation. Supplementary Table S1 gives every price, effect, prerequisite, exclusion and source position.

## Translating energy quantities into moves

We separated effects paid once from effects that persist until a card is replaced. For each physical dependency we identified the marker a player changes, the table the group reads and the account that receives the result. A change to thermal protection can affect either direct heating points or the electricity account. A change to satisfaction affects spending power. Both can alter a later decision, but only one enters the current emissions calculation directly.

The nominal scales come from the manual and the design workbook [8], [9]. A protection step represents an annual reduction of 20 kWh per square metre. Electricity demand, PV generation and grid imports use steps of 5 kWh per square metre per year. One point nominally represents 1 kg CO₂e per square metre over the relevant scoring period. The workbook labels energy by net area and emissions by gross area without an explicit conversion in the scoring tables. We therefore use one common reference area for the arithmetic checks and report outcomes in game points. The budget is a relative resource. Neither the investment prices nor the installation credits have been independently calibrated to a construction project.

Let w denote thermal protection from 0 to 9, and f the assumed emission factor in kg CO₂e per kWh of useful heat. The nominal annual demand Q and the five-year direct heating score H are

$ Q(w) = 200 − 20w                 H(w, f) = 5 Q(w) f

Natural gas uses 0.20, biomass and district heating each use 0.05, and green gas uses zero in this scenario. These are design assumptions. In particular, assigning zero to green gas is a strong simplification of the supply chain. A heat pump also contributes zero direct heating points. Its electricity is charged through the grid. If C is the coefficient of performance, the nominal electricity requirement in grid units is Q(w)/(5C). The workbook specifies C values of 2, 2.5, 3.333, 4.54545 and 6.66. These levels abstract from weather, source temperature, distribution temperatures and operating conditions.

The electricity marker d starts at 4 and represents a load of 4 + d units before heat-pump use. Let U denote the board lookup for heat-pump electricity, zero for other systems. Let v denote PV and s storage or flexibility. Each of d, v and s ranges from 0 to 9. The board gives a direct-use credit of half the PV level rounded down. The ordinary storage credit L is the smaller of s and v. Flexible storage management removes this restriction and sets L equal to s. The grid import g is

$ g = max(0, 4 + d + U − ⌊v/2⌋ − L)

The grid table converts g to points using nominal intensities of 0.100, 0.050, 0.030 and 0.015 kg CO₂e/kWh in successive rounds. We refer to the four factors as a scenario, without assigning calendar years or forecasting a grid mix. One grid unit corresponds to 25 kWh per square metre over a round. A surplus receives no additional credit. The model has no hourly dispatch, battery state of charge or export revenue.

Let I denote the sum of installation entries in the current round, o the operating marker starting at 9, and G the grid score from that round’s table. The points added to the total are

$ P = I + H + G + 5(o − 9)

For the card in Figure 1, three protection levels reduce gas heating from 200 to 140 points. An unchanged grid charge of 20 and the one-off installation entry of 20 bring the first round to 180, compared with 220 without renovation. In the next round the team retains the full 60-point heating saving.

The last term in the score equation can be negative. For example, the shared electric-car infrastructure card lowers o by six levels while adding electrical demand and flexibility. Its recurring credit represents an assumed benefit outside the electricity account. The game also permits negative installation values for some materials. We retained these conventions and separated the components of negative totals. Cooling, material replacement cycles and a full inventory of mobility emissions lie outside the calculation.

At settlement the team adds the heating and grid budget entries and the satisfaction level to its unspent funds. At zero protection, buying green gas for two of the opening three units leaves one. Direct heating scores zero points, yet the heating bill costs 18 units. The grid costs one and satisfaction adds three. The balance is 1 − 18 − 1 + 3 = −15. The team can legally buy the card and still lose at settlement. This contrast is intentional. The design asks players to distinguish a purchase price, a recurring cost and an emissions score. The implied price of green gas is a teaching assumption.

## Technical checks and controlled sequences

We tested the direct heating tables at all ten protection levels for four fuels. We compared the 50 heat-pump cells with both the common heat-demand equation and the heat-pump worksheet’s own demand series. We counted adjacent ties and reversals along both axes. For grid scoring we checked all 36 import levels in each round against the unrounded product of imports, intensity and duration. The comparisons isolate rounding from differences in the underlying quantities. They test consistency with stated assumptions, without establishing how closely the reference building represents observed stock.

For PV we tested all 100 combinations of generation and storage levels under the ordinary rule. With direct use D equal to the integer part of v/2, a lossless store supplied only by the panels can deliver at most min(s, v − D) further units under the game’s scaling. Thus total PV use cannot exceed v before the demand limit is applied. This is a deliberately generous bound. A real store may shift less. We separated the flexible management exception because it permits a credit even without local generation.

We then isolated three pairs of measures. For each pair we played neither card, A alone, B alone and both in the same round. We also installed A followed by B and reversed their order in consecutive rounds. The heat-pump comparison began after a common round of standard insulation to satisfy the radiator’s protection requirement. We transposed the focal cards between offers, since a card discarded in one round cannot be offered again. All other offers were held fixed within each order comparison and ignored. We verified each purchase, checked balances after all four settlements and required identical final active cards, heating and technical markers in the two orders. The final budget was allowed to differ.

## Decision rules and study design

An exploratory pilot of 3,700 games identified a high failure rate when a simulated team pursued carbon savings alone. We developed a one-round budget check after inspecting the pilot. We then fixed the main protocol locally, before generating new deals. The primary prediction was that this check would increase the share of starts completing below 300. We also expected fewer failures ending with green gas installed. We did not pool the pilot with the main data or preregister the study publicly.

We compared six rules. Random selects uniformly among legal cards. Protection selects the largest increase in thermal protection, Grid the largest immediate reduction in grid imports, and Satisfaction the largest improvement on that marker. Carbon ranks each card by the points saved if the current building and the proposed alternative were each left unchanged through round four. It uses each remaining round’s grid table and subtracts the new installation entry once. It ignores future offers and the cost of operating the building when ranking choices. All purchases must still be affordable.

Screened carbon uses the same calculation but rejects a candidate if settling immediately after its purchase would make the budget negative. It assumes no further purchases this round. A later purchase must pass a fresh check. The screen does not forecast subsequent settlements or search for combinations that would rescue an initially unaffordable settlement. Directed rules require a strictly positive gain. They break ties by lower purchase cost and then by uniform random choice. If no qualifying card remains, the group stops buying for that round.

An additional probability p of ending the purchasing phase applies before each choice with legal options. This represents an experimental interruption, without any estimate of human passing behaviour. We used separate pseudorandom streams for offers, choices, passes and, where applicable, pile selection. Each strategy receives the same planned cooperative hands for a given seed. The pass stream runs across rounds. Strategies making different numbers of purchases can consequently encounter a pass in different rounds.

The main cooperative comparison used 10,000 seeds from 2,100,000 through 2,109,999 at p = 0.05. Repeating all six rules at p = 0 and 0.25 gave 180,000 starts across three conditions. A further 60,000 starts at p = 0.05 imposed a common limit of one purchase per round. This tests whether giving every rule the same ceiling changes the comparison, although the rules can still differ in how often they buy.

Two secondary comparisons used 500 seeds per rule and mode at p = 0.05. In creative mode the whole inventory is visible and each card can be used once. Variation comes from choices, ties and passes. In expert mode the group chooses a category before seeing up to three cards, installs at most one and discards the rest. We allow repeated visits to a pile, partial final draws and further draws after declining an offer. Directed rules rank piles by the mean positive gain over all remaining cards, assigning zero to illegal and non-beneficial cards. Random chooses uniformly among piles containing a legal option. Passing precedes pile choice. The two modes added 6,000 starts, bringing the original study to 246,000.

## Exploratory changes to the starting conditions

We replayed the 10,000 primary deals under each of four changes, one at a time, with all six rules and p = 0.05. First, we started at protection level three, equivalent to standard insulation already embodied in the building. This initial condition occupied no card slot and incurred no new cost or installation points. Second, we used the final grid intensity of 0.015 kg CO₂e/kWh throughout, retaining the grid charges. Third, we charged two extra budget units each round while the original fossil gas boiler remained. This exactly absorbed the untouched building’s usual surplus. Fourth, we reduced the starting budget from three units to two.

We recalculated choices and settlements with the same offers and random seeds. All green-gas entries remained unchanged. The four variations added 240,000 simulated starts. A replay of the 60,000 reference starts verified every recorded outcome and contributed no additional observations. These exploratory settings test the sensitivity of the game to its assumptions. They do not represent forecasts of energy prices or supply.

## Should the heat pump wait for insulation?

In a separate exploratory test we paired each of five heat pumps with each of six insulation cards in rounds 1–2, 2–3 and 3–4. As in the controlled sequences, we bought only those cards and required both orders to be affordable. We repeated the 90 comparisons at each initial protection level from zero to four. The existing protection occupied no slot, so a gain of up to five levels still fitted on the board. We repeated all settlements with pump demand calculated from the common heat equation to check whether the discrepancy in the printed table determined the preferred order.

After the second purchase, operating scores agree and both teams have incurred the same installation entries. Let H be the gas points after insulation and U the extra grid units used by the pump before insulation. At grid intensity F in g CO₂e/kWh, the points saved by buying the pump first, before rounding grid points, are

$ Δ = H − 25 U F / 1000

Positive values favour switching first. We varied only the intensity during the interval between purchases. The crossover is the value of F at which Δ equals zero. For game outcomes we used the rounded grid tables.

We next used the original 10,000 deals, discarding unused offers after each round. Three rules sought at most one pump and one insulation card, choosing the first affordable option in hand order for each category. They ignored other cards and never passed at random. Pump priority tried the pump first each round, then insulation. Insulation first reversed the priority and required protection level three before buying a pump. Wait a round required level three at the start of the round. We reran Pump priority with hypothetical surcharges of one and two budget units for buying a pump below level three. Both waiting rules avoided this charge by design. These five runs added 50,000 starts. Unlike the controlled reversals, they could yield different final buildings.

## Outcomes and reproducibility

We report completion and completion below 300 over all starts. We summarise final scores only for solvent four-round games. For each seed we subtract Carbon’s indicator for completion below 300 from the corresponding Screened carbon indicator. The primary estimate is the mean of these differences. For score contrasts we include only seeds on which both policies completed. The unit of analysis is a whole seed, including its deal and random choices. The approximate 95% Monte Carlo intervals use the paired mean plus or minus 1.96 sample standard errors. At 10,000 independent seeds the maximum standard error of an individual proportion is 0.5 percentage points. At 500 it is 2.24 points. The intervals quantify simulation precision for these rules alone. Secondary comparisons are descriptive.

We ran the model in Python 3.13.6. Seventeen automated tests, a replay of the pilot and a comparison against the archived inputs checked the implementation. The worked example on printed pages 15–19 yielded 177 and 19 points, a cumulative 196 and successive budgets of four and six. We reproduced the main run from a clean checkout and compared the resulting files byte for byte. The supplement includes the protocol, inputs, scripts, outcomes by seed and component, and the controlled sequences.

For an exploratory analysis of purchases, we replayed the 60,000 primary starts and checked each against its stored outcome. We counted a card or category once per game if purchased at any point, including cards later replaced. We report the proportion of all starts alongside the corresponding proportion among completions (Figure S3 reports card-specific rates for all starts). A longer game provides more buying opportunities. To examine this difference we also counted how often each card was chosen when it was legal at a step where a purchase occurred. Passes and stops supplied no such step. We also compared mean scores with and without each card among finishers within a rule, an exploratory association susceptible to selection and differences in timing.

After examining the table discrepancies, we performed two additional diagnostics on completed carbon games at p = 0.05 in the standard cooperative setting. We recomputed grid points first with the ordinary PV credit capped at generation, leaving the flexible exception intact, and separately with heat-pump demand calculated from the common heat equation and rounded to the nearest grid unit. Both calculations retained the actual purchases and budgets. They quantify exposure to a scoring convention. They cannot establish how a team would respond to a changed rule.

# Results

## What the tables preserve

All 40 direct heating entries agreed with the nominal equation. At the starting protection level, gas scores 200 per round and biomass 50. Raising protection by three steps saves 60 per round with gas and 15 with biomass. Over four rounds the same improvement therefore saves 240 direct points with gas and 60 with biomass (Figure 2B). District heating and biomass tie on direct points at every level despite their different budget consequences. All 144 electricity entries were within half a point of the unrounded scenario products. With no purchases, eight grid units added 20, 10, 6 and 3 points to four rounds of gas heating, yielding 839.

The heat-pump table (Figure 2A, C) never increased electricity use when either efficiency or protection improved. Five of 45 adjacent protection comparisons and eight of 40 adjacent efficiency comparisons tied. The table used a starting demand of 180 kWh/m² per year, one step below the 200 used for other heating systems. All 50 entries matched the rounded calculation based on 180 − 20w. Relative to the common demand equation the mean absolute deviation was 1.25 grid units, with a maximum of two. At maximum protection every pump had zero electricity demand on the board, although the common equation still assigns 20 kWh/m² per year of useful heat.

Storage alone earned no ordinary credit without PV. In 48 of the 100 marker combinations, however, the sum of direct and storage credits exceeded production before the grid floor applied. These combinations form a table audit, not a frequency estimate for play. A reachable example uses the small PV and battery cards. Two PV units give one unit of direct use and permit two further units of storage credit. The starting load falls from eight to five grid units. Even perfect use of both PV units could only lower it to six under the stated boundary (Figure 2D).

@2 Engineering checks. A. The pump worksheet starts one protection step below the common heat equation. B. Four rounds at fixed protection. Pump points are the extra grid points above eight base units without PV. The comparison excludes purchases and bills. C. Five lookup values against continuous demand at protection level three. D. Excess PV credits in grid units before the import floor. The outline marks small PV with a small battery.

## Combinations and order

Table 1 distinguishes the effect of combining two cards from the effect of delaying one. Installing standard insulation at the outset saved 220 points over four rounds with gas but only 40 if biomass was installed at the outset as well. The same 20 installation points were charged in each comparison. With the lower heating factor, annual demand savings had less influence on the final result.

!1 Four-round totals in controlled games. “Both” means installation together at the first opportunity. Arrows indicate consecutive rounds. The last row includes common insulation in round one.

Reversing insulation and biomass changed the final score by 90 points (Figure 3). The opening round added 180 points with insulation first and 70 with biomass first. The biomass-first path incurred the 20 installation points for insulation in round two. From the second settlement onward the two buildings had identical recurring scores. Their remaining budgets were 13 and 12 respectively after four rounds. Only the biomass-first sequence finished below 300.

@3 Cumulative points for two orders of the same purchases. The dashed line marks 300. Both buildings have standard insulation and biomass heating from round two onward.

PV before storage saved two points compared with storage before PV. Both paths remained well above the benchmark. In the third comparison, installing the pump before the radiator saved 125 points. With the pump in place, the radiator reduced its electricity requirement at protection level three from twelve to ten grid units. With gas still in place, the radiator alone had no scoring effect. Installing both together improved the four-round total by six points relative to the pump alone. Most of the order difference arose from delaying the switch away from gas.

## Solvency and the distribution of scores

Figure 4 compares the chance of finishing below 300 with the spread of scores among those who finished. At p = 0.05, Carbon completed 3,368 of 10,000 games and finished below 300 in 3,328. Screened carbon completed 9,841 and finished below 300 in 9,761 (Table 2). The check added 6,435 benchmark successes and lost two on matched deals. The net increase was 64.33 percentage points (95% Monte Carlo interval 63.39 to 65.27). Of 6,632 Carbon failures, 6,425 ended with green gas installed. Of 159 screened failures, 21 ended with green gas and 138 with district heating. On all 6,435 deals that met the benchmark only with screening, Carbon had failed financially. At failure 6,328 of these buildings used green gas (98.34%) and 107 used district heating. The installed system identifies the state at failure. Several purchases could have contributed to that state.

!2 Cooperative play at p = 0.05. Each rule had 10,000 starts. Target counts solvent finishes below 300. Buys gives mean purchases per start. Mean gives points per completion. The last two columns give the number of deals completed by both the rule and Random and the mean score difference on those deals. Negative differences favour the rule.

@4 Cooperative play at p = 0.05. A. Shares of all starts, including insolvencies. B. Scores of solvent finishers. The dot marks the median, the thick line the middle 50% and the thin line the 5th to 95th percentiles. The dashed line marks 300. See Table 2 for denominators.

The comparison with Random shows why both outcomes matter. On 2,814 shared completions Carbon averaged 313.41 points less than Random. Across all starts their benchmark rates differed by only 0.86 percentage points (95% Monte Carlo interval −0.43 to 2.15). Protection, Grid and Satisfaction always finished. Only Protection reached the benchmark, doing so on 2,301 deals. Random and Protection had similar medians of 350 and 341, respectively. Their middle halves spanned 289 and 85 points. The wider spread under Random placed more finishes below 300 as well as more in the high-score tail.

The ranking also depended on where we set the benchmark. In an exploratory comparison we held every purchase fixed and varied only the score threshold (Figure S6). At 300 points, 32.42% of Random starts and 23.01% of Protection starts finished below the threshold. At 350 points, those shares were 39.45% and 55.50%. Carbon changed little over this range because only 40 of its completions scored 300 or more.

@5 A. Percentage of the original 10,000 starts still solvent after each settlement. Protection, Grid and Satisfaction remained at 100% throughout. B. Completion on paired deals. The upper right cell counts deals completed only after introducing the screen. A solvent finish counts here at any score.

The mean completed score fell from 57.22 to 51.56 under screening. Restricting the comparison to 3,366 common completions reversed the sign. Screened carbon scored 0.41 points higher on average (95% Monte Carlo interval 0.18 to 0.64). The totals were identical on 3,345 deals, higher with screening on 17 and lower on four. Screening brought 6,475 additional deals to completion and lost two (Figure 5B). The additional games averaged 48.41 points. Those extra completions explain why the overall mean favoured Screened carbon.

The two rules diverged at the first settlement (Figure 5A). Carbon lost 2,303 games immediately, 2,125 with green gas installed. Screening prevented all first-round failures. It still left some buildings exposed in later rounds. Of its 159 failures, 136 occurred in round two with district heating. All 21 of its failures with green gas occurred at the final settlement.

## Which measures did the rules buy?

The strategies reached different outcomes in part because they worked on different parts of the building (Figure 6A). Grid bought a roof measure in 97.9% of starts and a flexibility measure in 98.6%. Its median final import was zero. It never replaced the gas boiler or improved thermal protection, so every game still accumulated 800 direct heating points. For Screened carbon, the corresponding medians among completions were nine grid units in the last round and zero direct heating points over all four rounds.

The intended green-gas penalty is easy to overlook if only completed games are examined (Figure 6B). Carbon bought the card in 6,587 of 10,000 starts. Only 162 of those games finished, so the card appeared in just 4.81% of Carbon’s 3,368 completions. Screened carbon bought it in 232 starts, all in rounds three or four. The difference persisted when we restricted the comparison to purchases at which green gas was legal. Carbon selected it on 6,587 of 10,803 such occasions (61.0%), against 232 of 13,644 (1.7%) for Screened carbon. A card could remain available over several decisions in the same round.

@6 A. Share of all primary starts in which a rule bought at least one card from a given category. Dashes indicate no purchases. A game can contribute to several categories. B. Prevalence of green gas under two denominators. The three omitted rules never bought it.

## Negative totals and sensitivity checks

Screened carbon returned 2,498 negative totals. All had a recurring operating credit and 2,012 also had a net installation credit. Among negative games the mean components were 2.22 heating points, 89.47 electricity points, −98.23 operating points and −15.05 installation points. The resulting mean was −21.59. Negative values therefore arose from the treatment of credits within the scoring boundary.

In the additional fixed-purchase checks, limiting ordinary PV credit raised scores for 5,168 of 9,841 screened completions, by 1.38 points on average across all completions. No game crossed 300 and 155 ceased to be negative. Using the common heat-demand equation instead raised scores in 9,390 completions, by 6.98 points on average across all completions. One game crossed 300 and 667 ceased to be negative. The distinction between a negative and a non-negative total was more sensitive to these conventions than the 300-point classification.

The screening advantage persisted across the other cooperative conditions (Table 3). With more frequent passing, Carbon completed more games but achieved a higher median score among completions. Under a one-purchase limit, Carbon reached the benchmark on 48.09% of starts and Screened carbon on 93.02%. The size of the difference thus depended on how many opportunities a team had to intervene.

!3 Completion below 300 as a percentage of all starts. Differences are paired percentage points with 95% Monte Carlo intervals. Each comparison uses 10,000 seeds.

With all cards visible, Carbon failed on all 500 creative starts, each ending with green gas. Its mean final score is undefined. Screened carbon finished all 500 and reached the benchmark in 496. In expert mode the corresponding benchmark counts were 116 for Carbon and 499 for Screened carbon. Greater access to measures alone did not protect the group from insolvency.

## When the starting conditions change

Screened carbon ranked first in all five settings, with 96.15% to 97.93% of starts finishing below 300 (Figure 7). The advantage over Carbon was smallest with prior insulation and largest with a tighter opening budget. The identity of the next best rule changed. Carbon ranked second in the reference building, under the fossil gas surcharge and with less money at the start. Protection ranked second when the building was partly renovated or grid intensity was low throughout.

@7 A. Percentage of 10,000 starts per cell that finished below 300. Outlines identify second place in each column. Screened denotes Screened carbon. B. Paired differences with 95% Monte Carlo intervals for the same columns. The dashed line marks the reference difference.

Protection finished every game in every setting. Its benchmark rate nevertheless ranged from 2.04% with the smaller budget to 96.40% with prior insulation. In the latter comparison, 7,339 additional deals met the benchmark and none lost it. With low grid intensity, Protection reached 39.52%, up from 23.01%. The rule chose the same cards on those deals because it considers protection alone and electricity charges stayed fixed. All 1,651 additional successes in that comparison came from the change in scoring.

## When does insulation first pay off?

In the reference building, five of the 90 comparisons required four units to insulate first with only three available. In every remaining pair the earlier pump increased total electricity imports but saved 55–130 points. Both orders finished below 300 in 25 cases, only the earlier pump did so in 22 and neither did in 38. These counts describe the constructed schedules. Using the common demand equation reduced the savings to 50–128 points without reversing a single preference.

With the decentralised air-source pump and standard insulation, the pump-first sequence scored 133 and insulation first scored 228 (Figure 8A). Switching in round one avoided 140 gas points while adding 18 units of grid imports, worth 45 points. The resulting 95-point advantage persisted even though the pump used more electricity before insulation. Installing both cards immediately scored 118. The pump alone scored 127, six points better than adding insulation in round two. By then the remaining grid savings of 14 points fell short of the 20 installation points.

@8 Heat-pump timing. A. Standard insulation and a decentralised air-source pump in rounds one and two, together in round one, or the pump alone. B. Below each listed grid intensity, installing the pump first saves points. Above it, insulating first saves points. Gain denotes added protection and COP the nominal coefficient of performance. C. The outlined cases at COP 2. Dots mark the printed first-round intensity. Arrows show the change in protection. D. Each rule had 10,000 starts. The surcharges apply to Pump priority below protection three.

In this example, the continuous calculation puts the tie at 311 g CO₂e/kWh, or 280 with common heat demand. Both exceed the printed 100 g CO₂e/kWh in round one. For initial protection levels one to three, the earlier pump still won all 85 affordable comparisons per level at the printed intensities. At level four it won 80, tied three and lost two. Both losses involved a gain of five levels and an air-source pump in round one (Figure 8B–C). Here insulation left only 20 gas points, below the 25 extra electricity points from the pump. Insulating first scored 99 against 104. Using common demand widened the gap to ten points for these two pumps and turned the three ties into five-point advantages for insulation first.

All 50,000 games under the three purchase rules and two price variations finished solvent (Figure 8D). Pump priority met the benchmark on 95.53% of deals, Insulation first on 75.64% and Wait a round on 57.35%. Pump priority still bought both cards on 9,996 deals. Relative to Insulation first, it gained 1,991 successes and lost two, a difference of 19.89 percentage points (95% Monte Carlo interval 19.11 to 20.67). With the two-unit surcharge, first-round pump purchases fell from 7,170 to 2,129. The advantage narrowed to 4.85 percentage points (4.15 to 5.55), with 883 gains and 398 losses.

# Discussion

## What a move makes visible

The controlled comparisons suggest a practical way to discuss renovation sequencing. Ask two groups to predict the result of interchanging the first two purchases while holding the final building constant. In the biomass example, both groups pay for the same materials. The group that spends the first round heating with gas carries that round’s emissions into the final score. The team can explain the 90-point gap by inspecting a single interval. A comparison of final buildings alone would miss it entirely.

A team can prioritise an affordable pump and score well without checking the envelope first. The printed game rewards the electricity saved by insulation, yet the cost of another round on gas usually outweighs that saving. Even when insulation first won by five points, both paths beat 300. The benchmark alone would hide the reversal. Asking a player to explain why an extra 25 electricity points can outweigh 20 gas points, yet an extra 45 cannot outweigh 140, tests that distinction directly.

The board permits a pump to operate before the emitters are improved. In an existing building, emitter capacity and the required supply temperature can affect performance [5]. Protection reduces demand in the game but does not automatically change the pump’s efficiency or its purchase price. The price experiment shows how much the result depends on affordability. A future edition could link required capacity to cost and emitter temperature to efficiency, then test whether the incentive changes in buildings with different heat loads. Requiring insulation before every pump purchase would remove the decision players are meant to examine.

A similar distinction applies to storage. The board prompts a relevant question about electricity supply when a battery has no initial effect. The small PV example then gives a physically impossible answer under a PV-only interpretation. A future edition could allocate production to direct use first and make only the remainder available for storage. Any benefit from grid charging or load shifting would need a separate explanation and account. This would preserve a distinction between increased self-consumption and lower emissions from moving demand in time [6]. The same edition could use a common heat-demand row for every supply system. Both changes merit testing with unrestricted purchases because altered grid imports can also affect the budget.

## Which outcomes should designers compare?

The primary result concerns the feasibility of a sequence of decisions. On most deals where both carbon rules finished, their scores were exactly equal. The advantage of screening came from keeping additional groups in play. A designer looking only at completed averages might conclude that the financial check marginally improves an already effective strategy. A group drawing a fresh hand faces a different prospect. Without the check it has roughly the same chance of finishing below 300 as a group choosing at random.

Green gas is a deliberate test of whether a team looks beyond the price printed on a card. At the outset its immediate appeal and its recurring charge point in opposite directions. A group can uncover the problem by carrying a single calculation through to settlement. Holding everything else in the opening example fixed, each additional protection level reduces the green-gas bill by two. At level seven the balance would be −1 and at level eight it would be +1. Asking where the decision changes tests whether players can explain the dependence on heat demand. Simply remembering to avoid a named card would miss this lesson.

The two deals lost under screening illustrate a limit of checking one purchase at a time. Both followed the same sequence. After connecting to district heating, Carbon bought shared charging infrastructure. Settling at that point would have left a deficit of one. A free flexible storage management card then reduced the grid charge by one and restored solvency. Screened carbon rejected the infrastructure and failed at the next round’s settlement. The unscreened games finished with 100 and 106 points. A team that checks packages of complementary measures could recognise this opportunity. The benefit in this example depends on the game’s special flexibility rule.

## From a game decision to a learning objective

A designer can use the checks to specify what a player should be able to predict before the group consults the tables (Table 4). This connects an action with an intended learning outcome and a way to assess it [2]. The context experiment also reveals a risk in using the score for assessment. With cleaner electricity, the same Protection decisions produced 1,651 more successes. A team could appear more proficient simply because its building was easier to score.

!4 Proposed prompts for assessing reasoning during play. The final column describes evidence to seek in an explanation. No player responses were collected.

For a feasibility study, each player could first predict the settlement privately. After discussion and play, give each player an unfamiliar building with a different heating system, budget and protection level. Record separately whether the player predicts solvency correctly and whether the explanation accounts for the running charge. A correct answer with a calculation is stronger evidence of reasoning than a warning to avoid green gas. The supplementary exercise provides an example and a scoring guide. Automated playtesting [7] identifies when such distinctions matter in the game. A study with players would be needed to assess transfer.

## Limitations and next tests

The checks use one residential archetype and stylised operating adjustments. The four context comparisons vary one assumption at a time. The heat-pump analysis crosses protection, insulation gain and efficiency, but the grid thresholds hold purchases fixed. The early surcharge tests a hypothetical price difference, without modelling equipment size. The close fit of the fuel tables to their design equations establishes arithmetic consistency. It supplies no independent evidence for emission factors, embodied impacts or project costs. Negative totals cannot establish carbon removal or climate neutrality.

The purchase analysis also illustrates why observed associations can conflict with the rules. Among completed Random games, those with a large rooftop PV system averaged 51.67 more points than those without one. Yet the card reduces imports when added to an otherwise unchanged starting building. Its price, alternative uses of the roof and the other measures chosen all vary across these games. The card comparisons in Figure S4 describe these associations. The controlled sequences in Table 1 isolate the consequences of specific moves.

The policies are deliberately narrow. The grid rule can reject a heat pump because it increases electricity demand even when the heating account improves substantially. The satisfaction rule may stop with funds still available. Capping purchases controls one aspect of opportunity, while differences in stopping behaviour and access to complementary cards remain. The paired score comparison also selects deals completed by both policies. It cannot assign an unobserved four-round score to a failed game. No ranking here establishes an optimal strategy or excludes stronger alternatives.

The green-gas example is specific to the relative prices and point values chosen for this game. The results show how often a decision rule encounters the intended trade-off. They cannot establish that the same fuel choice would have similar consequences in a real building, or that a team of players would overlook its operating cost as frequently as Carbon did.

# Conclusions

Computational playtesting distinguished an intended penalty for overlooking the green-gas bill from two inconsistencies in the treatment of heat demand and stored electricity. Checking the next bill improved the share of solvent finishes below 300 by 64.33 percentage points in the reference building, largely by keeping teams in play. That advantage persisted across the four exploratory settings.

The heat-pump test revealed a different design problem. A team could prioritise the pump without assessing the envelope and still outperform both rules that required insulation. Correcting the heat-demand table left this incentive intact in the reference building. Asking players to identify a building and electricity supply for which the order reverses would test whether they understand the trade-off. This remains a question for a study with players.

# Acknowledgments

The Renovation Game was developed at UAS Technikum Wien in the KlimSta project, funded by the City of Vienna through its Department for Economic Affairs, Labour and Statistics (MA 23) under the funding programme for universities of applied sciences.

# Data and computational tools

The supplementary archive contains 246,000 original outcomes, 240,000 additional context outcomes and 50,000 heat-pump policy outcomes. These 536,000 starts include repeated use of the same deals. The constructed order comparisons are separate. Notebook 08 reproduces Figure 8 from the archived tables and allows readers to change the starting protection, pump efficiency and grid intensity. The archive also includes the model inputs, scripts, player exercise and Supplementary Figures S1–S6. The archived game sources are identified in [8] and [9]. OpenAI ChatGPT and Codex assisted with drafting and revising the manuscript, writing and running analysis code, preparing figures and checking the numerical results.

# References

[1] R. Garris, R. Ahlers, and J. E. Driskell, “Games, motivation, and learning: A research and practice model,” Simulation & Gaming, vol. 33, no. 4, pp. 441–467, 2002, doi: 10.1177/1046878102238607.

[2] G. Kalmpourtzis and M. Romero, “Constructive alignment of learning mechanics and game mechanics in serious game design in higher education,” International Journal of Serious Games, vol. 7, no. 4, pp. 75–88, 2020, doi: 10.17083/ijsg.v7i4.361.

[3] G. Bekebrede, E. van Bueren, and I. Wenzler, “Towards a joint local energy transition process in urban districts: The GO2Zero simulation game,” Sustainability, vol. 10, no. 8, Art. no. 2602, 2018, doi: 10.3390/su10082602.

[4] N. S. Yaduvanshi, T. Payne, and J. Y. Park, “Net-Zero Home Race: A board game to engage and educate students for sustainable building retrofits,” Journal of Architectural Engineering, vol. 31, no. 4, 2025, doi: 10.1061/JAEIED.AEENG-2062.

[5] M. Lämmle et al., “Performance of air and ground source heat pumps retrofitted to radiator heating systems and measures to reduce space heating temperatures in existing buildings,” Energy, vol. 242, Art. no. 122952, 2022, doi: 10.1016/j.energy.2021.122952.

[6] R. Luthander, J. Widén, D. Nilsson, and J. Palm, “Photovoltaic self-consumption in buildings: A review,” Applied Energy, vol. 142, pp. 80–94, 2015, doi: 10.1016/j.apenergy.2014.12.028.

[7] F. de Mesentier Silva, S. Lee, J. Togelius, and A. Nealen, “AI as evaluator: Search driven playtesting of modern board games,” in Proc. AAAI Workshop on What’s Next for AI in Games?, WS-17-15, 2017.

[8] FH Technikum Wien, The Renovation Game, KlimSta, Regelheft 1.0, Oct. 2026, print file dated Nov. 21, 2026. [Online]. Available: https://github.com/simonschaluppe/KlimSta-Brettspiel/blob/e4aece7ea2dd3221d57c9b1fed2a9cb90e23b991/print/261121-FHTW-Brettspiel-Anleitung.pdf

[9] KlimSta, “The Renovation Game, computational model 1.1.0,” Dec. 2026. Source manifest identifies the September design workbook at revision 22c02ca. [Online]. Available: https://github.com/simonschaluppe/KlimSta-Brettspiel/tree/e4aece7ea2dd3221d57c9b1fed2a9cb90e23b991/publication/klimsta_v1_1_0
