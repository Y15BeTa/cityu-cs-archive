# Reflection Log

YU XXXX (XXXX) | CS5222 Computer Networks & Internets | 16 November 2026

## 1. New learning

I initially treated HTTP/3 as a browser-and-server capability. Inspecting webmail showed that protocol selection also depends on the path and client configuration. Learning CONNECT-UDP then separated two ideas: the UDP service exposed to an application and the transport used to carry that service to a relay. HTTP/3 can carry unreliable datagrams alongside reliable control streams; HTTP/2 Capsules carry datagrams over a reliable stream. The same proxy service can therefore have different delivery behavior.

## 2. Main challenge

The hardest part was explaining encapsulation accurately. I needed to distinguish a request that establishes forwarding from the datagrams associated with it, and UDP payload proxying from IP tunneling. Another challenge was keeping an observation separate from its explanation. Seeing h2 with the VPN connected did not identify whether UDP was blocked or how the client forwarded traffic.

## 3. GenAI assistance

GenAI helped locate specifications, explain unfamiliar English terms, develop diagrams, and revise the report. Reviewing the draft also exposed overly broad explanations: saying that a VPN removed HTTP/3 or that an unreliable tunnel was necessary because every inner protocol already retransmitted data went beyond the evidence. Replacing those claims with specific mechanisms made the argument clearer.

## 4. Verification

I consulted RFC 9298 Sections 3 and 6 for UDP proxying and its performance considerations, RFC 9221 for QUIC DATAGRAM frames, and Apple's relay description for HTTP/2 backup. The revised explanation distinguishes HTTP/3 datagram delivery from the Capsule alternative. I also compared browser observations with QUIC and VPN settings changed, checking response sources to exclude Service Worker rows as proof of fresh transfers. The protocol outcomes guide the research question; they do not identify the VPN's internal mechanism.

## 5. Future improvement

Next time I would define the competing explanations before collecting observations and log the conditions during each run. I would record connection attempts as well as successful responses, and separate protocol selection from performance testing. A short source log stating the draft claim, the specification's rule, and the resulting correction would make both writing and verification more efficient.

AI assistance: OpenAI Codex helped locate and explain specifications, revise wording, and organize this reflection.
