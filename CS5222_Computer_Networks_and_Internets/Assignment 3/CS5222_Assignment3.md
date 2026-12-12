# CS5222 Assignment 3 — Chapters 6 and 7

**Course:** CS5222 Computer Networks & Internets (2026/27 Semester A)

**Name:** YU XXXX

**Student ID:** XXXX

**Date:** 19 November 2026

## Chapter 6

### The network used in P15

The question starts from Figure 5.33 and asks us to (i) replace the router between Subnets 1 and 2 by a
switch S1, and (ii) call the router between Subnets 2 and 3 R1. Figure 1 shows the resulting network,
with the subnet switches named Sw1, Sw2 and Sw3 so that they can be referred to individually.

![Figure 1. The modified Figure 5.33: S1 is a switch, R1 is the only router.](fig_ch6_topology.svg)

Three consequences of the replacement drive all three parts of P15:

1. A switch is a link-layer device. It forwards a frame according to the destination MAC address, it
   learns the source MAC address of every frame it receives, and it does **not** separate broadcast
   domains. Replacing the router between Subnets 1 and 2 by S1 therefore merges the two former subnets
   into **one LAN — one broadcast domain**. Sharing a single IP prefix is the configuration the question
   assumes: a switch changes neither IP addresses nor subnet masks.
2. R1 is the only router left. It is the default gateway both for the hosts on the merged LAN (A, B, C, D)
   and for the hosts in Subnet 3 (E, F). It has one interface on the merged LAN and one interface in
   Subnet 3.
3. "On-link" therefore means {A, B, C, D} for each other, and {E, F} for each other. Any A/B/C/D ↔ E/F
   pair is off-link and must be routed by R1.

| Host | IP subnet it belongs to | First-hop router |
| --- | --- | --- |
| A, B, C, D | merged Subnet 1 + Subnet 2 | R1 (interface on the merged LAN) |
| E, F | Subnet 3 | R1 (interface in Subnet 3) |

### P15. (a) E sends an IP datagram to F

**No — E will not ask router R1 to help forward the datagram.** E compares the network prefix of F's IP
address with its own prefix and subnet mask. Both hosts sit in Subnet 3, so the prefixes are identical
and F is on-link. A host sends directly to any destination on its own subnet and only uses its default
router for destinations that are off-link; therefore E does not hand the datagram to R1. Instead E
resolves F's MAC address (an ARP query, unless the address is already in E's ARP cache) and puts the
frame straight on the Subnet 3 link. Once Sw3 has learned F's MAC address, it forwards the frame only out
of the port that leads to F; in any case R1 does not process the frame, because its destination MAC
address is F's, not R1's.

The Ethernet frame that E sends on the Subnet 3 link contains:

| Field | Value |
| --- | --- |
| Source IP address | E's IP address |
| Destination IP address | F's IP address |
| Source MAC address | E's MAC address |
| Destination MAC address | F's MAC address |

### P15. (b) E sends an IP datagram to B, and E's ARP cache has no entry for B

**No — E will not perform an ARP query for B.** B belongs to the merged Subnet 1 + Subnet 2 prefix, which
differs from E's Subnet 3 prefix, so B is off-link: E's next hop is R1, and the only MAC address E needs
is that of R1's interface in Subnet 3. Asking for B's MAC address would be useless anyway, because an ARP
broadcast never crosses R1 into the merged LAN. E knows the gateway's IP address (it is E's default
gateway, supplied by DHCP or by static configuration); if that address is not already cached, E
broadcasts an ARP request for the *gateway's* IP address, not for B's.

In the Ethernet frame that E sends and that is delivered to R1:

| Field | Value |
| --- | --- |
| Source IP address | E's IP address |
| Destination IP address | B's IP address (the IP destination does not change end to end) |
| Source MAC address | E's MAC address |
| Destination MAC address | The MAC address of R1's interface in Subnet 3 |

R1 then removes the Ethernet frame, looks up B's prefix in its forwarding table, and sends the datagram out
of its merged-LAN interface in a **new** frame whose source MAC is R1's merged-LAN interface and whose
destination MAC is B's (obtained by ARP on the merged LAN if necessary). The IP source and destination
addresses remain E and B throughout.

### P15. (c) A sends an IP datagram to B; neither ARP cache has the other's MAC; S1 knows only B and R1

A broadcasts an ARP request: the Ethernet destination MAC is "ff:ff:ff:ff:ff:ff" (broadcast), and inside
the ARP message the target protocol address — the IP address being resolved — is B's IP address. The ARP
sender fields carry A's own IP address and MAC address; an ARP request travels directly in an Ethernet
frame, with no IP header. The events are then:

1. **Sw1 (the switch in former Subnet 1)** floods the broadcast out of every port except the port on which
   the request arrived, so B and S1 both receive it.
2. **S1** looks up the destination MAC "ff:ff:ff:ff:ff:ff". A broadcast must be flooded, so S1 sends the
   frame out of all of its other ports — towards Sw2 — and it learns from the request that A is reachable
   through the port that faces former Subnet 1. This is how A gets added to S1's forwarding table, which
   until then held only B and R1.
3. **Sw2** floods the request to C, D and R1.
4. **Router R1 receives the ARP request** on its merged-LAN interface, but it does **not** forward it to
   Subnet 3. An ARP request is a link-layer broadcast inside a single IP subnet; a router does not relay
   link-layer broadcasts from one subnet to another (no proxy ARP is configured here). The hosts in
   Subnet 3, E and F, therefore never see the request. R1 may, however, record A's IP-to-MAC binding in its
   own ARP cache.
5. **B recognises its own IP address** in the target protocol address field, stores A's IP-to-MAC binding
   from the sender fields, and answers with a **unicast** ARP response addressed to A's MAC address.
6. **B does not send an ARP query for A.** A's MAC address was delivered inside A's own request, which is
   precisely why an ARP request carries the sender's hardware address as well as the sender's IP address.
   B therefore already has the binding it needs.
7. **S1 does not receive B's ARP response.** The response is unicast and Sw1 has just learned that A is on
   the port facing A, so Sw1 forwards the frame only out of that port and the reply goes B → Sw1 → A. It
   never travels on the link between Sw1 and S1, so neither S1, nor Sw2, nor C, D or R1 sees it.

### P18. CSMA/CD on a 10 Mbps channel, propagation delay of 325 bit times

**Yes. A can finish transmitting before it detects that B has transmitted**, and it will then wrongly
conclude that its frame was sent without a collision.

The minimum-sized frame is 512 + 64 = 576 bit times (512 bits of frame plus 64 bits of preamble/header), so
A's transmission occupies the channel from t = 0 to t = 576 bit times. The propagation delay between the
two nodes is τ = 325 bit times.

| Time (bit times) | Event |
| --- | --- |
| 0 | A begins transmitting |
| 324 | Worst case: B begins transmitting, just before A's carrier reaches it, so carrier sense has not yet made B defer |
| 325 | A's first bit arrives at B |
| 576 | A finishes transmitting |
| 649 | B's first bit arrives back at A (324 + 325) |

Because 649 > 576, A stops transmitting 73 bit times before the collision signal reaches it. A never sees
B's transmission while it is still sending, so its collision-detection hardware reports a successful
transmission and A does not retransmit; the frame is lost without anyone noticing.

Let tB be the bit time at which B starts. A collision is detected only if B's first bit arrives before A
finishes, i.e. tB + 325 < 576, or tB < 251 bit times. B may start at any time up to t = 324 (the last
moment before it senses A's carrier), so every start in the interval 251 ≤ tB ≤ 324 escapes detection.
This is exactly why Ethernet requires the frame transmission time to be at least one round-trip time,
2τ: here 2τ = 650 bit times, which is larger than the 576-bit minimum frame, so this particular network
violates the rule (τ = 325 > 256 bit times, the value assumed by the 512-bit minimum frame) and such
collisions can go undetected.

### P31. All protocol steps from power-on to downloading a Web page

The PC starts with only its burned-in MAC address: no IP address, no subnet mask, no gateway, no DNS
server, and no cached mappings. The sequence is as follows.

1. **DHCP DISCOVER (finding an IP address).** The PC builds a DHCP DISCOVER message, encapsulates it in UDP
   (source port 68, destination port 67), then in an IP datagram with source address 0.0.0.0 and
   destination address 255.255.255.255, and finally in an Ethernet frame with destination MAC
   "ff:ff:ff:ff:ff:ff". Because it has no IP address yet, it must broadcast.
2. **DHCP OFFER.** A DHCP server on the LAN (very often the gateway router itself) answers with an offered
   IP address together with its lease time, the **subnet mask**, the IP address of the **default gateway**
   (the first-hop router), and the IP address(es) of the **local DNS server**.
3. **DHCP REQUEST and DHCP ACK.** The PC requests the offered configuration and the server acknowledges it,
   which commits the lease.
4. **ARP for the gateway (this is how the gateway's MAC address is obtained).** The PC now knows the
   gateway's *IP* address but needs its *MAC* address to build Ethernet frames. It broadcasts an ARP
   request ("who has <gateway IP>? tell <my IP>"); the gateway replies with its MAC address, which the PC
   caches. (The gateway's IP address came from DHCP; its MAC address comes from ARP.)
5. **DNS (this is how the Web server's IP address is obtained).** The browser needs the IP address of the
   Web server's host name. The PC sends a UDP DNS query for an A record to the local DNS server's IP
   address, destination port 53. If that server is off-link, the IP destination is the DNS server while the
   Ethernet destination is the gateway's MAC address, so the query is routed by the gateway. The local DNS
   server resolves the name (recursively, or iteratively with the root, top-level and authoritative
   servers) and returns the server's IP address.
6. **TCP connection setup.** The PC opens a TCP connection to the Web server: SYN, then SYN/ACK from the
   server, then ACK. The IP destination is now the Web server's IP address; the Ethernet destination is
   again the gateway's MAC address, because the server is off-link. The gateway forwards each datagram hop
   by hop, re-encapsulating it in a new link-layer frame at every hop.
7. **HTTP request and response.** The PC sends "GET /index.html HTTP/1.1" (plus headers) in a TCP segment;
   the server returns the response, e.g. "200 OK" with the HTML. The browser parses the page and issues
   further requests for the embedded objects, either on the same persistent connection or on new TCP
   connections.
8. **Connection release.** When the transfer is done, TCP closes the connection with FIN/ACK exchanges in
   both directions (or the connection is kept alive for reuse).

At every step the data is encapsulated downwards — HTTP message → TCP segment → IP datagram → Ethernet
frame — and decapsulated and re-encapsulated at each router.

| What the PC needs | How it is obtained |
| --- | --- |
| Its own IP address, subnet mask, the **gateway's IP** and the DNS server's IP | DHCP (steps 1–3) |
| MAC address of the gateway router | ARP request/reply (step 4) |
| IP address of the Web server | DNS query to the local DNS server (step 5) |
| MAC address of the Web server | Never needed: the server is off-link, so every frame is addressed to the gateway's MAC (step 6) |

## Chapter 7

### P8. Four wireless nodes on one frequency

A, B, C and D form the chain of Figure 2. The radio coverage is A → {B}, B → {A, C}, C → {B, D} and
D → {C}; all four nodes share one frequency, and in each slot a node may do exactly one of three things:
send a message, receive a message, or stay silent. Two simultaneous transmissions that reach the same node
collide and both are lost. One message takes exactly one slot, so all rates below are measured in
*messages per slot*.

![Figure 2. Four wireless nodes in a chain, with the radio coverage of each node.](fig_ch7_wireless.svg)

### P8. (a) Maximum rate from C to A, no other traffic

**Answer: 1/2 message per slot (one message every two slots).**

A message from C to A must be relayed by B, and B cannot receive C's message and transmit to A in the same
slot, because a node performs only one of send/receive/silent per slot.

| Slot | Transmission | Received by | Why it is collision-free |
| --- | --- | --- | --- |
| 1 | C → B | B | C's range is {B, D}; D is silent, so B hears only C |
| 2 | B → A | A | B's range is {A, C}; C is silent, so A hears only B |
| 3 | C → B (next message) | B | as slot 1 |
| 4 | B → A (next message) | A | as slot 2 |

Pipelining does not help: if C transmitted the next message while B was forwarding the previous one, B
would have to receive and transmit at the same time, which it cannot do. The bottleneck is the relay at B,
which needs two exclusive slots per message, so the rate is 1/2 message per slot.

### P8. (b) Maximum combined rate for A → B and D → C

**Answer: 2 messages per slot (1 message per slot in each direction).**

| Slot | Transmissions | Received by | Why it is collision-free |
| --- | --- | --- | --- |
| Every slot | A → B, D → C | B, C | A's range is {B}, D's is {C}: disjoint receivers, neither is transmitting |

Both flows are one hop long and do not interfere, so neither has to wait for the other. Each flow achieves
1 message per slot and the combined rate is 2 messages per slot.

### P8. (c) Maximum combined rate for A → B and C → D

**Answer: 1 message per slot in total (1/2 message per slot per flow).**

A and C cannot both succeed in the same slot. If both transmit, B lies in the range of both and hears two
simultaneous transmissions, so **A's message is destroyed at B**. C's message is not affected: D is outside
A's range and hears only C. At most one of the two flows can complete in any slot, so the combined rate is
at most 1, and alternating the two flows achieves exactly 1 (1/2 each).

| Slot | Transmission | Received by | Why it is collision-free |
| --- | --- | --- | --- |
| 1 | A → B | B | C and D are silent, so B hears only A |
| 2 | C → D | D | A and B are silent, so D hears only C |
| 3 | A → B (next message) | B | as slot 1 |
| 4 | C → D (next message) | D | as slot 2 |

Only one of the two messages can be delivered in any slot — a concurrent transmission by A destroys only A's
own message — so the combined rate is 1 message per slot.

### P8. (d) The same three questions with wired links

With wired links every link is a separate point-to-point, full-duplex link, so there is no shared medium
and no collision domain: two transmissions never destroy each other, and a node can transmit on one link
while receiving on another at the same time.

**(i) C to A: 1 message per slot.** The path is C → B → A. B can receive the next message from C while it
transmits the current message to A, because the two links are independent and full duplex. The first
message needs two slots, but after that the pipeline delivers one message per slot:

| Slot | On link C–B | On link B–A |
| --- | --- | --- |
| 1 | message 1 | idle |
| 2 | message 2 | message 1 |
| 3 | message 3 | message 2 |

**(ii) A → B and D → C: 2 messages per slot.** Both flows are one hop long and use different links
(A–B and D–C), so each runs at 1 message per slot; combined, 2 messages per slot.

**(iii) A → B and C → D: 2 messages per slot.** Again both flows are one hop long and use different links
(A–B and C–D). There is no shared medium and hence no interference, so each flow runs at 1 message per
slot; combined, 2 messages per slot.

### P8. (e) The wireless scenario with one-slot ACKs

Now every data message must be acknowledged, and an ACK also occupies one slot, so each node has more work
to do and the achievable rates drop.

**(i) C to A: 1 message per 4 slots (1/4 message per slot).** B is the bottleneck. Per message it must
perform four actions, and it can do only one per slot:

| Slot | Transmission | Purpose |
| --- | --- | --- |
| 1 | C → B | data forwarded towards A |
| 2 | B → A | data delivered to A |
| 3 | A → B | ACK of the data |
| 4 | B → C | ACK forwarded back to C |

**(ii) A → B and D → C: 2 messages per 3 slots.** One cycle carries one message in each direction:

| Slot | Transmissions | Purpose |
| --- | --- | --- |
| 1 | A → B and D → C | both data messages travel simultaneously (their ranges are {B} and {C}) |
| 2 | B → A | ACK for A's message |
| 3 | C → D | ACK for D's message |

The two data messages can share a slot, but the two ACKs cannot: B and C are within range of each other, and
under this problem's slot model a node that can hear an ongoing transmission stays silent. Two messages are
therefore delivered every three slots, i.e. 2/3 message per slot.

**(iii) A → B and C → D: 2 messages per 3 slots.** The two data messages cannot share a slot, because B
hears both A and C and the messages would collide. An ACK can, however, share a slot with the other flow's
data message:

| Slot | Transmissions | Purpose |
| --- | --- | --- |
| 1 | C → D | C's data message (A is silent) |
| 2 | D → C and A → B | C's ACK, and A's data message (D is heard only by C, A only by B) |
| 3 | B → A | ACK for A's message |

Two messages are delivered every three slots, i.e. 2/3 message per slot. The step from slot 2 to slot 3
follows the same convention as (ii): B's ACK for A cannot go out in the slot in which C sends the next data
message.
