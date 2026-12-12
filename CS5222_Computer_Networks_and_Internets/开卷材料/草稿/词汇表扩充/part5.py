# -*- coding: utf-8 -*-
ENTRIES = []
def add(rows): ENTRIES.extend(rows)
add([
["undesirable","adj.","不良的，有害的","题面：state one undesirable effect 说出一个不良后果","题干"],
["definitively","adv.","确定地","least-cost path is definitively known 已确定","题干"],
["subset","n.","子集","N' is a subset of nodes 节点子集","术语"],
["notation","n.","记号，符号表示","The notations are: 记号说明如下","题干"],
["as a function of","prep.","作为…的函数","plot cwnd as a function of time 画 cwnd 随时间变化","短语"],
["for each of","prep.","对每一个","for each of the four interfaces 对四个接口逐一","短语"],
["in the worst case","adv.","在最坏情况下","题面给最坏情形时必须按它算","短语"],
["on the order of","prep.","数量级为","on the order of milliseconds 毫秒量级","短语"],
["up to","prep.","最多；直到","up to 1500 bytes 最多 1500 字节","短语"],
["at the expense of","prep.","以…为代价","at the expense of throughput 牺牲吞吐","短语"],
["in favor of","prep."," instead of；支持","choose A in favor of B 选 A 不选 B","短语"],
["so as to","conj.","以便","so as to avoid collisions 以避免冲突","短语"],
["authoritative","adj.","权威的","authoritative DNS server 权威域名服务器","术语"],
["iterative query","n.","迭代查询","被问者只给下一站，不代查到底","术语"],
["root server","n.","根服务器","DNS 层级最顶端","术语"],
["triple duplicate ACK","n.","三个重复确认","触发快速重传的信号","术语"],
["switch table","n.","交换机表","MAC 地址→端口","术语"],
["home network","n.","归属网络","移动主机的注册网络","术语"],
["notational","adj.","记号的","notational convention 记号约定","题干"],
["aforementioned","adj.","上述的","the aforementioned node 上述节点","题干"],
["hereafter","adv.","下文，此后","hereafter called 下文称为","题干"],
["therein","adv.","在其中","the values therein 其中的值","题干"],
["conversely","adv.","反之","conversely, if… 反之，若…","题干"],
["per hop","adv.","每一跳","delay per hop 每跳时延","短语"],
["goodput","n.","有效吞吐","扣除重传后的应用层吞吐","术语"],
]);
print(len(ENTRIES))
