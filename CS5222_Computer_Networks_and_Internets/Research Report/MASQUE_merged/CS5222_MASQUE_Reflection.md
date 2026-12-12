# Reflection Log

::meta:: YU XXXX (XXXX) · CS5222 Computer Networks & Internets · 16 November 2026

## 1. What I Learned That I Did Not Know Before

I started by assuming that HTTP/3 is a property of the browser and the server: if both support it, the page uses it. Inspecting my webmail showed something narrower. Protocol selection also depends on the path and on the client's configuration, and the same page can use two protocols at once. Learning CONNECT-UDP then separated two ideas I had been treating as one: the UDP service offered to an application, and the transport that carries that service to a relay. A single QUIC connection can carry a reliable control stream and unreliable datagrams side by side, and when HTTP/3 is unavailable the same service can be carried as capsules over HTTP/2. The proxy service stays the same while its delivery behaviour changes.

## 2. The Most Challenging Part

Explaining encapsulation accurately was the hardest part. I had to keep three things apart: a request that establishes forwarding, the datagrams associated with it, and the difference between proxying a UDP payload and tunnelling a whole IP packet. The second difficulty was evidential. My first runs showed no h3 anywhere and I concluded that the network blocked QUIC; the cause was a VPN client on my own machine, and I found it only by testing a second site and then turning the VPN off. For a while I had a tidy but wrong explanation, which was worse than having none.

## 3. How GenAI Helped and Hindered

GenAI helped me find the relevant specifications, explain unfamiliar terms, and draw the figures. It hindered me by writing explanations that were broader than the evidence. The first draft described HTTP/3 as removing head-of-line blocking without distinguishing stream loss from packet loss, and a later one claimed that a tunnel adds no reliability because every inner protocol retransmits — which is not true of DNS or of real-time media. Both sentences had to be replaced with narrower claims, and the second one only became visible to me after I had read the DATAGRAM section of RFC 9298.

## 4. What I Did to Verify

I read RFC 9298 Sections 3 and 6 myself, because the report depends on both: Section 3 for what the client actually sends, Section 6 for nested congestion control, MTU, and ECN. I checked that the DATAGRAM frame is defined in RFC 9221 rather than RFC 9298, which I had assumed at first. I read Apple's relay description to confirm that it falls back to HTTP/2 when QUIC is blocked. And I re-ran the browser comparison with the VPN on and off, checking response sources so that Service Worker rows could not pass as evidence of a fresh transfer.

## 5. What I Would Do Differently

I would write down the competing explanations before collecting any observations, because I collected data for a question I had not yet defined. I would log the conditions during each run instead of reconstructing them afterwards. I would record connection attempts as well as successful responses, since the Protocol column shows the outcome of a negotiation and not the attempt. And I would keep a short source log — what the draft claimed, what the specification says, what I changed — so that corrections are recorded when they happen rather than at the end.

::note:: AI assistance: GenAI helped me locate sections, explain terminology, check wording, and prepare the figures. The browser comparisons, the reading of the cited sections, and the decision to replace the speed claim were mine.
