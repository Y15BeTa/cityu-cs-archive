# CS6382 - In-class Exercise Part II

## Question 1

**Does moving knife work to generate weighted proportional allocation?**

**Answer: No, the direct weighted extension does not work in general.**

Let $c_i$ be an additive cost function with $c_i(M)=1$. The shares satisfy $s_i>0$ and $\sum_i s_i=1$. Weighted proportionality requires $c_i(X_i)\le s_i$. For indivisible chores, weighted PROPX requires $c_i(X_i\setminus\{e\})\le s_i$ for every $e\in X_i$.

The lecture's moving-knife algorithm processes chores in a common non-increasing cost order. It grows a bag while some remaining agent can accept it under PROPX. When adding the next chore would violate PROPX for every remaining agent, the bag is allocated to an agent who can accept it. The process then repeats. The direct weighted extension replaces each threshold $1/n$ with $s_i$.

### Counterexample

Consider two agents and ten chores, ordered $e_1,\ldots,e_{10}$:

| Agent | Share | Cost of each of $e_1,\ldots,e_5$ | Cost of each of $e_6,\ldots,e_{10}$ |
| --- | --- | --- | --- |
| 1 | $1/5$ | $1/10$ | $1/10$ |
| 2 | $4/5$ | $1/5$ | $0$ |

Both total costs equal $1$, and the order is non-increasing for both agents.

Let $B=\{e_1,\ldots,e_5\}$. Agent 2 can accept $B$ under weighted PROPX, since removing any chore leaves cost $4/5$. Agent 1 cannot accept $B$, since removing any chore leaves cost $4/10>1/5$.

Adding $e_6$ makes the bag unacceptable to both agents. For agent 1, removing any chore leaves cost $5/10>1/5$. For agent 2, removing $e_6$ leaves cost $1>4/5$. Therefore, the algorithm allocates $B$ to agent 2.

Agent 1 receives $X_1=\{e_6,\ldots,e_{10}\}$, with

$$c_1(X_1)=\frac12>\frac15.$$

Even after removing any one chore, the cost is $4/10>1/5$. Thus, this extension fails even weighted PROPX, as well as exact weighted proportionality. A weighted proportional allocation nevertheless exists: give $\{e_1,e_2\}$ to agent 1 and all other chores to agent 2. Their costs are $1/5$ and $3/5$, respectively.

### Why the weighted extension fails

With equal shares, a completed bag has cost at least $1/n$ to every remaining agent. This matches the departing agent's share. With unequal shares, reaching another agent's threshold $s_i$ does not mean removing the departing agent's share $s_j$ from that agent's perceived cost. Here, an agent with share $4/5$ leaves, but the removed bag costs agent 1 only $1/2$.

Theorem 9 in the lecture instead guarantees weighted PROPX through Bid-and-Take. That guarantee concerns weighted PROPX for indivisible chores; it should not be confused with exact weighted proportionality.

## Question 2

**Can you find other interesting directions for facility location games?**

### Location privacy and strategic reporting

I would explore mechanisms that protect agents' locations while limiting manipulation. A hospital or public service needs location information to choose an accessible site. However, its published decision may reveal information about residents' homes. An agent may also misreport a location to obtain a closer facility.

As a starting model, suppose agents have private locations $x_i\in[0,1]$. A randomized mechanism $f$ selects a facility location from a public finite candidate set $C$. Agent $i$'s service cost is $|x_i-y|$. Assume a trusted planner receives the reports, and privacy concerns the published facility location.

One requirement is differential privacy. For report profiles $\mathbf{x},\mathbf{x}'$ differing in one agent's report, and every $S\subseteq C$, require

$$\Pr[f(\mathbf{x})\in S]\le e^{\varepsilon}\Pr[f(\mathbf{x}')\in S].$$

A smaller $\varepsilon$ provides stronger protection. A separate requirement concerns incentives: holding others' reports fixed, how much can an agent reduce expected service cost by misreporting? Privacy alone should not be treated as a proof of exact strategyproofness.

I would study the tradeoff between privacy, incentives, and service quality. In particular, can stronger privacy be obtained while keeping both manipulation gains and excess expected social cost small? Since optimal social cost can be zero, an additive error is a useful starting measure. I would also examine whether the additional distance falls disproportionately on isolated agents.

A first step is to compare the candidate minimizing reported total distance with a randomized rule that gives lower-cost candidates higher probability. I would vary the privacy parameter, test strategic deviations, and measure total and individual expected distances. These experiments would guide a subsequent proof of the privacy and incentive guarantees.

This is an extension beyond the models discussed in the lecture, rather than a claim of a new research area. Existing work connecting privacy and facility location provides a starting point: Chen, Chong, Kash, Moran, and Vadhan, *Truthful Mechanisms for Agents that Value Privacy*, ACM Transactions on Economics and Computation, 2013, Section 6.
