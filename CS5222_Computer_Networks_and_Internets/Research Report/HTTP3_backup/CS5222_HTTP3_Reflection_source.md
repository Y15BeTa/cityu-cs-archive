# Reflection Log

::meta:: YU XXXX (XXXX) · CS5222 Computer Networks & Internets · 16 November 2026

## 1. What I Learned That I Did Not Know Before

Before this assignment I knew only that the transport layer offers TCP and UDP, and I assumed HTTP/3 was simply the newest version of HTTP and therefore faster. What changed was a distinction: reliability and ordering can be provided per stream while congestion control stays with the connection. Once I separated those two, I could explain why one page shows both h3 and h2, and why lost data or a QPACK reference can still make data wait. I had also inferred from a slow page and a different label that the label explained the slowness. It does not: the label says which transport carried a request, not how long the page took.

## 2. The Most Challenging Part

The hardest part was not understanding what QUIC is, but keeping three kinds of waiting apart — TCP's connection-wide ordering, a lost packet that carried data for several streams, and QPACK decoding that lacks state — while none of them is about bandwidth. Saying that in my own words, instead of falling back on "HTTP/3 is faster", took several rewrites. The second difficulty was evidential: my first capture showed h3 on many rows and I was ready to conclude that the webmail used HTTP/3, but those rows were marked (ServiceWorker) and the labels described an earlier fetch, not this one.

## 3. How GenAI Helped and Hindered

GenAI helped me find the relevant section in a specification, explain terminology such as blocked decoding, and draw the two figures. It hindered me in two concrete ways. First, the draft I was given described stream independence as if it removed head-of-line blocking. The specification's point is narrower, because a lost packet still stalls every stream that had data in it, and I could not explain the figure until I added that case. Second, one citation pointed to RFC 9000 Sections 13.2-13.3 for retransmission. When I opened the RFC, Section 13.2 was "Generating Acknowledgments"; retransmission is Section 13.3. The argument survived, but the pointer was wrong.

## 4. What I Did to Verify

I opened each cited section and read the sentence the claim depended on: RFC 9114 Sections 1.1 and 1.2 for the stalled transactions and for per-stream reliability with connection-wide congestion control, RFC 9204 Section 2.1.2 for the Required Insert Count and SETTINGS_QPACK_BLOCKED_STREAMS, RFC 9000 Section 13.3 for retransmission, and RFC 9001 Section 4.6 for 0-RTT. Where my paraphrase and the original differed, I changed the paraphrase. I also checked which Chrome fields the observation depends on, which is how the (ServiceWorker) rows stopped counting as evidence. The controlled reloads also had to be cleaned up: the first attempts showed no h3 anywhere, and the cause turned out to be a VPN client on my machine rather than the network, which I found by retesting with it off. Where I could not check a claim, I cut it or stated it as a limit.

## 5. What I Would Do Differently

I would read the primary source before asking for a summary, because a wrong summary is harder to notice than no summary. I would keep a three-line log per source — what GenAI said, what the specification said, what I changed. I would decide what evidence the report needs first, which here would have meant running the protocol-on/off comparison before writing. I would also draw at least one figure myself.

::note:: AI assistance: GenAI helped me locate sections, check wording, and prepare the figures. The DevTools sessions, the reading of the cited sections, and the decision to remove the untested speed claim were mine.
