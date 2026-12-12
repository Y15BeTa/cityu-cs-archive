# Does HTTP/3 Eliminate Waiting? Stream Independence, QPACK, and Congestion

::meta:: YU XXXX (XXXX) · CS5222 Computer Networks & Internets · 16 November 2026

## 1. How I Encountered HTTP/3, and the Question It Raised

During ordinary browsing one day, I switched networks and pages that usually opened at once became slow. I assumed the network change was the whole explanation until I opened Chrome DevTools on 16 November 2026 and added the Protocol column. The labels did not agree: several rows in Outlook's web client showed h3, while a later refresh with Disable cache checked showed h2; LeetCode's main document showed h2 at 19.0 kB and 577 ms [1, 2, 3]. I knew from this course that the transport layer offers TCP and UDP, but not what HTTP/3 changed, nor why one page could show two different labels.

The label alone does not explain why a page feels slow, so this report asks a narrower question: which waiting dependencies does QUIC remove, and which remain? It compares HTTP/2 over TCP with HTTP/3 over QUIC, then examines three dependencies that stream independence does not remove: loss of a shared packet, QPACK decoding, and connection-wide congestion control. The argument is that QUIC changes the scope of ordered delivery, not the existence of ordering.

**Scope.** This report works from primary specifications. It does not measure performance: the DevTools sessions in Section 5 compare which protocol carried each request, not how fast a page loaded, and no speed claim is made.

## 2. The Problem: HTTP/2 over TCP

HTTP/2 multiplexes request-response exchanges over one TCP connection. TCP delivers a single ordered byte stream, so missing earlier bytes prevent delivery of later bytes even when those bytes belong to a different HTTP/2 stream. The parallel nature of HTTP/2's multiplexing is invisible to TCP's loss recovery, so a lost packet stalls every active transaction [4, Section 1.1]. Arrival is not delivery: bytes that have reached the receiver can still be undeliverable.

Figure 1 shows the consequence: with A1 missing, B1 waits behind the gap even though it has already arrived. The design goal of HTTP/3 is to let concurrent exchanges proceed without imposing one delivery order across all of them [4, Sections 1.1-1.2].

## 3. The Mechanism: Independent QUIC Streams

HTTP/3 carries HTTP semantics over QUIC [4, Sections 1-2]. QUIC runs over UDP and provides reliable, ordered, per-stream delivery. Each stream has its own byte offsets, so offsets establish order within a stream rather than across the whole connection [5, Section 2].

In Figure 1, A2 still waits for A1 on stream A, but stream B delivers B1 without first recovering A1. The ordering requirement inside each stream is unchanged [5, Section 2]; only the cross-stream dependency disappears. UDP does not itself provide reliability: QUIC adds acknowledgments and loss recovery, and information carried in a lost packet is sent again in new frames [5, Section 13.3]. Using UDP as a carrier therefore does not mean that HTTP/3 abandons reliability.

Stream independence narrows the unit of blocking from the connection to the packet, but it does not remove blocking inside that unit. If one packet carries frames for streams A and B and is lost, B's bytes in that packet cannot be delivered until they are sent again, even though B's later packets have already arrived. QUIC removes connection-wide ordering; it cannot make a stream independent of the packet that carried its data.

**Connection to the course.** Chapter 2 treats HTTP as an application-layer protocol, so concurrent exchanges still depend on the transport service beneath them. Chapter 3 supplies the vocabulary used here — UDP, reliable data transfer, TCP, and congestion control — and QUIC shows that reliability can be built above UDP while the ordering boundary moves. Chapter 1 distinguishes delay from throughput, which is why earlier delivery of one resource does not by itself establish a faster page.

（图片缺失：Figure 1. Delivery behaviour when A1 is lost.）

**Figure 1.** Delivery blocking in HTTP/2 over TCP versus HTTP/3 over QUIC. A1 is missing; A2 and B1 have arrived. Blocks represent data ranges, not packet boundaries. B1 is complete and has no other application-level dependency. Prepared with GenAI assistance from [4, Sections 1.1-2] and [5, Section 2].

## 4. What QUIC Changes, and What It Does Not

### 4.1 The Main Innovation

The main innovation is not the use of UDP. It is the relocation of reliability, ordering, and security into the transport itself: QUIC provides reliability per stream, congestion control per connection, and it carries TLS 1.3 inside the handshake rather than above a separate transport [4, Section 1.2]. A new QUIC connection sends application data after one round trip, against two for TCP plus TLS 1.3, and a resumed connection can use 0-RTT data [10, Section 4.6]. Part of the latency a user notices is therefore connection setup rather than head-of-line blocking. HTTP/2 with TLS 1.3 also allows early data; the difference is that QUIC does not pay a separate TCP handshake first.

QUIC also changes what a connection is. It is identified by a connection ID rather than the four-tuple of addresses and ports, so a client that moves from Wi-Fi to a cellular network can keep its streams and congestion state [5, Section 9]. This is the mobility problem of Chapter 7 seen at the transport layer: TCP would treat the address change as a new connection.

（图片缺失：Figure 2. Connection setup before the first application byte.）

**Figure 2.** Round trips before application data can be sent. QUIC integrates TLS 1.3, so a new connection needs one round trip; a resumed connection can send 0-RTT data [4, Section 1.2; 10, Section 4.6]. Prepared with GenAI assistance.

### 4.2 The Main Challenge

The main challenge is that the mechanism depends on the path. QUIC needs UDP to pass, and RFC 9308 documents networks and middleboxes where it does not, which is why applications need a fallback or must accept connection failure [7, Section 2]. The residual dependencies also remain: a lost packet still stalls every stream it carried, QPACK can still block decoding, and one congestion controller still governs all streams. Table 1 separates these causes.

### 4.3 Shared Congestion Control

QUIC provides reliability per stream but congestion control across the connection [4, Section 1.2]. Removing a delivery dependency does not create path capacity. If congestion reduces the connection's sending allowance, new data on stream B can be delayed even when B has lost nothing. Independent delivery and independent bandwidth are different properties, and confusing them is the most common overclaim in popular explanations of HTTP/3.

### 4.4 QPACK: A Dependency Above the Transport

HTTP fields are compressed with QPACK, which may reference predefined static entries, dynamic entries created during the connection, or literal representations [8, Sections 2-2.1]. Suppose encoded response headers reference dynamic entry E, but the instruction that defines E has not arrived. The decoder can receive the headers and still be unable to decode them: it lacks decoding state, not bytes. QUIC does not guarantee order between streams, so this can happen without any congestion [8, Section 2.1.2].

QPACK bounds the risk with SETTINGS_QPACK_BLOCKED_STREAMS: the encoder must never let more streams risk blocking than the decoder promised to support [8, Section 2.1.2]. Static references and literals avoid the risk entirely, at a cost in compression, so the trade-off between encoded size and decoding delay sits above the transport.

**Table 1. Distinct causes of waiting.** Transport ordering, packet loss, and congestion differ from QPACK's application-layer dependency. Compiled by me from [4, Sections 1.1-1.2], [5, Sections 2 and 13.3], and [8, Section 2.1.2].

| Mechanism / layer | Immediate cause | Affected progress | What QUIC changes |
| --- | --- | --- | --- |
| TCP ordering / transport | Earlier connection bytes missing | Later bytes on that connection cannot be delivered | Removes this cross-stream dependency |
| QUIC stream ordering / transport | Earlier bytes missing within one stream | Later bytes in that stream wait | Ordering remains within each stream |
| Packet loss / transport | Frames for several streams share one lost packet | Every stream with data in that packet waits for retransmission | Narrows the block; does not remove it |
| QPACK decoding / application | Required dynamic-table entry not yet available | Dependent field section cannot be decoded | Cannot supply missing decoding state |
| Shared congestion control / transport | Sender reduces its sending allowance | Further sending on several streams may slow | Does not create capacity per stream |

### 4.5 Future Directions

Adaptive QPACK encoding could balance compression savings against the risk of a blocked decode; that is a design proposal, not an announced feature. An evaluation would vary loss, delay, and repeated-header patterns, measuring encoded bytes and the time until headers become usable. The comparison in Section 5 covers protocol selection only; a larger version would add controlled loss and delay, and measure the time until an otherwise unaffected resource becomes usable.

## 5. What the DevTools Sessions Show, and What They Do Not

To test the mechanism instead of assuming it, I reloaded one page (Gmail) twice on the same network, with the cache disabled and the Service Worker bypassed, changing only Chrome's QUIC setting (Chrome 157 on macOS). With QUIC disabled, every font response and all five document requests were h2. With QUIC enabled, all ten font responses were h3, and the main document stayed h2 (330 kB, 1.01 s) while a document fetched by a script was h3. The same page therefore used two protocols at once: the label is negotiated per origin and per request, not per page. I chose a second webmail client because the first one's h3 rows came from a Service Worker, which made its labels hard to interpret.

The earlier webmail capture shows the same lesson from the other direction. Its h3 rows were marked (ServiceWorker); once the Service Worker was bypassed, the same files were requested again and labelled h2, so those labels described how the response had been obtained rather than how this session transferred it. Neither session measures blocking: no loss was injected, and the two runs differ in scale (373 and 415 requests). A label says which transport carried a response, not how much time the page took. The captures and the source checks are reproduced in the Appendix.

## 6. Personal Assessment

QUIC's value is that already-received data on an unaffected stream can be delivered without waiting for another stream's missing bytes. That helps concurrent, independent transfers, and it does not establish that HTTP/3 is always faster or better for large transfers. Stream ordering, packet loss, QPACK dependencies, and shared congestion control all remain. A performance claim therefore has to name the workload and the delay being measured; the protocol label alone is not evidence.

## AI Assistance Acknowledgment

GenAI (OpenAI Codex) helped locate sections, explain terminology, revise wording, and prepare Figures 1 and 2 and Table 1 on 15-16 November 2026 [9]. I read the sections cited here and checked the claims this report relies on, including RFC 9000 Section 13.3 and RFC 9204 Section 2.1.2. No performance benchmark was conducted.

## References

[1] Google, "Network features reference," Chrome DevTools documentation, accessed 16 November 2026. https://developer.chrome.com/docs/devtools/network/reference

[2] Google, "Improving the service worker development experience," Workbox documentation, accessed 16 November 2026. https://developer.chrome.com/docs/workbox/improving-development-experience

[3] Google, Chrome DevTools Protocol, "Network.Response" fields, accessed 16 November 2026. https://chromedevtools.github.io/devtools-protocol/tot/Network/#type-Response

[4] M. Bishop, "HTTP/3," RFC 9114, June 2022. https://www.rfc-editor.org/rfc/rfc9114.html

[5] J. Iyengar and M. Thomson, Eds., "QUIC: A UDP-Based Multiplexed and Secure Transport," RFC 9000, May 2021. https://www.rfc-editor.org/rfc/rfc9000.html

[6] CS5222, lecture slides for Chapters 1-3 and 7: Introduction, Application Layer, Transport Layer, and Wireless and Mobile Networks, Semester A 2026/27, City University of Hong Kong. Course materials supplied through Canvas.

[7] M. Kühlewind and B. Trammell, "Applicability of the QUIC Transport Protocol," RFC 9308, September 2022. https://www.rfc-editor.org/rfc/rfc9308.html

[8] C. Krasic, M. Bishop, and A. Frindell, Eds., "QPACK: Field Compression for HTTP/3," RFC 9204, June 2022. https://www.rfc-editor.org/rfc/rfc9204.html

[9] OpenAI, Codex, AI-assisted discussion, explanations, drafting, and diagram preparation, 15-16 November 2026. Tool: https://openai.com/codex/. Interaction in a private chat; preparation notes retained separately.

[10] M. Thomson and S. Turner, "Using TLS to Secure QUIC," RFC 9001, May 2021. https://www.rfc-editor.org/rfc/rfc9001.html
