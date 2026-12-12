# When HTTP/3 Disappears: VPN Observations and UDP Proxying with MASQUE

YU XXXX (XXXX) | CS5222 Computer Networks & Internets | 16 November 2026

## 1. A Browsing Observation Becomes a Networking Question

While investigating HTTP/3 in everyday webmail, I found that Chrome's Protocol column showed different results as I changed the browser's QUIC setting and connected or disconnected a VPN client. With QUIC enabled and the VPN off, ten visible font responses used h3; with the VPN on, the visible rows used h2. The page still loaded. The change raised a question about availability rather than speed: what must a path provide for HTTP/3 to work?

I first checked response sources because earlier Outlook rows labelled h3 were served by a Service Worker [1, 2]. I then compared fresh network responses with caching disabled and the Service Worker bypassed. Section 5 summarizes the observations. They motivated studying MASQUE, a family of HTTP proxying mechanisms, particularly CONNECT-UDP: a way to ask an HTTP proxy to carry UDP traffic.

## 2. The Problem: Different Paths Offer Different Services

HTTP/3 uses QUIC over UDP. QUIC implements reliability and congestion control itself, while UDP carries its packets [3]. A path therefore needs to carry UDP to the QUIC endpoint. RFC 9308 identifies UDP blocking as a deployment obstacle and explains the need for a TCP-based fallback [4].

An IP tunnel can carry IP packets containing UDP, subject to its configuration and path. A traditional HTTP CONNECT proxy instead exposes a TCP byte stream; UDP proxying requires an additional mechanism. Importantly, a tunnel's outer transport and the traffic it carries are different: UDP can be encapsulated inside a TCP-based HTTP connection. Figure 1 distinguishes these cases.

::figure1::

**Figure 1.** Services exposed to the client. An HTTP/3-based UDP proxy still needs UDP on the client-relay path; a TCP-based HTTP alternative can carry HTTP Datagrams using Capsules. AI-assisted schematic from [4, 5, 6].

::page::

## 3. CONNECT-UDP: A Control Request and a Datagram Path

RFC 9298 lets a client request UDP forwarding to a target host and port. With HTTP/2 or HTTP/3, it uses Extended CONNECT: :method is CONNECT and :protocol is connect-udp. The URI template identifies the target. After accepting the request, the proxy opens a UDP socket and forwards payloads between the HTTP connection and target [5, Section 3].

The control request and payload delivery have distinct roles. Over HTTP/3, control information uses a reliable request stream. When negotiated, HTTP Datagrams use QUIC DATAGRAM frames associated with that request; their payload is not transported inside the reliable request stream. DATAGRAM frames are congestion-controlled but are not retransmitted by QUIC [6, Section 2; 7, Section 5]. Figure 2 shows this separation.

::figure2::

**Figure 2.** HTTP/3 control and data share an outer QUIC connection but use different frame types. The request identifies the target; the DATAGRAM path carries UDP payloads. AI-assisted schematic from [5, 6, 7].

The proxy removes the HTTP encapsulation and sends the UDP payload to the target. For an inner QUIC flow, that payload is an inner QUIC packet; DNS and real-time media are other possible UDP workloads. Their reliability requirements differ, so the proxy must not assume that every UDP application already retransmits lost data.

**Main innovation.** CONNECT-UDP gives HTTP a standardized UDP proxy service alongside traditional TCP CONNECT. HTTP Datagrams provide the common abstraction across HTTP versions, separating the carried service from the outer transport [5, 6].

::page::

## 4. Connectivity, Reliability, and the Cost of Encapsulation

**Outer-path connectivity.** Using HTTP/3 to the relay does not bypass UDP blocking on that same client-relay path. If HTTP/3 is unavailable, HTTP Datagrams can use the Capsule Protocol over HTTP/2. Capsules are reliably carried by a stream, while the relay still sends UDP to the target [6, Sections 2.2-3.5]. Apple's relay APIs support HTTP/2 as a backup when QUIC is blocked [8]. This preserves a UDP proxy service, although it changes the outer delivery behavior.

**Loss recovery and congestion.** An HTTP/3 DATAGRAM path avoids adding reliable retransmission to the tunneled payload. If an inner QUIC flow is instead carried through a TCP-based HTTP connection, inner and outer loss recovery can both react to losses. Similarly, nested congestion control arises when the inner protocol is congestion-controlled; it is not a property of every UDP payload [5, Section 6]. Unreliable DATAGRAM delivery still follows outer QUIC congestion control [7, Section 5.4].

**MTU and ECN.** Encapsulation reduces the space available for payloads within the path's maximum transmission unit (MTU). In the HTTP/3 DATAGRAM case, an oversized UDP payload received from the target should be dropped and an ICMP Packet Too Big message sent to that target [5, Section 6.1]. CONNECT-UDP also does not transparently propagate IP Explicit Congestion Notification (ECN) markings across the proxy: there is no inner IP header, and proxy-to-target packets are marked Not-ECT under RFC 9298 [5, Section 6.2].

**Connection to the course.** Chapter 2 supplies HTTP request-response semantics. Chapter 3 separates reliable delivery from congestion control, explaining how one QUIC connection supports reliable control and unreliable datagrams. Chapter 4 supplies encapsulation and MTU concepts: proxying a UDP payload is different from tunneling a complete IP packet. Chapter 1 distinguishes delay from throughput; a change in available protocol establishes neither by itself [9].

**Future development.** A useful direction is selecting the outer HTTP transport according to reachability and application needs. Evaluation should distinguish successful UDP proxying, datagram loss and latency, and goodput. A relay that remains reachable is useful, but its choice of outer transport also determines which delivery dependencies it introduces.

::page::

## 5. Reading the Browser Evidence

The submitted captures compare one webmail application in Chrome on macOS. The recorded conditions use caching disabled and the Service Worker bypassed; the two changed settings are Chrome's QUIC option and VPN state.

| Condition | QUIC | VPN | Visible font responses | Document responses |
| --- | --- | --- | --- | --- |
| A | Disabled | Off | All h2 | Five of five h2 |
| B | Enabled | Off | Ten of ten h3 | Main document h2; another h3 |
| C | Enabled | On | All h2 | Main document h2 |

**Table 1.** Protocol labels in the recorded conditions. Counts describe the filtered observations, not a fixed set of identical requests. Captures and source notes are in the Appendix.

A and B show that changing the QUIC setting can change protocol selection for resources within the same application. B and C associate the VPN state with a different observed result. A page can involve several origins and connections, so it need not use one HTTP version throughout.

**Evidence boundary.** These are single-reload protocol observations, not a performance benchmark or a MASQUE deployment test. The VPN configuration and QUIC connection attempts were not inspected, so the captures do not establish UDP blocking, a TCP-only proxy, or why h3 was absent. Distinguishing those causes requires browser connection logs, path tests, and configuration inspection; page-load time alone would not distinguish them.

## 6. Assessment

My main conclusion is that an application protocol depends on the service exposed by the path, not only on browser and server support. MASQUE makes that distinction concrete: CONNECT-UDP exposes UDP forwarding through HTTP, while HTTP/3 DATAGRAMs and TCP-based Capsules offer different outer delivery behavior. Its value is flexible proxying with explicit costs in congestion interactions, payload size, and congestion signalling. For a latency-sensitive QUIC flow, I would prefer an available HTTP/3 datagram path and retain a TCP-based alternative for connectivity. The decision should follow the workload and path, rather than the assumption that every tunnel behaves alike.

## AI Assistance Acknowledgment

OpenAI Codex helped locate and interpret specifications, revise text, and prepare Figures 1-2 and Table 1 [10]. Browser observations are the author's supplied records; specifications support the mechanism analysis. The Reflection Log describes the learning and verification process.

::page::

## References

[1] Google, "Network features reference," Chrome DevTools documentation, accessed 16 November 2026. https://developer.chrome.com/docs/devtools/network/reference

[2] Google, "Improving the service worker development experience," Workbox documentation, accessed 16 November 2026. https://developer.chrome.com/docs/workbox/improving-development-experience

[3] M. Bishop, "HTTP/3," RFC 9114, June 2022. https://www.rfc-editor.org/rfc/rfc9114.html

[4] M. Kühlewind and B. Trammell, "Applicability of the QUIC Transport Protocol," RFC 9308, September 2022. https://www.rfc-editor.org/rfc/rfc9308.html

[5] D. Schinazi, "Proxying UDP in HTTP," RFC 9298, August 2022. https://www.rfc-editor.org/rfc/rfc9298.html

[6] D. Schinazi and L. Pardue, "HTTP Datagrams and the Capsule Protocol," RFC 9297, August 2022. https://www.rfc-editor.org/rfc/rfc9297.html

[7] T. Pauly, E. Kinnear, and D. Schinazi, "An Unreliable Datagram Extension to QUIC," RFC 9221, March 2022. https://www.rfc-editor.org/rfc/rfc9221.html

[8] Apple, "Ready, set, relay: Protect app traffic with network relays," WWDC23 session 10002, 2023. https://developer.apple.com/videos/play/wwdc2023/10002/

[9] CS5222, lecture slides for Chapters 1-4, Semester A 2026/27, City University of Hong Kong. Course materials supplied through Canvas.

[10] OpenAI, Codex, AI-assisted discussion, explanations, drafting, and diagram preparation, 15-16 November 2026. Tool: https://openai.com/codex/. Interaction in a private chat; preparation notes retained separately.