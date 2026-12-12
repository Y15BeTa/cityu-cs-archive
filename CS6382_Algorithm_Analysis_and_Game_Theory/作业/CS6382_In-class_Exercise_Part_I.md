# CS6382 — In-class Exercise Part I

## Exercise 1: A polynomial-time solvable special case of ILP

Consider the following family of integer linear programs, where each $c_i>0$ and each $u_i$ is a nonnegative integer:

$$
\max \sum_{i=1}^{n} c_i x_i
\quad\text{subject to}\quad
0\leq x_i\leq u_i,\qquad x_i\in\mathbb Z
\quad(i=1,\ldots,n).
$$

For every feasible solution,

$$
\sum_{i=1}^{n}c_i x_i\leq\sum_{i=1}^{n}c_i u_i.
$$

Equality is attained by $x_i^\star=u_i$ for every $i$. Thus, an optimal solution is obtained directly from the upper bounds, in polynomial time in the input length. This is a polynomial-time solvable special case of ILP, although general ILP is NP-hard.

## Exercise 2: Single-item replacement does not guarantee optimality

No. Consider a knapsack of capacity $10$ and the following items:

| Item | Weight | Value |
| --- | ---: | ---: |
| $A$ | 5 | 4 |
| $B$ | 5 | 4 |
| $C$ | 10 | 10 |

Let the current solution be $S=\{A,B\}$, with total weight $10$ and value $8$. Removing either selected item leaves only $5$ units of capacity, so $C$ cannot be inserted. Reinserting the removed item only restores the original value. Hence, no replacement that removes just one selected item improves $S$.

However, $S^\star=\{C\}$ is feasible and has value $10>8$. Thus, the stated local optimality condition does not imply global optimality.

## Exercise 3: Supermodularity and increasing marginal contributions

Let $f:2^N\to\mathbb R$ with $f(\varnothing)=0$. We prove the equivalence of:

$$
f(A\cup B)+f(A\cap B)\geq f(A)+f(B)
\qquad\text{for all }A,B\subseteq N,
\tag{1}
$$

and

$$
f(T\cup\{i\})-f(T)\leq f(S\cup\{i\})-f(S)
\qquad\text{for all }T\subseteq S\subseteq N,\ i\notin S.
\tag{2}
$$

**(1) implies (2).** Set $A=T\cup\{i\}$ and $B=S$. Then $A\cup B=S\cup\{i\}$ and $A\cap B=T$. By (1),

$$
f(S\cup\{i\})+f(T)\geq f(T\cup\{i\})+f(S).
$$

Rearranging gives (2).

**(2) implies (1).** Fix any $A,B\subseteq N$. Write $B\setminus A=\{i_1,\ldots,i_k\}$ and define

$$
T_j=(A\cap B)\cup\{i_1,\ldots,i_j\},
\qquad
S_j=A\cup\{i_1,\ldots,i_j\}
\quad(0\leq j\leq k).
$$

For each $j=1,\ldots,k$, we have $T_{j-1}\subseteq S_{j-1}$ and $i_j\notin S_{j-1}$. By (2),

$$
f(T_j)-f(T_{j-1})\leq f(S_j)-f(S_{j-1}).
$$

Summing and cancelling the intermediate terms yields

$$
f(B)-f(A\cap B)\leq f(A\cup B)-f(A),
$$

which is (1). If $k=0$, then $B\subseteq A$ and (1) holds with equality. Therefore, (1) and (2) are equivalent.

## Exercise 4: Paying the average of the second- and third-highest bids

Truthful bidding is not a dominant strategy. Consider three bidders with valuations

$$
(v_A,v_B,v_C)=(100,80,20).
$$

Fix $b_A=100$ and $b_C=20$. If $B$ bids truthfully, $b_B=80$, then $B$ loses and receives utility $0$.

If $B$ instead bids $101$, then $B$ wins and pays the average of the second- and third-highest bids:

$$
p_B=\frac{100+20}{2}=60.
$$

Thus, the deviation increases $B$'s utility to

$$
u_B=v_B-p_B=80-60=20>0.
$$

Therefore, this payment rule does not guarantee truthful bidding.

