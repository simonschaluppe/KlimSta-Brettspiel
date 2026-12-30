% What Does The Renovation Game Reward? A Computational Playtest

A renovation game can reward an effective decision even when a team ignores the relationship that decision was designed to teach. We examine this problem in The Renovation Game, a cooperative board game about retrofitting a gas-heated building. We checked the scoring tables against their design equations, reversed the order of identical purchases and compared decision rules on 10,000 matched deals. Checking the next operating bill raised the proportion of starts finishing below 300 points from 33.28% to 97.61%. Most failures without the check involved green gas, a deliberate contrast between low direct emissions and a high running cost. An exploratory test revealed a different incentive. With the printed electricity factors, installing a heat pump before insulation scored better in all 85 affordable comparisons from the starting building. At high intensity with slow decarbonisation, insulation first won 79. At an intermediate intensity the pace of decline could reverse the preferred order for the same purchases. These results identify a budget decision worth retaining and a timing decision that benefits from alternative electricity tables. The tests assess what the rules reward. Whether players understand the reasons remains an empirical question.

# Introduction

A team can insulate a building this round and replace its gas boiler next round, or reverse the order. The final building will be the same. In the intervening years, one team burns less gas and the other draws more electricity. If a board game always rewards buying the heat pump first, how would its designers know whether a successful team had ever considered the source of that electricity?

The Renovation Game asks a group to minimise cumulative greenhouse-gas points over four rounds while keeping enough money to operate the building. A scoring board makes the conversion from energy use to points visible. We use this game to investigate a design problem that arises whenever a complex system is reduced to a small number of moves. A rule can preserve the direction of a physical relationship and still make it unnecessary to consider that relationship when choosing a move.

## From learning objectives to evidence

The judgement, action and feedback cycle described by Garris and colleagues [1] gives players repeated opportunities to revise a prediction. Constructive alignment asks how a task and its assessment correspond to a learning objective [2]. The Learning Mechanics–Game Mechanics framework makes this question concrete by mapping instructional activities onto actions in play [3]. For renovation, a designer might map reasoning about cumulative emissions onto the choice of which card to install first. Such a mapping identifies where the reasoning could occur. It leaves open whether the rewards distinguish competing predictions.

Evidence on intrinsic integration gives a reason to examine the move itself. In a mathematics game, Habgood and Ainsworth found greater learning gains under equal play time when the target operation was part of the central activity. In a separate study children also spent longer playing that version voluntarily [4]. There is a complementary risk. In a cognitive tutor, Baker and colleagues associated exploitation of regularities in the software with lower learning gains [5]. A player who buys the same technology on every deal need have no intention of exploiting the game. The design concern is that a simple preference may yield exactly the same choices as a careful calculation.

Assessing that possibility requires separating success in play from evidence of understanding. A review of 91 game-based learning studies distinguished measures of learning from measures of engagement and usability [6]. Shute and colleagues compared estimates inferred from actions in a physics game with an external measure of physics understanding [7]. For a cooperative game, even a correctly reasoned team decision may reveal little about an individual member. We therefore ask a prior question. Are there situations in which attending to the target relationship would change the rewarded choice?

## Energy games and automated playtesting

A review of 69 empirical studies of energy games and gamified applications in the built environment found frequent use of challenges, points and feedback, especially with students and households [8]. GO2Zero places retrofitting within a district where parties have different resources and interests [9]. Net-Zero Home Race brings technical, financial and behavioural considerations together at the scale of a residential building [10]. In our case, the group shares one budget and one building. We can therefore hold the group’s objective constant while changing a single conversion on the scoring board.

Two dependencies illustrate what can be lost in translation. In existing buildings, the temperature required by heat emitters affects heat-pump performance. Both envelope improvements and radiator changes can affect that temperature [11]. The consequences of electrifying heat also depend on how electricity is generated [12]. For photovoltaic (PV) systems, local use depends on the timing of demand and supply. Storage can shift some of the unused production to a later period [13]. A board can reward storage only when panels are present yet still credit more energy than those panels produce.

Automated playtesting can expose such incentives before a player study. De Mesentier Silva and colleagues used search to evaluate board-game situations [14]. Holmgård and colleagues used procedural personas with different priorities to explore how the same game accommodates different styles of play [15]. We use simple decision rules whose reasons for choosing a card can be reconstructed. We pair them with controlled reversals of the same two purchases. The reversal isolates a scoring mechanism. The simulated deals show what happens when offers expire, other measures compete for money and some teams fail before a final score is recorded.

## Research questions

RQ1 asks which dependencies survive the scoring tables and how purchase order affects the cumulative score. RQ2 asks how much checking the next operating bill changes the probability of finishing below the benchmark. We specified the budget comparison after a pilot. The later heat-pump test explores when the electricity system reverses the preferred order.

# Methods and material

## A cooperative renovation in four rounds

We used the November print file of the KlimSta rulebook [16, pp. 6–21] and the corresponding version 1.1.0 implementation [17]. The game is designed for ages 14 and above. A group renovates a residential building of approximately 1,000 m² over four rounds representing roughly five years each. The building initially has gas heating, no improvements to thermal protection, no local generation or storage and a budget of three. The group seeks the lowest cumulative greenhouse-gas score. The manual offers a total below 300 as a challenging benchmark. A solvent team can complete the game above this value.

Each round the team draws twelve cards without replacement from a deck of 56, buys an affordable combination that meets the prerequisites and discards unused cards. Eight cards remain unseen. The building board has six single slots for insulation, windows, ventilation, heating, distribution and roof use. Efficiency, flexibility and satisfaction each allow several cards. Players then score emissions and settle the budget on the second board (Figure 1).

@1 Building board (A), standard insulation (B) and scoring board (C). Black dots mark the starting positions. The numbered boxes show how to read the first settlement. German print components [17] with English annotations.

Replacing a card costs its full price and changes persistent markers by the difference in effects. Replacing the insulation in Figure 1B (+3 protection, +20 installation points) with a +4, +30 card adds one protection level and leaves 50 cumulative installation points. The game checks prerequisites at purchase and permits weaker replacements. Marker limits can prevent a reversal from restoring the original state.

We follow printed prices where sources disagree and use card symbols and worked calculations to resolve conflicting illustrations. Table S1 identifies the 56 cards and their sources. The model documentation records the adjudications [17].

## Reading the two accounts

A protection step represents an annual saving of 20 kWh/m². Each electricity unit represents 5 kWh/m² per year. A point nominally represents 1 kg CO₂e/m² over the scoring period [16], [17]. The workbook uses net area for energy and gross area for emissions without an explicit conversion. We use one common reference area to check the arithmetic and report game points throughout. Budget units are relative resources.

Let w denote thermal protection from 0 to 9, and f the assumed emission factor in kg CO₂e per kWh of useful heat. The nominal annual demand Q and the five-year direct heating score H are

$ Q(w) = 200 − 20w                 H(w, f) = 5 Q(w) f

Natural gas uses 0.20, biomass and district heating each use 0.05, and green gas uses zero. The last assumption excludes supply-chain effects. A heat pump also has zero direct heating points. Its nominal electricity requirement in grid units is Q(w)/(5C) for a coefficient of performance C. The five efficiency levels correspond to C values of 2, 2.5, 3.333, 4.54545 and 6.66.

The demand marker d starts at four. The board adds heat-pump electricity U to a base load of 4 + d. Each of d, PV production v and storage s ranges from zero to nine. The board credits half of v rounded down for direct use and L = min(s, v) for ordinary storage. Flexible storage management sets L equal to s, even without PV. Grid imports are

$ g = max(0, 4 + d + U − ⌊v/2⌋ − L)

One import unit represents 25 kWh/m² over five years. The printed table converts imports to grid points G at 100, 50, 30 and 15 g CO₂e/kWh in successive rounds. Surplus generation earns no credit. With installation entries I and operating marker o starting at nine, the round score is

$ P = I + H + G + 5(o − 9)

Standard insulation in Figure 1 saves 40 points immediately and 60 each subsequent round on gas. Installation adds 20 once. Some materials have negative installation entries. Shared electric-car infrastructure lowers o by six, giving a recurring credit of 30 alongside greater electricity demand and flexibility. The credit represents an assumed benefit outside the electricity account.

The team adds heating, grid and satisfaction entries to unspent funds. Buying green gas for two at zero protection eliminates direct heating points. The opening balance after settlement is 1 − 18 − 1 + 3 = −15. The deliberate penalty separates the purchase price from the cost of operating the building.

## Technical checks and controlled sequences

We checked ten protection levels for each of four fuels, the 50 pump cells against both the common heat equation and the pump worksheet, and all 36 import levels per round against the unrounded electricity calculation. We counted ties and reversals between adjacent pump cells. For each of 100 combinations of PV and storage, we compared the ordinary shift credit with min(s, v − ⌊v/2⌋). Even lossless storage can only shift what remains after direct use. We excluded the special flexible management rule from this bound.

We then isolated three pairs of measures. For each pair we played neither card, A alone, B alone and both in the same round. We also installed A followed by B and reversed their order in consecutive rounds. The heat-pump comparison began after a common round of standard insulation to satisfy the radiator’s protection requirement. We transposed the focal cards between offers, since a card discarded in one round cannot be offered again. All other offers were held fixed within each order comparison and ignored. We verified each purchase, checked balances after all four settlements and required identical final active cards, heating and technical markers in the two orders. The final budget was allowed to differ.

## Decision rules and study design

An exploratory pilot of 3,700 games identified a high failure rate when a simulated team pursued carbon savings alone. We developed a one-round budget check after inspecting the pilot. We then fixed the main protocol locally, before generating new deals. The primary prediction was that this check would increase the share of starts completing below 300. We also expected fewer failures ending with green gas installed. We did not pool the pilot with the main data or preregister the study publicly.

We compared six rules. Random selects uniformly among legal cards. Protection selects the largest increase in thermal protection, Grid the largest immediate reduction in grid imports, and Satisfaction the largest improvement on that marker. Carbon ranks each card by the points saved if the current building and the proposed alternative were each left unchanged through round four. It uses each remaining round’s grid table and subtracts the new installation entry once. It ignores future offers and the cost of operating the building when ranking choices. All purchases must still be affordable.

Screened carbon uses the same calculation but rejects a candidate if settling immediately after its purchase would make the budget negative. It assumes no further purchases this round. A later purchase must pass a fresh check. The screen does not forecast subsequent settlements or search for combinations that would rescue an initially unaffordable settlement. Directed rules require a strictly positive gain. They break ties by lower purchase cost and then by uniform random choice. If no qualifying card remains, the group stops buying for that round.

An additional probability p of ending the purchasing phase applies before each choice with legal options. This represents an experimental interruption, without any estimate of human passing behaviour. We used separate pseudorandom streams for offers, choices, passes and, where applicable, pile selection. Each strategy receives the same planned cooperative hands for a given seed. The pass stream runs across rounds. Strategies making different numbers of purchases can consequently encounter a pass in different rounds.

The main cooperative comparison used 10,000 seeds from 2,100,000 through 2,109,999 at p = 0.05. Repeating all six rules at p = 0 and 0.25 gave 180,000 starts across three conditions. A further 60,000 starts at p = 0.05 imposed a common limit of one purchase per round. This tests whether giving every rule the same ceiling changes the comparison, although the rules can still differ in how often they buy.

Four exploratory comparisons used the same 10,000 deals, six rules and p = 0.05. We changed one condition at a time. We gave the building three initial protection levels without occupying a slot, held grid intensity at 15 throughout, charged two extra budget units per round for the original boiler, or reduced the starting budget from three to two. The strategies chose again in each setting. Figures S5 and S7 describe two smaller comparisons with different access to cards.

## When should the heat pump wait?

We paired five pumps with six insulation cards, making one purchase in each of two distinct rounds and none elsewhere. We examined all six round pairs at zero protection, focusing on consecutive purchases. We also checked initial protection levels one to four with the printed grid and consecutive purchases. Both orders had to be legal and solvent throughout. We repeated the grid comparisons using common heat demand for the pump.

Let Δ be the total with insulation first minus the total with the pump first. Both orders incur the same installation points and have identical operating scores from the second purchase onward. In each intervening round the earlier pump avoids the gas points H left after insulation and adds U grid units relative to the base load. Before rounding grid points, the saving at intensity F in g CO₂e/kWh for a single intervening round is

$ Δ = H − 25 U F / 1000

Positive values favour the earlier pump. For longer gaps we sum over the intervening rounds. For the reported scores we use the difference between the two separate grid lookups in each round.

We varied only the emissions points for grid imports. The European Commission reports annual averages for electricity generated and net imported [18, Table 5]. We started with Austria (AT) and Poland (PL), then added Germany (DE) as an intermediate case. The respective 2023 values for AT, DE and PL were 43.8, 103.8 and 174.8 g CO₂e/MJ, or 157.68, 373.68 and 629.28 g CO₂e/kWh. Each starting value followed either the printed relative decline (100%, 50%, 30%, 15%) or a slower one (100%, 80%, 60%, 40%). We rounded each interval mean after scaling to whole grams and each grid total to whole points, rounding ties to even. We kept the printed lookup as a separate reference. Prices and starting protection stayed fixed.

We then allowed offers to expire on the 10,000 original deals. Three restricted rules bought at most one pump and one insulation card, taking the first affordable card in hand order within each category. Pump priority tried the pump first each round. Insulation first required protection level three before buying a pump, even if achieved that round. Wait a round required level three at the opening of the round. They ignored other cards and never passed at random. Because none reads grid points, we could rescore their recorded purchases. Supplement S8 examines a hypothetical early purchase surcharge.

We reran both full-deck carbon rules at p = 0.05 because they use grid points to rank purchases. We also rescored completions with common pump demand and a cap on ordinary PV use at total generation, retaining the actual purchases, budgets and flexible management exception.

The printed benchmark remained primary. For an optional challenge we chose the multiple of ten on each grid that best matched Random’s 3,242 successes on the original 10,000 deals. We then held these thresholds fixed and checked them on 10,000 new deals shared by Random, Protection and both carbon rules. None uses the threshold to select cards. Supplement S10 also compares targets proportional to the untreated building’s score.

## Outcomes and reproducibility

Completion and benchmark rates use all starts. Final scores require solvency. The primary estimate averages the within-seed difference in benchmark indicators between Screened carbon and Carbon. Paired scores require both rules to finish. Approximate 95% Monte Carlo intervals use the paired mean plus or minus 1.96 sample standard errors. They quantify simulation precision. The controlled cases are enumerated, without sampling intervals.

We checked the Python 3.13.6 implementation with 17 model tests and a pilot replay. A clean checkout reproduced the main run. The grid extension reproduced all 30,000 restricted and 20,000 full-deck reference outcomes.

# Results

## What the tables preserve

All 40 direct heating entries matched the nominal equation. At zero protection, gas scores 200 per round and biomass 50. Raising protection by three steps saves 60 per round with gas and 15 with biomass (Figure 2B). All 144 electricity entries fell within half a point of the unrounded products. With no purchases, eight grid units added 20, 10, 6 and 3 points to four rounds of gas heating, yielding 839.

@2 Engineering checks. A. The pump worksheet starts one protection step below the common heat equation. B. Four rounds at fixed protection. Pump points are the extra grid points above eight base units without PV. The comparison excludes purchases and bills. C. Five lookup values against continuous demand at protection level three. D. Excess PV credits in grid units before the import floor. The outline marks small PV with a small battery.

The heat-pump table (Figure 2A, C) never increased electricity use when either efficiency or protection improved. Five of 45 adjacent protection comparisons and eight of 40 adjacent efficiency comparisons tied. The table used a starting demand of 180 kWh/m² per year, one step below the 200 used for other heating systems. All 50 entries matched the rounded calculation based on 180 − 20w. Relative to the common demand equation the mean absolute deviation was 1.25 grid units, with a maximum of two. At maximum protection every pump had zero electricity demand on the board, although the common equation still assigns 20 kWh/m² per year of useful heat.

Storage alone earned no ordinary credit without PV. In 48 of 100 marker combinations, direct use plus storage exceeded production before applying the import floor. These are table entries, irrespective of how often the combinations arise in play. With small PV and a small battery, the board credits one unit of direct use and two shifted units against two units produced. The starting load falls from eight to five grid units. Even perfect use of both units would leave six (Figure 2D).

## Combinations and order

Table 1 distinguishes the effect of combining two cards from the effect of delaying one. Installing standard insulation at the outset saved 220 points over four rounds with gas but only 40 if biomass was installed at the outset as well. The same 20 installation points were charged in each comparison. With the lower heating factor, annual demand savings had less influence on the final result.

!1 Four-round totals in controlled games. “Both” means installation together at the first opportunity. Arrows indicate consecutive rounds. The last row includes common insulation in round one.

Reversing insulation and biomass changed the final score by 90 points (Figure 3). The opening round added 180 points with insulation first and 70 with biomass first. The biomass-first path incurred the 20 installation points for insulation in round two. From the second settlement onward the two buildings had identical recurring scores. Their remaining budgets were 13 and 12 respectively after four rounds. Only the biomass-first sequence finished below 300.

@3 Cumulative points for two orders of the same purchases. The dashed line marks 300. Both buildings have standard insulation and biomass heating from round two onward.

PV before storage saved two points compared with storage before PV. Installing the pump before the radiator saved 125. The radiator reduced the pump’s imports at protection level three from twelve to ten units but offered no saving with gas. Adding it to a pump in the same round improved the four-round total by only six points relative to the pump alone. Most of the order difference arose from delaying the switch away from gas.

## What the budget check changes

At p = 0.05, Carbon completed 3,368 of 10,000 starts and finished below 300 in 3,328. Screened carbon completed 9,841 and finished below 300 in 9,761 (Table 2). The check added 6,435 benchmark successes and lost two on matched deals. The net increase was 64.33 percentage points (95% Monte Carlo interval 63.39 to 65.27). On every deal gained, Carbon had failed financially. At failure 6,328 of these buildings used green gas and 107 used district heating. Several purchases could have contributed to the deficit.

!2 Cooperative play at p = 0.05. Each rule had 10,000 starts. Target counts solvent finishes below 300. Buys gives mean purchases per start. Mean gives points per completion. The last two columns give the number of deals completed by both the rule and Random and the mean score difference on those deals. Negative differences favour the rule.

The comparison with Random shows why both outcomes matter (Figure 4). On 2,814 shared completions Carbon averaged 313.41 points less than Random. Across all starts their benchmark rates differed by only 0.86 percentage points (95% interval −0.43 to 2.15). Rankings also depended on the threshold. Random outperformed Protection at 300, with 32.42% against 23.01%. At 350, Protection led with 55.50% against 39.45% (Figure S6).

@4 Cooperative play at p = 0.05. A. Shares of all starts, including insolvencies. B. Scores of solvent finishers. The dot marks the median, the thick line the middle 50% and the thin line the 5th to 95th percentiles. The dashed line marks 300. See Table 2 for denominators.

The mean completed score fell from 57.22 to 51.56 under screening. Restricting the comparison to 3,366 common completions reversed the sign. Screened carbon scored 0.41 points higher on average (95% Monte Carlo interval 0.18 to 0.64). The totals were identical on 3,345 deals, higher with screening on 17 and lower on four. Screening brought 6,475 additional deals to completion and lost two (Figure 5B). The additional games averaged 48.41 points. Those extra completions explain why the overall mean favoured Screened carbon.

Carbon lost 2,303 games immediately, 2,125 with green gas installed (Figure 5A). Screening prevented all first-round failures. Of the 159 later failures with screening, 138 ended with district heating and 21 with green gas. All 21 occurred at the final settlement.

@5 A. Percentage of the original 10,000 starts still solvent after each settlement. Protection, Grid and Satisfaction remained at 100% throughout. B. Completion on paired deals. The upper right cell counts deals completed only after introducing the screen. A solvent finish counts here at any score.

## The intended cost of green gas

Examining only completed games obscures the penalty in Figure 6A. Carbon bought green gas on 6,587 starts. Only 162 of those games finished, so the card appeared in 4.81% of Carbon’s 3,368 completions (Figure 6B). Screened carbon bought it on 232 starts, all in rounds three or four. The distinction persisted at purchase steps where green gas was legal. Carbon selected it on 6,587 of 10,803 such occasions, against 232 of 13,644 for Screened carbon. A card can remain available across decisions in a round.

@6 A. Opening balance, card price, heating and grid bills, satisfaction income (“Users”) and closing balance for green gas alone. B. Purchases, including later replacements, as a share of all starts and of solvent finishes. The other three rules never bought the card.

A second distinction concerns the meaning of a low score. Screened carbon produced 2,498 negative totals. All included recurring operating credits and 2,012 included a net installation credit. Capping ordinary PV use alone removed 155 negative totals. Using common pump demand alone removed 667. With purchases fixed, these changes moved zero and one screened completion respectively across 300. They affected the interpretation of a negative score more than the printed benchmark.

## Sensitivity to opportunities and starting conditions

The screening advantage persisted when teams passed more often and under a one-purchase limit (Table 3). The cap reduced the gap to 44.93 percentage points. Availability and exposure to purchases therefore matter when interpreting a rule’s performance.

!3 Completion below 300 as a percentage of all starts. Differences are paired percentage points with 95% Monte Carlo intervals. Each comparison uses 10,000 seeds.

Across four separate changes to starting conditions, Screened carbon still led (Figure 7). Protection finished every game, yet its benchmark rate ranged from 2.04% with less money to 96.40% with prior insulation. Holding electricity intensity at 15 raised its rate from 23.01% to 39.52%. Protection chose identical cards in that comparison. All 1,651 additional successes came from the conversion of electricity to points.

@7 A. Percentage of 10,000 starts per cell that finished below 300. Outlines identify second place in each column. Screened denotes Screened carbon. B. Paired differences with 95% Monte Carlo intervals for the same columns. The dashed line marks the reference difference.

## When the preferred order reverses

The four-unit insulation card exceeded the initial budget. This excluded five of the 90 consecutive comparisons. At zero protection the earlier pump won all 85 affordable pairs on the printed grid, by 55 to 130 points. Consider a decentralised air-source pump and the conventional passive-house retrofit (+5 protection). Insulation leaves 100 gas points per round. Installing the pump first adds 18 grid units, or 45 points in round one. Switching first therefore saves 55 points. The four-round totals are 143 and 198. The unrounded tie occurs near 222 g CO₂e/kWh.

In the first window the same pump saved 29 points at the Austrian starting value. Insulation first saved 68 at the German value and 183 at the Polish value (Figure 8B). The subsequent decline made no difference to these gaps because both buildings used the same equipment from round two.

Moving both purchases one round later made the rate of decline decisive in the German case. With a fast decline, round two reached 187 g/kWh. Switching first then scored 504 against 519. With a slow decline, the same round reached 299 g/kWh and insulation first scored 625 against 659. At the higher Polish starting value this reversal occurred a round later. In rounds three and four the pump saved 15 points under the fast decline and insulation saved 70 under the slow decline.

@8 A. The printed grid and two assumed declines from each 2023 starting value. B. Same air-source pump and +5 insulation, one purchase in each indicated round, starting at zero protection. Positive values favour the pump. C. Varying initial protection on the printed grid. D. All affordable consecutive reversals at zero protection. No ties occurred in D.

The same cards also changed rank on the printed grid when initial protection rose to four (Figure 8C). Insulation then left only 20 gas points against 25 extra electricity points. Insulating first scored 99 against 104. Across all five starting levels the earlier pump won 420 of 425 comparisons, with three ties and two losses.

At zero protection the earlier pump won all 85 pairs under both AT paths. From DE fast to DE slow the count fell from 66 to 48, and from PL fast to PL slow it fell from 42 to six (Figure 8D). With common heat demand the DE counts were 60 and 38. Thus even the majority order on DE slow depended on the demand convention. Both AT counts stayed at 85 and the PL counts fell to 36 and zero.

## When offers expire

On the printed grid, Pump priority finished below 300 on 95.53% of restricted deals against 75.64% for Insulation first. On 3,682 deals both rules bought the same cards and always bought them in the same rounds. All 1,991 gains and two losses arose on the other 6,318 deals. The 19.89 percentage point difference (95% interval 19.11 to 20.67) therefore compares purchase policies that changed which cards were acquired. Only the controlled reversals isolate the effect of order.

Relative to Insulation first, Pump priority saved 104.03 points on average on the printed grid, 29.70 on DE fast and 19.57 on DE slow. On the PL paths it cost 39.14 and 56.59 more. None of the restricted rules finished below 300 on either DE or PL path (Supplement S9).

With the full deck, Screened carbon finished below 300 on 97.15% and 94.88% of original starts under AT fast and slow, 73.10% and 28.07% under DE fast and slow, and 13.92% and 6.10% under PL fast and slow. The DE decline in success arose mainly from scoring. Solvency changed only from 93.12% to 92.00%. Applying both accounting corrections to these DE purchases reduced success to 60.76% and 20.86% (Supplement S9).

On the new deals, the optional DE targets of 440 and 530 gave Random success rates of 32.61% and 32.35%, close to 32.53% on the printed board. This agreement did not extend to Protection. Its rates were 42.11% and 55.90% against 23.48% on the board (Supplement S10).

# Discussion

## What success can tell a designer

A group could prefer a pump simply because it eliminates direct emissions. Every affordable consecutive reversal in the printed starting building would support that preference. The board makes the extra electricity visible but offers little reason to use it when choosing the order. The grid experiment supplies two situations in which a team that weighs avoided gas against extra electricity should give opposite answers. Both use the same cards, building and purchasing dates. This tests the alignment between a learning objective and a reward before interpreting any player’s score [2], [3].

The green-gas decision serves a different purpose. A team looking only at direct heating points sees an attractive zero. The bill then makes the neglected cost explicit. Keeping this consequence preserves an opportunity to explain why an affordable purchase can create an unaffordable building. The 64.33 percentage point improvement measures the value of checking one bill under the specified rules. It does not show that players learned to budget or that the assumed fuel price is realistic.

The two deals lost under screening illustrate a limit of checking one purchase at a time. After connecting to district heating, Carbon bought shared charging infrastructure. Settling at that point would have left a deficit of one. A free flexible storage management card then reduced the grid charge by one and restored solvency. Screened carbon rejected the infrastructure and failed at the next round’s settlement. The unscreened games finished with 100 and 106 points. A team that checks packages of complementary measures could recognise this opportunity. The benefit in this example depends on the game’s special flexibility rule.

## From a learning objective to a tested decision

We propose five steps for designers. State what the player should be able to explain. Identify the move and feedback that express it. Predict two choices that should differ when one condition changes. Test that prediction with the same purchases, then check whether the alternatives survive ordinary play. Finally, decide which unintended incentives require a change. Table 4 applies this sequence to three decisions from the same game.

!4 From an intended explanation to a design response. The predictions concern game decisions. Player understanding remains untested.

The optional strips replace four rows on the scoring board. Ask each group to predict which installation should come first and to calculate the intervening score for rounds two and three on both German paths. With the cards in Figure 8, a team that repeats the same preference will miss one answer. Changing only the fourth round provides a control. It can change both final scores, yet cannot change their difference once both purchases are in place.

The original benchmark classifies both orders in this German example as failures. Asking groups to explain their score difference preserves information the target discards. Adjusting the target can restore a similar success frequency for one strategy while changing the incentives for another. Even for Random, switching to DE slow with the adjusted target gained 774 successes and lost 792 on the same new deals. We therefore offer these targets for play and recommend comparing teams within the same scenario. Their difficulty for human groups remains unknown.

## Limits of the evidence

The simulated rules treat a group as one decision maker. They omit negotiation, mistakes in reading the tables and anticipation of future offers. Neither the interruption probability nor the rules approximate observed player frequencies. The pilot informed the screen, and the electricity comparisons followed the main analysis. Monte Carlo intervals quantify variation across simulated deals under these choices. They cannot resolve uncertainty about the assumptions or the way people play.

The model covers one building archetype. Envelope improvements reduce demand without automatically changing equipment cost, capacity or supply temperature [11]. The board has no hourly dispatch, exports or seasonal variation. National annual electricity values include upstream fuel emissions [18], whereas the heating table uses simplified direct factors. We use the two starting values to probe the scale of a reversal. The trajectories are scenarios. They cannot establish national forecasts or real retrofit recommendations. Negative game totals cannot establish carbon removal.

A subsequent player study could ask individuals to predict the order on a previously unseen grid and explain which interval matters. An explanation that identifies both the remaining gas demand and the additional imports would give stronger evidence than reproducing a winning sequence. Independent measures of understanding remain necessary [6], [7].

# Conclusions

The running cost of green gas makes an overlooked bill consequential. On the printed grid the earlier pump wins all 85 controlled comparisons in the starting building. At an intermediate grid intensity, the same building and cards can favour either order depending on the pace of decarbonisation. Alternative scoring rows expose this dependency. Replaying full games shows why designers should check both the rewarded decision and the difficulty of reaching the target.

# Acknowledgments

The Renovation Game was developed at UAS Technikum Wien in the KlimSta project, funded by the City of Vienna through its Department for Economic Affairs, Labour and Statistics (MA 23) under the funding programme for universities of applied sciences.

# Data and computational tools

The archive contains 816,000 simulated starts, including 246,000 in the original protocol, 240,000 in the context tests, 50,000 under restricted purchase rules and 280,000 additional full-deck starts. Many share deals. Rescoring and constructed reversals add no sampled starts. The archive includes inputs, code, seed-level results, Table S1, supplementary figures S1–S10 and printable scoring strips. Notebook 09 reproduces Figure 8 and tests alternative grid intensities and targets. Sources are identified in [16]–[18]. OpenAI ChatGPT and Codex assisted with drafting, revision, programming, figure preparation and numerical checks.

# References

[1] R. Garris, R. Ahlers, and J. E. Driskell, “Games, motivation, and learning: A research and practice model,” Simulation & Gaming, vol. 33, no. 4, pp. 441–467, 2002, doi: 10.1177/1046878102238607.

[2] G. Kalmpourtzis and M. Romero, “Constructive alignment of learning mechanics and game mechanics in serious game design in higher education,” International Journal of Serious Games, vol. 7, no. 4, pp. 75–88, 2020, doi: 10.17083/ijsg.v7i4.361.

[3] S. Arnab et al., “Mapping learning and game mechanics for serious games analysis,” British Journal of Educational Technology, vol. 46, no. 2, pp. 391–411, 2015, doi: 10.1111/bjet.12113.

[4] M. P. J. Habgood and S. E. Ainsworth, “Motivating children to learn effectively: Exploring the value of intrinsic integration in educational games,” Journal of the Learning Sciences, vol. 20, no. 2, pp. 169–206, 2011, doi: 10.1080/10508406.2010.508029.

[5] R. S. Baker, A. T. Corbett, K. R. Koedinger, and A. Z. Wagner, “Off-task behavior in the cognitive tutor classroom: When students game the system,” in Proc. SIGCHI Conference on Human Factors in Computing Systems, 2004, pp. 383–390, doi: 10.1145/985692.985741.

[6] G. Gris and C. Bengtson, “Assessment measures in game-based learning research: A systematic review,” International Journal of Serious Games, vol. 8, no. 1, pp. 3–26, 2021, doi: 10.17083/ijsg.v8i1.383.

[7] V. Shute et al., “Maximizing learning without sacrificing the fun: Stealth assessment, adaptivity and learning supports in educational games,” Journal of Computer Assisted Learning, vol. 37, no. 1, pp. 127–141, 2021, doi: 10.1111/jcal.12473.

[8] A. Baghaei Daemei et al., “Serious games for energy applications in the built environment: A systematic review,” Energy Research & Social Science, vol. 138, Art. no. 104826, 2026, doi: 10.1016/j.erss.2026.104826.

[9] G. Bekebrede, E. van Bueren, and I. Wenzler, “Towards a joint local energy transition process in urban districts: The GO2Zero simulation game,” Sustainability, vol. 10, no. 8, Art. no. 2602, 2018, doi: 10.3390/su10082602.

[10] N. S. Yaduvanshi, T. Payne, and J. Y. Park, “Net-Zero Home Race: A board game to engage and educate students for sustainable building retrofits,” Journal of Architectural Engineering, vol. 31, no. 4, 2025, doi: 10.1061/JAEIED.AEENG-2062.

[11] M. Lämmle et al., “Performance of air and ground source heat pumps retrofitted to radiator heating systems and measures to reduce space heating temperatures in existing buildings,” Energy, vol. 242, Art. no. 122952, 2022, doi: 10.1016/j.energy.2021.122952.

[12] G. Thomaßen, K. Kavvadias, and J. P. Jiménez Navarro, “The decarbonisation of the EU heating sector through electrification: A parametric analysis,” Energy Policy, vol. 148, Art. no. 111929, 2021, doi: 10.1016/j.enpol.2020.111929.

[13] R. Luthander, J. Widén, D. Nilsson, and J. Palm, “Photovoltaic self-consumption in buildings: A review,” Applied Energy, vol. 142, pp. 80–94, 2015, doi: 10.1016/j.apenergy.2014.12.028.

[14] F. de Mesentier Silva, S. Lee, J. Togelius, and A. Nealen, “AI as evaluator: Search driven playtesting of modern board games,” in Proc. AAAI Workshop on What’s Next for AI in Games?, WS-17-15, 2017.

[15] C. Holmgård, M. C. Green, A. Liapis, and J. Togelius, “Automated playtesting with procedural personas through MCTS with evolved heuristics,” IEEE Transactions on Games, vol. 11, no. 4, pp. 352–362, 2019, doi: 10.1109/TG.2018.2808198.

[16] FH Technikum Wien, The Renovation Game, KlimSta, Regelheft 1.0, Oct. 2026, print file dated Nov. 21, 2026. [Online]. Available: https://github.com/simonschaluppe/KlimSta-Brettspiel/blob/e4aece7ea2dd3221d57c9b1fed2a9cb90e23b991/print/261121-FHTW-Brettspiel-Anleitung.pdf

[17] KlimSta, “The Renovation Game, computational model 1.1.0,” Dec. 2026. Source manifest identifies the September design workbook at revision 22c02ca. [Online]. Available: https://github.com/simonschaluppe/KlimSta-Brettspiel/tree/e4aece7ea2dd3221d57c9b1fed2a9cb90e23b991/publication/klimsta_v1_1_0

[18] European Commission, “Emission intensity of generated and net imported electricity,” C(2025) 4674 final, Annex, Part C, Table 5, July 8, 2025, 2023 column. [Online]. Available: https://eur-lex.europa.eu/resource.html?format=PDF&uri=cellar%3Ab79d1008-5c2e-11f0-a9d0-01aa75ed71a1.0001.02%2FDOC_2#page=19
