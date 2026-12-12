# When HTTP/3 Disappears: VPN Observations and UDP Proxying with MASQUE

::meta:: YU XXXX (XXXX) · CS5222 Computer Networks & Internets · 16 November 2026

## 1. A Browsing Observation Becomes a Networking Question

One afternoon I switched networks, and pages that usually opened at once felt slow. I opened the Network panel, and the Protocol column disagreed with itself: some rows said h3, others h2. I had assumed that a newer version of HTTP simply meant a faster page. Checking that assumption produced this report.

The first captures were misleading: the rows labelled h3 came from a Service Worker, which records how a response was originally obtained rather than how this session fetched it [1, 2]. I therefore compared fresh network responses, with caching disabled and the Service Worker bypassed, changing one setting at a time. With QUIC enabled and the VPN off, ten visible font responses used h3. With QUIC enabled and the VPN on, the visible rows used h2. With QUIC disabled, they used h2 again (Section 5). In every case the page still loaded.

The question is therefore about availability rather than speed: what must a path provide for HTTP/3 to work, and what has to be built when it does not?

## 2. The Problem: Different Paths Offer Different Services

HTTP/3 uses QUIC over UDP. QUIC implements reliability and congestion control itself, while UDP carries its packets [3]. A path therefore needs to carry UDP to the QUIC endpoint. RFC 9308 identifies UDP blocking as a deployment obstacle and explains the need for a TCP-based fallback [4].

A VPN is not one kind of thing. An IP tunnel such as WireGuard carries whatever the operating system sends, so QUIC survives it. A proxy that understands only HTTP CONNECT exposes a TCP byte stream, so QUIC does not survive. My client behaved like the second kind: the same page switched back to h3 once I disconnected it. I did not inspect its settings, so this is an inference from behaviour. Figure 1 separates the cases.

（图片缺失：Figure 1. Services exposed to the client.）

**Figure 1.** Services exposed to the client. Direct QUIC needs UDP on the whole path; an IP tunnel can carry it; a TCP-only proxy cannot; a CONNECT-UDP relay exposes UDP forwarding even when the outer connection is HTTP. Prepared with GenAI assistance from [4, 5, 6].

## 3. CONNECT-UDP: A Control Request and a Datagram Path

RFC 9298 lets a client request UDP forwarding to a target host and port. With HTTP/2 or HTTP/3 it uses Extended CONNECT: :method is CONNECT and :protocol is connect-udp. The URI template identifies the target. After accepting the request, the proxy opens a UDP socket and forwards payloads between the HTTP connection and the target [5, Section 3].

The control request and payload delivery have distinct roles. Over HTTP/3, control information uses a reliable request stream. When negotiated, HTTP Datagrams use QUIC DATAGRAM frames associated with that request; the payload is not carried in the reliable stream. DATAGRAM frames are congestion-controlled but not retransmitted by QUIC [6, Section 2; 7, Section 5]. Figure 2 shows the separation.

（图片缺失：Figure 2. Control and data on one outer connection.）

**Figure 2.** Control and data share one outer QUIC connection but use different frame types. The request identifies the target; the DATAGRAM path carries UDP payloads. Prepared with GenAI assistance from [5, 6, 7].

The proxy removes the HTTP encapsulation and sends the UDP payload to the target. For an inner QUIC flow that payload is an inner QUIC packet; DNS and real-time media are other UDP workloads, with different reliability requirements, so the proxy must not assume that every UDP application retransmits lost data.

**Main innovation.** CONNECT-UDP gives HTTP a standardised UDP proxy service alongside traditional TCP CONNECT, and HTTP Datagrams give a common abstraction across HTTP versions, separating the carried service from the outer transport [5, 6].

## 4. Connectivity, Reliability, and the Cost of Encapsulation

**Outer-path connectivity.** Using HTTP/3 to the relay does not bypass UDP blocking on the same client–relay path. If HTTP/3 is unavailable, HTTP Datagrams can use the Capsule Protocol over HTTP/2: capsules are carried reliably on a stream, while the relay still sends UDP to the target [6, Sections 2.2-3.5]. Apple's relay APIs support HTTP/2 as a backup when QUIC is blocked [8]. The recursion is the detail I find most interesting: the fix for a blocked transport is itself a transport that can be blocked, and it degrades to the fallback it was meant to avoid.

**Loss recovery and congestion.** An HTTP/3 DATAGRAM path avoids adding reliable retransmission to the tunnelled payload. If an inner QUIC flow is instead carried through a TCP-based HTTP connection, inner and outer loss recovery can both react to losses. Nested congestion control arises when the inner protocol is congestion-controlled; it is not a property of every UDP payload [5, Section 6]. Unreliable DATAGRAM delivery still follows outer QUIC congestion control [7, Section 5.4].

**MTU and ECN.** Encapsulation reduces the space available for payloads within the path's maximum transmission unit (MTU). In the HTTP/3 DATAGRAM case, an oversized UDP payload received from the target should be dropped, and an ICMP Packet Too Big message sent to that target [5, Section 6.1]. CONNECT-UDP also does not propagate IP Explicit Congestion Notification (ECN) markings: there is no inner IP header, and proxy-to-target packets are marked Not-ECT [5, Section 6.2].

**The main challenge is cumulative.** Each wrapper costs payload space, a congestion signal, or a second controller, and the relay itself has to exist.

**Connection to the course.** Chapter 2 supplies HTTP request-response semantics. Chapter 3 separates reliable delivery from congestion control, explaining how one QUIC connection can support a reliable control stream and unreliable datagrams at once. Chapter 4 supplies encapsulation and MTU: proxying a UDP payload is not the same as tunnelling a whole IP packet. Chapter 1 distinguishes delay from throughput; a change in which protocol is available establishes neither by itself [9].

**Future development.** A useful direction is choosing the outer HTTP transport according to reachability and application needs. An evaluation should separate successful UDP proxying, datagram loss and latency, and goodput.

## 5. Reading the Browser Evidence

The captures compare one webmail application in the same browser on the same network (Chrome 157.0.8103.78, arm64, macOS), with caching disabled and the Service Worker bypassed. The two settings that changed were Chrome's QUIC option and the VPN state.

**Table 1. Protocol labels in the recorded conditions.** Counts describe the filtered observations, not a fixed set of identical requests; captures and source notes are in the Appendix.

| Condition | QUIC | VPN | Visible font responses | Document responses | Requests |
| --- | --- | --- | --- | --- | --- |
| A | Disabled | Off | All h2 | 5 of 5 h2; main 328 kB, 966 ms | 373 |
| B | Enabled | Off | Ten of ten h3 | main h2, 330 kB, 1.01 s; one h3 | 415 |
| C | Enabled | On | All h2 | main h2, 329 kB, 1.14 s | 363 |

A and B show that changing the QUIC setting can change protocol selection within the same application; B and C associate the VPN state with a different result. A page can involve several origins, so it need not use one HTTP version throughout. What the observation establishes is the dependency itself: with only the path changed, the same page used a different transport.

**Evidence boundary.** These are single-reload protocol observations, not a performance benchmark or a MASQUE deployment test. The VPN configuration and the QUIC connection attempts were not inspected, so the captures do not establish UDP blocking, a TCP-only proxy, or why h3 was absent. Distinguishing those causes would require browser connection logs, path tests, and configuration inspection; page-load time alone would not distinguish them.

## 6. Assessment

My main conclusion is that an application protocol depends on the service the path exposes, not only on browser and server support. MASQUE makes that distinction concrete: CONNECT-UDP exposes UDP forwarding through HTTP, while HTTP/3 DATAGRAMs and TCP-based Capsules offer different outer delivery behaviour. Its value is flexible proxying with explicit costs in congestion interaction, payload size, and congestion signalling. For a latency-sensitive QUIC flow I would prefer an available HTTP/3 datagram path and retain a TCP-based alternative for connectivity. The decision should follow the workload and the path, not the assumption that every tunnel behaves alike.

## AI Assistance Acknowledgment

OpenAI Codex helped locate and interpret the specifications, revise wording, and prepare Figures 1-2 and Table 1 on 15-16 November 2026 [10]. I ran the browser comparisons myself, read RFC 9298 Sections 3 and 6 and RFC 9221 Section 4 to check the mechanisms, and removed claims that the captures could not support. No performance benchmark was conducted.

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
