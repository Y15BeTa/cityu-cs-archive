# Reflection Log

::meta:: YU XXXX (XXXX) · CS5222 Computer Networks & Internets · 16 November 2026

## 1. What I Learned That I Did Not Know Before

Before this assignment I thought of HTTP/3 as a property of the browser and the server: if both support it, the page uses it. The experiment showed that it is also a property of the path. With the same browser, page, and settings, h3 appeared or disappeared depending on whether a VPN client was running. The reason turned out to be narrow: QUIC needs UDP, and a tunnel or proxy that carries only TCP cannot carry it. Before this, UDP was a chapter in the textbook; now it is the thing that decides which protocol I actually get. What surprised me most is that the tunnel is deliberately unreliable: a datagram that does not fit is dropped rather than retransmitted, because the inner protocol is already doing that job.

## 2. The Most Challenging Part

Explaining encapsulation. I could see from the RFCs that a UDP payload travels inside an HTTP Datagram inside a QUIC packet inside another UDP packet, but I could not explain it aloud until I drew it. The second difficulty was the experiment. My first runs showed no h3 anywhere, and I concluded that the network blocked QUIC; the cause was a VPN client on my own machine. I found it only by testing a second site and then turning the VPN off. For a while I had a tidy but wrong explanation, which was worse than having none.

## 3. How GenAI Helped and Hindered

GenAI helped me find the right document — MASQUE is not a name I would have searched for — explain the terms (upgrade token, capsule, datagram frame), and draw the two figures. It hindered me in two ways. The first framing it produced said the VPN made HTTP/3 slower; the captures contradicted that, because the page loaded in about the same time and only the protocol changed, so I had to replace the claim with "unavailable". It also produced sentences about UDP being "unreliable" that explained nothing about why QUIC chooses it anyway.

## 4. What I Did to Verify

I opened RFC 9298 and read Sections 3 and 6 myself, because those are the two the report leans on: Section 3 for what the client actually sends, Section 6 for the nested congestion controllers and the MTU rule. I checked that the DATAGRAM frame is defined in RFC 9221 rather than RFC 9298, which I had assumed at first. I read the description of Apple's relay to confirm that it falls back to HTTP/2 when QUIC is blocked. And I re-ran the browser comparison with the VPN both on and off, which is what made the first explanation collapse.

## 5. What I Would Do Differently

I would decide what the experiment has to distinguish before running it: one more condition, with the VPN on and QUIC already disabled, would have shown immediately that the flag was irrelevant in that state. I would keep a log of conditions while testing, because I had to reconstruct the order afterwards. And I would draw the encapsulation figure before writing the section about it, not after.

::note:: AI assistance: GenAI helped me locate sections, explain terminology, check wording, and prepare the figures. The browser comparisons, the reading of the cited sections, and the decision to replace the speed claim were mine.
