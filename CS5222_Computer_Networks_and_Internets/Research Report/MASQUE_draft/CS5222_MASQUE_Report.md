# When a VPN Breaks HTTP/3: UDP Blocking, Tunnels, and Proxying UDP in HTTP

::meta:: YU XXXX (XXXX) · CS5222 Computer Networks & Internets · 16 November 2026

## 1. What I Saw, and Why It Is Strange

One afternoon I switched networks, and pages that usually opened at once felt slow. I opened the Network panel, and the Protocol column disagreed with itself: some rows said h3, others h2. I had assumed that a newer version of HTTP simply meant a faster page, so I ran a controlled version of the observation on 16 November 2026 with the cache disabled and the Service Worker bypassed, loading the same page twice and changing only Chrome's QUIC setting. With QUIC disabled the Font filter showed only h2 responses; with it enabled, all ten font responses were h3 [1, 2]. I then repeated that run with my VPN client connected: every request was h2 again, including files that had been h3 minutes earlier, and changing the QUIC setting made no difference.

The page, the browser, and the machine were the same. Only the path was different. A VPN is supposed to add a layer, not remove a transport protocol. The page still loaded, and nothing in the interface said that its transport had changed; it simply stopped being HTTP/3. This report asks why the path decides which protocol the browser may use, and what has to be built for UDP to survive a tunnel.

## 2. Why QUIC Depends on UDP

HTTP/3 carries HTTP semantics over QUIC, and QUIC runs over UDP [4, Section 2]. The choice is not cosmetic. QUIC implements its own acknowledgments, loss recovery, and congestion control, so it does not need TCP's; what it needs is a transport that middleboxes already forward, and that transport is UDP.

The same choice makes QUIC the fragile one. A tunnel that carries IP can carry UDP, but a tunnel that carries only TCP cannot, and neither can a proxy that implements only the HTTP CONNECT method. Some networks go further and block UDP port 443 on purpose, because a QUIC flow cannot be inspected like a TCP flow and can slip past a proxy that understands only TCP [5, Section 2]. When the path refuses UDP, the browser does not retry indefinitely: after failures it treats the origin as unreachable over QUIC and uses TCP plus TLS for a period, which the Protocol column reports as h2 [1].

That description fits my observation exactly. With the VPN connected, the browser was not choosing a worse protocol; it had no choice left.

A VPN is not one kind of thing. An IP-level tunnel such as WireGuard carries whatever the operating system sends, so QUIC survives it. A proxy that understands only HTTP CONNECT carries TCP, so QUIC does not survive. MASQUE (Multiplexed Application Substrate over QUIC Encryption) is a third shape: a proxy that carries UDP inside HTTP. Figure 1 places the three shapes side by side. My client behaved like the second: the same page switched back to h3 once I disconnected it. I did not inspect the client's settings, so this is an inference from behaviour.

## 3. The Workaround: Asking a Proxy to Carry UDP

MASQUE reverses the direction of the fix. Instead of asking the network to carry UDP, the client asks an HTTP proxy to open the UDP flow on its behalf. In RFC 9298 the client sends a request carrying the connect-udp upgrade token, with the target host and port in a URI template; a successful response commits the proxy to converting HTTP Datagrams into UDP packets and back [6, Section 3].

The payload is not an HTTP body but a datagram. HTTP Datagrams are defined in RFC 9297 and, over HTTP/3, they ride in QUIC DATAGRAM frames [7, Section 2; 8, Section 4]. Those frames are unreliable and unordered on purpose: the tunnel must not add reliability that the inner protocol already provides, or QUIC's retransmission would duplicate the inner one.

Figure 2 shows the nesting. The outer packet is ordinary UDP to the relay. Inside it is a QUIC packet, protected by TLS 1.3. Inside that is an HTTP/3 request stream and a datagram frame. Inside the frame is the payload the client originally wanted to send: a DNS query, a WebRTC media packet, or a complete QUIC handshake. The relay never parses that payload; it only needs an HTTP/3 connection and a UDP socket.

The main innovation is not that UDP is tunnelled, but that it is carried as HTTP datagrams: the proxy needs nothing but HTTP to move traffic it cannot parse.

**Connection to the course.** Chapter 3 treats UDP as a best-effort service and TCP as providing reliability and congestion control; MASQUE is a case where those two decisions are deliberately separated, with unreliability kept inside and reliability used only for the tunnel [3]. Chapter 4 supplies the vocabulary for the layering: each wrapper is an encapsulation, and the MTU cost in Section 4 is the classic price of adding one [3]. Chapter 1 separates delay from throughput; this case adds a third thing a path can take away, which is the transport itself [3].

（图片缺失：Figure 1. Three paths from the browser to the server.）

**Figure 1.** Three paths from the browser to the server. Direct, a tunnel that carries only TCP, and a MASQUE relay. Prepared with GenAI assistance from [5, Section 2] and [6, Section 3].

（图片缺失：Figure 2. What the relay carries.）

**Figure 2.** What the relay carries. Each layer is added by a different party: the client builds the inner payload, the HTTP/3 connection wraps it, and the network sees only the outer UDP packet. Prepared with GenAI assistance from [6, Section 5; 7, Section 2].

## 4. What the Relay Costs

RFC 9298 is explicit about two costs. Proxied traffic incurs at least two nested congestion controllers, because both the outer HTTP connection and the inner flow react to loss [6, Section 6]. When the tunnel runs over TCP rather than HTTP/3 there are also two nested loss recovery mechanisms, and both can retransmit the same data; the remedy is to run the tunnel over HTTP/3, which is what deployments do [9].

MTU is the second. QUIC DATAGRAM frames cannot be fragmented, so a payload that does not fit is dropped, and the proxy is told to answer with an ICMP Packet Too Big [6, Section 6.1]. A tunnel therefore shrinks the usable datagram size for everything inside it.

A quieter cost. ECN markings do not survive: UDP proxying has no inner IP header, and a proxy must mark what it sends to the target as Not-ECT [6, Section 6.2], so the inner flow loses a congestion signal the outer one is using.

The recursion is the detail I find most interesting. Apple's relay uses MASQUE and, when QUIC is blocked on the path, falls back to HTTP/2 [9]. The fix for a blocked transport is itself a transport that can be blocked, and it degrades to the same fallback it was meant to avoid.

The main challenge is cumulative: each wrapper costs a congestion controller, an MTU, and an ECN signal, and the relay itself has to exist.

## 5. What My Comparison Shows

All three conditions loaded the same page, network, and browser; the only variables were Chrome's QUIC setting and the VPN.

**Table 1. Protocol labels under three conditions.** Font responses are those visible under the Font filter; document responses are those under the Doc filter. Compiled by me from the captures described in the Appendix.

| Condition | Chrome QUIC | VPN | Font responses | Document responses |
| --- | --- | --- | --- | --- |
| A | Disabled | off | all visible rows h2 | 5 of 5 h2 |
| B | Enabled | off | all 10 font rows h3 | main document h2, one h3 |
| C | Enabled | on | all visible rows h2 | main document h2 (329 kB, 1.14 s) |

Condition C is the one that matters here. Turning QUIC on did not change a single label while the VPN was connected, and turning the VPN off brought h3 back without touching anything else. Because the page is the same in all three rows, the difference cannot be a property of the site.

What this does not show: no loss was injected, so nothing here measures head-of-line blocking; no throughput was measured, so the report makes no claim about speed; and each condition is a single reload, so the counts are illustrative rather than statistical.

**What I would measure next.** A next version would add two conditions: an IP-level tunnel such as WireGuard, and an actual MASQUE relay. Comparing time to first byte across all five would separate two explanations my data cannot: whether the VPN blocked UDP or merely carried it badly. It would also be worth recording what the browser attempted, because the Protocol column shows the outcome of a negotiation and not the attempt.

## 6. Assessment

Blocking UDP is a defensible default for a network that cannot inspect QUIC, but the cost is invisible to the user: the page still loads, the address bar still shows the same site, and the transport has quietly changed. MASQUE is the honest response, because it lets the client keep UDP semantics while staying inside something the network can route and a proxy can carry — at the price of nested congestion control, a smaller MTU, and a relay that sees both ends. What I take from the experiment is narrower than "HTTP/3 is good": a transport protocol is available only where the path allows it.

## AI Assistance Acknowledgment

GenAI (OpenAI Codex) helped locate RFC sections, explain encapsulation, revise wording, and prepare Figures 1 and 2 on 15-16 November 2026 [10]. I read the sections cited here and checked the claims this report relies on, including RFC 9298 Sections 3 and 6. No performance benchmark was conducted.

## References

[1] Google, "Network features reference," Chrome DevTools documentation, accessed 16 November 2026. https://developer.chrome.com/docs/devtools/network/reference

[2] Google, "Improving the service worker development experience," Workbox documentation, accessed 16 November 2026. https://developer.chrome.com/docs/workbox/improving-development-experience

[3] CS5222, lecture slides for Chapters 1-3, Semester A 2026/27, City University of Hong Kong. Course materials supplied through Canvas.

[4] M. Bishop, "HTTP/3," RFC 9114, June 2022. https://www.rfc-editor.org/rfc/rfc9114.html

[5] M. Kühlewind and B. Trammell, "Applicability of the QUIC Transport Protocol," RFC 9308, September 2022. https://www.rfc-editor.org/rfc/rfc9308.html

[6] D. Schinazi, "Proxying UDP in HTTP," RFC 9298, August 2022. https://www.rfc-editor.org/rfc/rfc9298.html

[7] D. Schinazi and L. Pardue, "HTTP Datagrams and the Capsule Protocol," RFC 9297, August 2022. https://www.rfc-editor.org/rfc/rfc9297.html

[8] T. Pauly, E. Kinnear, and D. Schinazi, "An Unreliable Datagram Extension to QUIC," RFC 9221, March 2022. https://www.rfc-editor.org/rfc/rfc9221.html

[9] Apple, "Prepare, set up, and relay: using network relays to protect app traffic," WWDC23 session 10002, 2023. https://developer.apple.com/videos/play/wwdc2023/10002/

[10] OpenAI, Codex, AI-assisted discussion, explanations, drafting, and diagram preparation, 15-16 November 2026. Tool: https://openai.com/codex/. Interaction in a private chat; preparation notes retained separately.
