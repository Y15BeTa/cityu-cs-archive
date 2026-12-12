# CS5222 Assignment 1 — Chapter 1 and Chapter 2

**Name:** YU XXXX  **Student ID:** XXXX

## Chapter 1

### P6. Propagation delay and transmission delay

**(a)** The propagation delay is the time for a single bit to travel across the whole link:

$$
d_{\text{prop}} = \frac{m}{s}
$$

**(b)** The transmission delay is the time to push the entire packet of $L$ bits onto the link at rate $R$:

$$
d_{\text{trans}} = \frac{L}{R}
$$

**(c)** Ignoring processing and queuing delays, the end-to-end delay is the sum of the two delays:

$$
d_{\text{end-to-end}} = d_{\text{prop}} + d_{\text{trans}} = \frac{m}{s} + \frac{L}{R}
$$

**(d)** Host A starts transmitting at $t = 0$, so it finishes pushing the last bit onto the link exactly at $t = d_{\text{trans}}$. At that moment the last bit is at Host A's end of the link, just leaving Host A.

**(e)** If $d_{\text{prop}} > d_{\text{trans}}$, the first bit (sent at $t = 0$) has traveled for $d_{\text{trans}}$ seconds but has not yet reached Host B. It is on the link at a distance

$$
s \cdot d_{\text{trans}} = \frac{sL}{R}
$$

meters from Host A.

**(f)** If $d_{\text{prop}} < d_{\text{trans}}$, the first bit reached Host B at time $t = d_{\text{prop}} < d_{\text{trans}}$. Therefore, at $t = d_{\text{trans}}$, the first bit is already at Host B (it has been fully received).

**(g)** Setting $d_{\text{prop}} = d_{\text{trans}}$:

$$
m = s \cdot \frac{L}{R} = 2.5 \times 10^{8}\ \text{m/s} \times \frac{120\ \text{bits}}{56{,}000\ \text{bps}} \approx 5.36 \times 10^{5}\ \text{m} \approx 536\ \text{km}
$$

So the propagation delay equals the transmission delay when the two hosts are about 536 km apart.

### P31. Message segmentation

Each link has rate $R = 2$ Mbps $= 2 \times 10^{6}$ bps, and the message is $8 \times 10^{6}$ bits long.

**(a)** Without segmentation, the source must transmit the whole message before the first switch can receive it (store-and-forward):

- Source to first switch: $\dfrac{8 \times 10^{6}}{2 \times 10^{6}} = 4$ s.
- With three links used one after another: total time $= 3 \times 4 = 12$ s.

**(b)** With segmentation, each packet is $10{,}000$ bits:

- First packet from source to first switch: $\dfrac{10^{4}}{2 \times 10^{6}} = 5 \times 10^{-3}$ s $= 5$ ms.
- The source begins sending the second packet at $t = 5$ ms and finishes at $t = 10$ ms. Ignoring propagation delay, the second packet is fully received at the first switch at $t = 10$ ms.

**(c)** Because of pipelining, the links work simultaneously. The last (800th) packet is fully transmitted by the source at $800 \times 5\ \text{ms} = 4000$ ms, and it then needs two more store-and-forward hops ($2 \times 5$ ms):

$$
T = (800 + 2) \times 5\ \text{ms} = 4010\ \text{ms} \approx 4.01\ \text{s}
$$

**Comment:** Segmentation reduces the total time from 12 s to about 4.01 s — nearly a factor of 3 — because the three links now carry packets simultaneously (pipelining) instead of being used strictly one after another.

**(d)** Besides reducing delay, message segmentation also:

- **Shares the links fairly:** a huge message would monopolize the links; small packets let other traffic be interleaved.
- **Reduces retransmission cost:** if a packet is corrupted, only about 10,000 bits need to be retransmitted instead of the whole 8-Mbit message.
- **Respects buffer limits:** packet switches have limited buffer memory, and small packets fit more easily.

**(e)** The drawbacks of message segmentation:

- **Header overhead:** every packet carries header bytes, so more total bits are sent and the effective throughput drops.
- **Processing overhead:** each packet must be processed and forwarded at every switch, increasing the total work.
- **Out-of-order arrival and reassembly complexity:** packets may arrive out of order (or be lost), so the receiver needs extra logic and buffering to reassemble the original message.

## Chapter 2

### P17. POP3 transaction

**(a)** Download-and-delete mode. The client marks message 1 for deletion, retrieves message 2, marks it for deletion, and then quits:

```
C: dele 1
C: retr 2
S: blah blah ...
S: .........blah
S: .
C: dele 2
C: quit
S: +OK POP3 server signing off
```

With download-and-delete, messages 1 and 2 are permanently deleted from the server when the session ends (at quit).

**(b)** Download-and-keep mode:

```
C: retr 2
S: blah blah ...
S: .........blah
S: .
C: quit
S: +OK POP3 server signing off
```

Unlike part (a), no dele commands are issued; in keep mode, messages 1 and 2 remain on the server after quit.

**(c)** Second POP session (download-and-keep, no new messages in the five-minute interval):

```
C: list
S: 1 498
S: 2 912
S: .
C: retr 1
S: blah blah ...
S: .........blah
S: .
C: retr 2
S: blah blah ...
S: .........blah
S: .
C: quit
S: +OK POP3 server signing off
```

Because the messages were not deleted and POP3 keeps no "already read" state, the same two messages still appear in the list, and the client downloads them again. This is the main weakness of download-and-keep mode; real clients record message UIDLs to avoid re-downloading old mail.

### Question. Zoom

**(a)** Zoom uses several application-layer protocols. Three key ones are:

- **SIP (Session Initiation Protocol):** signaling — it sets up, modifies, and tears down sessions, invites participants, and negotiates media parameters for a meeting.
- **RTP (Real-time Transport Protocol):** it carries the actual real-time audio and video streams, packetizing the media and transporting it (normally over UDP).
- **RTCP (RTP Control Protocol):** it works alongside RTP and provides quality feedback and statistics (packet loss, jitter, round-trip time), which senders use to adapt the transmission.

In addition, Zoom's web client uses standard web protocols such as HTTPS and WebSocket for login, meeting control, and chat.

**(b)** Zoom is primarily based on the **client-server** architecture: all participants connect to Zoom's geographically distributed cloud servers, which relay the media streams between them. This design is chosen because:

- It easily handles NAT and firewall traversal — each client only needs to reach Zoom's servers, not every other participant.
- It scales to large meetings: a full-mesh P2P design would require on the order of $n^2$ connections, which is infeasible for hundreds of participants.
- It enables centralized features such as recording, telephone dial-in, moderation, and quality monitoring.

P2P direct connections are used only as a fallback in limited scenarios; the primary architecture is client-server.

**(c)** Zoom primarily uses **UDP** for the real-time audio and video (RTP over UDP), while **TCP** (TLS/HTTPS) is used for signaling, authentication, chat, and other control traffic. The reason is that real-time media is extremely delay-sensitive: TCP's retransmissions, in-order delivery, and congestion control cause head-of-line blocking and delay spikes. It is better to drop a late packet than to delay the whole stream, so Zoom uses UDP and compensates for loss with application-level techniques such as forward error correction.

**(d)** No. A student's computer does not need to obtain the IP address of the lecturer's computer. Both the student and the lecturer are clients of Zoom's infrastructure, so the student's computer only needs the IP address of the appropriate Zoom server, which it obtains through DNS when joining the meeting. The media is relayed through the server (student ↔ Zoom server ↔ lecturer), so the lecturer's IP address is neither needed nor revealed. In a P2P architecture, by contrast, each peer would need the other's IP address.
