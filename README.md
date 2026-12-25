# Prices for two matroid buyers

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

<!-- paper: add the Hexagon link here -->

A shop has two customers, and nobody knows who comes first. Each of them needs a certain kind of set of items. Whoever comes
first takes a cheapest set that fits, and the other one has to find a set that fits among the items that are left. Can the
shop choose the prices so that this always works?

In 2017 P. Duetting and L. Vegh conjectured that the answer is yes for a large class of needs, if the items can be divided
between the two customers at all. The note in this repository, [paper.tex](paper.tex), proves the conjecture in some new
cases. In general it is still open.

## A small example

The items are the six roads between four towns A, B, C, D. Roads without a common town have the same color: AB and CD, AC and BD,
AD and BC. The first customer needs three roads that connect all four towns. The second customer needs one road of each color.

- If all roads have the same price, it can go wrong: the first customer may take AB, BC and CD. Then both roads of one color
  are gone.
- With the prices AC 1, AD 2, CD 3, AB 4, BC 5, BD 6 it works. If the first customer comes first, AB, AC and AD are the
  cheapest choice (7), and BC, BD, CD have three different colors. If the second customer comes first, AC, AD and CD are the
  cheapest choice (6), and AB, BC, BD connect all towns.

There are 720 orders of six different prices, and only 48 of them work.

## The results

The needs in the conjecture are the bases of a matroid. This is a family of sets of the same size with an exchange rule: if
B and C are two sets of the family and x is an item of B that is not in C, then one can replace x in B by some item of C that is not in B,
and the new set is in the family, too. Both families in the example are of this kind.

K. Berczi, N. Kakimura and Y. Kobayashi [1] proved the conjecture if one of the customers needs a fixed number of items of each
color, as in the example, and if both matroids are strongly base orderable. The note proves it in these cases:

1. One of the two matroids is paving, that is, every set with one item less than needed can be completed. The other matroid
   can be anything. The same is true if the dual of one of the matroids is paving.
2. One of the customers needs at most four items. For at most three items the proof is by hand. For four items it uses a
   computation: 24 small cases are excluded by a program.
3. One of the customers needs a fixed number of items, at most c of them from some set H. Here the proof uses a theorem of
   H. Akrami, S. Liu, R. Raj and L. Vegh [2].

The note also has an example of two graphs with 11 edges, which shows that the argument for at most four items does not work for
five.

## The idea of the proof

Say that a set is good if it fits the first customer and what is left fits the second one. Take two good sets P and Q with as
few common items as possible. The shop wants P to be the cheapest choice of the first customer, and the complement of Q to be the cheapest
choice of the second one. This gives rules of the form "item u has to be cheaper than item v". Prices exist if these rules do
not go around in a circle. If they do, then one can exchange items, and one finds two good sets with fewer common
items, which is impossible, or a new set Q with fewer such circles. For paving matroids this ends after a few steps.

## Check it

    python3 verify.py
    python3 second_check.py

They need Python 3.8 or later and no other packages. The first one takes a few seconds, the second one about half a minute. The last line has to be CONFIRMED.
The first program runs the algorithm of the proof on random pairs of matroids and tests the prices directly. It also checks the file
[rank4.json](rank4.json), which has a refutation for each of the 24 cases with four items. The second program shares no code with the first
one and does not use this file. It excludes the 24 cases by a search of its own, and it tests the statements behind all
results on random matroids. Both programs run on GitHub after every change. The result for four items depends on these
programs, the other results rest on the proofs.

## Where the question comes from

Prices alone are often not enough to lead customers to the best division of the goods, because customers may be indifferent between
several choices and choose the wrong one. V. Cohen-Addad, A. Eden, M. Feldman and A. Fiat [3] asked when a shop can avoid this
by changing the prices between two customers. The conjecture is a first step towards the general
question for a large class of customers.

How the work was made is stated in the Acknowledgments of the note.

## References

1. K. Berczi, N. Kakimura and Y. Kobayashi, [Market pricing for matroid rank valuations](https://egres.elte.hu/www/tr-21-06.html),
   SIAM Journal on Discrete Mathematics 35 (2021), 2662-2678.
2. H. Akrami, S. Liu, R. Raj and L. A. Vegh, [Matroids are equitable](https://arxiv.org/abs/2507.12100v2), Combinatorica 46 (2026).
3. V. Cohen-Addad, A. Eden, M. Feldman and A. Fiat, [The invisible hand of dynamic market
   pricing](https://arxiv.org/abs/1511.05646), Proceedings of the 2016 ACM Conference on Economics and Computation, 383-400.

## License and citation

Programs and data: MIT License. Note and text: CC BY 4.0. See [LICENSE](LICENSE) and [LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this
work, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.
