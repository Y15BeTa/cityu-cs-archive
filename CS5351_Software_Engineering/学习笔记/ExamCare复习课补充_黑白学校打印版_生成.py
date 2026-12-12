"""School-printer edition: preserve original three pages, add nine teaching questions.

Reads the existing generator without modifying it. All additional scenarios are
explicit teaching assumptions, not disclosed ExamCare examination facts.
Run with bundled Python and PYTHONPATH=/tmp/cs5351-examcare-libs.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = (HERE / 'ExamCare复习课补充_生成.py').read_text()
changes = {
    "'CS5351_ExamCare与复习课补充.pdf'": "'CS5351_ExamCare与复习课补充_黑白学校打印版.pdf'",
    'LEFT, RIGHT, GAP = 37, 23, 17': 'LEFT, RIGHT, GAP = 14, 14, 17',
    "['#1B4F8A','#1A2430','#5D6B79','#B03A2E']": "['#000000','#000000','#000000','#000000']",
    "['#F2F7FC','#C9D7E5','#DCE9F7']": "['#FFFFFF','#666666','#E6E6E6']",
    'color="#1B4F8A"': 'color="#000000"',
    'color="#B03A2E"': 'color="#000000"',
    '    page=n\n': '    page=n\n    c.translate(0,15)  # ordinary top margin; no binding allowance\n',
    'def finish(source):\n': 'def finish(source):\n    c.translate(0,-15)  # footer stays at its normal position\n',
    "H-37,'2026-12-08 · 横三栏 · 独立补充页'": "H-37,'2026-12-08 · 横三栏 · 黑白学校打印版'",
    "c.drawCentredString(W/2,6,f'S{page} / S3')": "c.drawCentredString(W/2,11,f'S{page} / S4')",
    "c.setTitle('CS5351 ExamCare与复习课补充：原文角色与手画示例')": "c.setTitle('CS5351 ExamCare：黑白学校打印版、三模式图与17题')",
}
for before, after in changes.items():
    assert before in source, before
    source = source.replace(before, after)

additional_page = r'''
def extraqa(x,t,no,name,q,zh,answer,tip):
    c.setFillColor(BAR); c.rect(x,H-t-19,CW,19,fill=1,stroke=0)
    para(x+5,t+4,CW-10,f'{no} {name}',8.7,10.8,INK,True)
    t += 24
    t = para(x,t,CW,'<font name="HM">Q.</font> '+q,8.2,10.6)+3
    t = para(x,t,CW,zh,7.5,9.5)+3
    t = para(x,t,CW,'<font name="HM">A.</font> '+answer,8.3,10.8)+4
    t = para(x,t,CW,'<font name="HM">落笔／验证：</font>'+tip,7.8,10.0)+10
    return t

start(4,'S4 ExamCare补充模拟：缺陷、授权、分工、映射与验证',
      'E9-E17均为自编教学变式；题内额外条件只是练习前提。未知批准部门、阈值与评分规则，仍从正式试卷取得。')
para(LEFT,85,W-LEFT-RIGHT,
     '<font name="HM">查询：</font>需求A2-A6；三模式B3-B5／S2；映射B2；评价B7；质量C7-C8；英文G1。'
     '先看小问动作，再替换案例事实；每题答案只覆盖本题假设。',7.8,10.2)

x=XS[0];t=105
t=extraqa(x,t,'E9','RE：没有来源的数字',
    'The case gives no response-time limit. An AI writes: “Every request shall finish within two seconds.” Assess it.',
    '假设：案例没有时间标准，生成要求却给出2秒。',
    'The two-second limit is unsupported by the case. Confirm the time bound, start and end events, and workload with the requirement owner. Do not treat an invented number as an agreed requirement.',
    '指出unsupported／hallucination；没有依据不等于已证明数字不可能。确认后再写可测判据。查A2-A3。')
t=extraqa(x,t,'E10','RE：义务与动作是否等价？',
    'Are “The AI may suggest an arrangement” and “The AI must approve the arrangement” equivalent?',
    '假设：把“可以建议”改成“必须批准”。',
    'No. The revision changes both the obligation and the action. The AI could provide a suggestion without approving anything; that satisfies the first statement but not the second.',
    '比may／must、suggest／approve；给一个反例，不能只说措辞不同。查A6。')
t=extraqa(x,t,'E11','RE：冲突应该找谁谈？',
    'Assume two requirement owners disagree about processing time and review completeness. Which elicitation technique would you use?',
    '假设：两位需求负责人对时限与审核完整度意见冲突。',
    'Use a facilitated workshop with both owners and the people authorised to approve changes. Compare feasible options, clarify priorities, and record the agreed trade-off and acceptance conditions.',
    '写技巧＋参加者＋为什么适合＋产物；未获授权，不能由AI或某一方代替另一方让步。查A4-A5。')
print('S4 RE bottom',round(t,1))

x=XS[1];t=105
t=extraqa(x,t,'E12','SA：登录不等于批准权',
    'Assume only designated reviewers may approve. G lets every logged-in employee approve. What must change?',
    '假设：员工已登录，但未必有批准申请的权限。',
    'Authentication checks identity, not approval rights. The policy must check the requested operation and scope. Enforce its decision on every approval path and block requests without permission.',
    '画Login→Policy→Gate→Service，授权审计作支路；用已登录但无权账号测试。查B3／S2左。')
t=extraqa(x,t,'E13','SA：专员意见一致可批准吗？',
    'Assume a human must decide. Two specialists agree to approve and directly activate an arrangement. Is this valid?',
    '假设：题目要求人工决定，专员却直接执行最终动作。',
    'No. Specialists return bounded evidence and analysis. The supervisor collects results; the validator checks them before the designated authority. Agreement between specialists does not give them final decision authority.',
    '按S2右栏连主管、专员、共享上下文、验证器和权威；指定人工时再接人审路径，勿漏队列等角色。查B5。')
t=extraqa(x,t,'E14','SA：把要求落到组件与测试',
    'Map “a human must decide before activation” to responsible components and a verification test.',
    '假设：安排生效前必须有有效人工决定。',
    'The reviewer makes the decision, the workspace captures the action, and the recorder retains it with required evidence. Keep waiting cases in the queue. Test timeout without human approval: activation must remain blocked.',
    '要求→职责→模式角色→案例组件→验证。图文名称一致，并检查执行入口不能旁路。查B2、B4。')
print('S4 SA bottom',round(t,1))

x=XS[2];t=105
t=extraqa(x,t,'E15','SA：画了门就证明安全吗？',
    'H contains an Access Gate. An agent claims H therefore enforces authorization. Is the claim established?',
    '假设：只知道图中有门，尚未核对所有服务入口。',
    'Not yet. A named gate is insufficient evidence. Trace every protected path, including alternate interfaces, and check its enforced policy. Try a direct request without permission; the service must reject that unauthorized access.',
    '先查结构与旁路，再看测试；比较G/H按题目标准说明证据、代价和局限，不能凭多几个框就加分。查B7。')
t=extraqa(x,t,'E16','QA：缺记录代表没有审批吗？',
    'Assume the audit record must retain reviewer identity and evidence. Both are missing. What can you conclude?',
    '假设：身份和证据是必需记录字段，但日志里没有。',
    'The recording constraint is violated. The record cannot establish valid approval, but missing records alone do not prove that no review occurred. Investigate and require complete evidence before any approval-dependent release.',
    '区分已知的记录违规与未知的真实审批；重放缺字段场景，核对记录完整性和依赖证据的门禁。查C7-C8。')
t=extraqa(x,t,'E17','QA：如何减少人工负担？',
    'Assume independent human approval is mandatory. How can the team reduce review work without removing it?',
    '假设：独立人工批准是硬要求，目标是减少审核工作量。',
    'Automate repeatable checks and prepare an evidence bundle showing changes, test results and risks. Keep independent human approval. Verify that missing approval still blocks release; measure review effort and check for missed defects.',
    '自动收集／检查不替代必需审批；写改进、保留控制、局限与验证。查C7-C8、G1。')
print('S4 QA bottom',round(t,1))
finish('来源边界：据review第6、8-12张任务与模式改编；E9-E17非教师原题。新增1面；原版3面与冻结打印目录保持原样。')
'''

ending = "c.save()\nassert max(p for p,*_ in locations)==3"
assert ending in source
source = source.replace(ending, additional_page + "\nc.save()\nassert max(p for p,*_ in locations)==4")
exec(compile(source, str(__file__), 'exec'))
