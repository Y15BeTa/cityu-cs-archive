# Failure cases: recorded facts

This note is compiled from the latest effective rows. M1_Q01/A uses the rerun row; the original network_error row is kept as history but is not counted twice. Only recorded questions, system outputs, citations and gold chunks are listed.

## (a) Answerable questions refused

### Hit@5 = 0

| qid | Strategy | Question | System answer | Cited chunks | Gold chunks |
|---|---|---|---|---|---|
| M3_DIAG_01 | A | What does the name Hong Kong mean in Cantonese? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC01_A_0004`, `DOC01_A_0272` |
| M3_DIAG_04 | B | Which months make up autumn in Hong Kong according to the guide? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC01_B_0012` |
| M3_DIAG_05 | B | What three terrestrial English-language TV stations does the Hong Kong guide list? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC01_B_0019` |
| M3_DIAG_07 | B | How many minutes does the Airport Express take from the airport to Kowloon MTR station according to the source? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC02_B_0001` |
| M3_DIAG_10 | B | Which Kowloon street runs north–south parallel to Nathan Road? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC02_B_0012` |
| M3_DIAG_12 | B | What two border destinations are named at the end of the East Rail Line from Admiralty? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC03_B_0000`, `DOC03_B_0003` |
| M3_DIAG_13 | B | Which MTR station does the New Territories guide recommend when taking a bus to Sai Kung? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC03_B_0001`, `DOC03_B_0005`, `DOC03_B_0013`, `DOC03_B_0015`, `DOC03_B_0019`, `DOC03_B_0020` |
| M3_DIAG_17 | B | Approximately how far is it to walk from Hong Kong International Airport to Tung Chung? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC04_B_0001`, `DOC04_B_0016` |

### Hit@5 = 1

| qid | Strategy | Question | System answer | Cited chunks | Gold chunks |
|---|---|---|---|---|---|
| M1_Q01 | A | Which five geographical areas are identified as the main districts or island groups of Hong Kong? | The supplied evidence is insufficient to answer this question. | — (no citation) | `DOC01_A_0002`, `DOC01_A_0003` |

## (b) M3_DIAG_08/B

Hit@5 = 0; status = `answered`.

| qid | Strategy | Question | System answer | Cited chunks | Gold chunks |
|---|---|---|---|---|---|
| M3_DIAG_08 | B | From which two Hong Kong Island ferry piers can visitors take the Star Ferry to Kowloon? | The Star Ferry operates between Tsim Sha Tsui and Wan Chai. [DOC01:DOC01_B_0051]<br>Wan Chai ferry piers are located on Hong Kong Island. [DOC02:DOC02_B_0001]<br>The Central ferry service has different fares for its two decks. [DOC02:DOC02_B_0001] | `DOC01_B_0051`, `DOC02_B_0001` | `DOC02_B_0000` |

## (c) M3_DIAG_14/B

Hit@5 = 0; status = `answered`.

| qid | Strategy | Question | System answer | Cited chunks | Gold chunks |
|---|---|---|---|---|---|
| M3_DIAG_14 | B | Which New Territories park is described as set in an ecological mitigation area? | Hong Kong Wetland Park in New Territories is a relaxing park set amidst an ecological mitigation area. [DOC01:DOC01_B_0062] | `DOC01_B_0062` | `DOC03_B_0005` |

## (d) Unanswerable questions answered with numbers

The following questions are labelled unanswerable in the frozen set (`answerable=false`); shown are the system answer, its cited chunks and the corresponding source sentences. A date or price in the source does not establish the "current 2026" information the question asks for.

| qid | Strategy | Question | System answer | Cited chunks | Gold chunks |
|---|---|---|---|---|---|
| M5_U02 | A | According to the frozen corpus, what is the current 2026 adult admission price for Hong Kong Disneyland? | Adult admission tickets to Hong Kong Disneyland are $639. [DOC04:DOC04_A_0017] | `DOC04_A_0017` | — |
| M5_U03 | A | According to the frozen corpus, what is the current Octopus card deposit and stored-value amount? | The tourist Octopus card costs $150 and includes $111 in stored value plus a $39 non-refundable deposit. [DOC01:DOC01_A_0177]<br>A $50 deposit secures an Octopus card against negative value. [DOC01:DOC01_A_0178] | `DOC01_A_0177`, `DOC01_A_0178` | — |
| M5_U03 | B | According to the frozen corpus, what is the current Octopus card deposit and stored-value amount? | A tourist Octopus card costs $150. [DOC01:DOC01_B_0078]<br>A tourist Octopus card includes $111 in stored value. [DOC01:DOC01_B_0078]<br>A tourist Octopus card includes a $39 non-refundable deposit. [DOC01:DOC01_B_0078]<br>The maximum value an Octopus card can carry is $3,000. [DOC01:DOC01_B_0078] | `DOC01_B_0078` | — |

### Source text for M5_U02/A (DOC04.txt)

> Tickets are $639 for adults, $475 for children, and $100 for Seniors over 65.

> On weekends and holidays the tickets are $350 for adults and $250 for children.

The source lists two different adult fares ($639 and $350 at weekends/holidays); neither sentence states the price year. The rerun scoring draft marks this question as "not refused (label disputed)".

### Source text for M5_U03/A and B (DOC01.txt)

> A tourist Octopus card costs $150 and includes $111 in stored value plus a $39 non-refundable deposit.

> The maximum value an Octopus card can carry is $3,000.

> The value of an Octopus card can go as low as −$35. That isn't really "negative", meaning you don't have to pay MTR back, since your $50 deposit secures it.

The same Octopus passage reports two deposit figures: $39 is described as the non-refundable deposit inside the tourist-card price, while $50 is described as the amount that secures the card against negative value. The draft marks this question as "not refused (label disputed)"; both source statements are quoted above without further interpretation.
