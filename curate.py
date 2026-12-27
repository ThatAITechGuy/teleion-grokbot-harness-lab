from pathlib import Path
import json,hashlib,collections
def load(f):return json.load(open(f))
def write(f,x):Path(f).write_text(json.dumps(x,indent=2,ensure_ascii=False))
def add(title,text,src,verify,mutation,metric,**rest):
 cards.append(dict(title=title,text=text,source=src,verify=verify,mutation=mutation,metric=metric,**rest))
cards=[]
src='components/report.json'
cmd='Run python3 components/kit_audit.py --verify against the two original databases and archived packages.'
a=load(src)
add('Count independent fixtures before claiming kit diversity',f"The {a['kits']:,} kits contain {a['runtimes']} byte-distinct runtime and {a['input_sets']} distinct input fixtures. Each operation repeats the same valid input, invalid input and expected output across its kits.",src,cmd,'Hold the runtime fixed. Replace each repeated input with one new near-boundary example per source family.','Unique inputs per operation and new failures per 100 new examples.')
add('Separate direct evidence from related use cases','A minimum relevance score of 0.34 retains 1,244 kits, including 33 labeled direct. At 0.46 all 33 direct kits remain and the 1,211 adjacent cases drop out. These labels come from the original scoring process.',src,cmd,'Compare 0.34, 0.45 and 0.46 against blinded human decisions from a stratified sample.','Direct matches retained and reviewer time per useful recommendation.')
add('A one-point threshold increase drops 19 direct examples','At 0.82 there are 33 kits. At 0.83 there are 14. The scores are concentrated in a few bins, so small changes can remove entire groups.',src,cmd,'Hold out source families and compare a rank quota per operation with a global threshold.','Fraction of operations represented, with direct labels reported separately.')
add('Do not split one job across train and evaluation','The kits bind to 1,946 source IDs. There are 93 more kit bindings than source IDs, so a random split by kit can put related contexts on both sides.',src,cmd,'Partition by source ID before sampling. Then group by normalized template and check again.','Source and template overlap across splits.')
tests={
'canonicalize_url':('Keep meaningful URL parameters','Vary a tracking parameter and an order-defining parameter separately. Preserve case in paths.','False merges and redundant pages'),
'dedupe_records':('Separate duplicate deliveries from legitimate revisions','Change just the revision or the tenant, then replay the same payload under a different transport ID.','Lost revisions and duplicate deliveries'),
'diff_documents':('Separate formatting changes from changed obligations','Compare a whitespace-only rewrite against a single revised quantity or negated clause.','False change alerts and missed material differences'),
'project_json_fields':('Distinguish an absent field from false and zero','Cross three field states with nested and flat input. Reject duplicate JSON names before projection.','Cases preserving the intended type and presence'),
'route_support_ticket':('Separate a quoted request from a new instruction','Replay matched pairs with an old instruction quoted in a new message and measure abstention on conflict.','Wrong queues and inappropriate automatic actions'),
'summarize_http_samples':('Do not let a median conceal outages','Keep request count constant while clustering timeouts at the busiest minute. Count missing timings explicitly.','Failure rate by minute and latency among completed calls'),
'validate_feed_records':('Protect the feed cursor against a partly invalid batch','Place a malformed row at the beginning, middle and end. Restart from the saved checkpoint.','Missing valid records, duplicate rows and rejected rows'),
'verify_claim_links':('Check whether the source actually supports a number','Keep the source URL constant while changing the quoted period, quantity and unit one at a time.','Unsupported claims accepted per changed field')}
for op,r in a['operations'].items():
 t,m,k=tests[op];add(t,f"{op} has {r['kits']} kits, {r['source']} source IDs and {r['tier'].get('direct_task_evidence',0)} directly supported matches in the historical overlay. Its {r['fixture']} input fixture cannot establish performance on this proposed variation.",src,cmd,m,k)
write('components/cards.json',cards)
cards=[];src='evidence/fork.json'
cmd='Run python3 -I experiments/swarm/evidence_replay.py and compare the saved panel with the six-wide run.'
add('A passing sample can omit an entire hazard','With six rotations and 17 single-control omissions per rotation, the default width of four missed 34 of 102 omissions. All six starting regimes caught every omission in this synthetic test.',src,cmd,'Sweep the starting width from two through six. Rotate the same hazards, keeping the candidate fixed.','Missed single-control omissions out of 102.')
add('Compare candidates on identical paths','At depth two the original simulator expands failed roots only. The number of paths therefore depends on the candidate. The fixed panel uses six single hazards and 30 ordered pairs for every candidate.',src,cmd,'Increase depth to three. Separate the additional cost from changes in detection.','Paths tested per candidate and missed control omissions.')
add('Choose a smaller fix when the target is basic coverage','On this grid, a start width of six and depth one is sufficient to find every missing required control. Compound paths use the union of those controls. The harness cannot infer actual interactions between failures.', 'evidence/all-six.json',cmd,'Create an order-sensitive fixture where two individually safe operations interact. Compare pass rates by order.','Failures detected only in the combined sequence.')
a=load(src)
for x in a['pairs']:
 if x['upstream']==x['expected']:continue
 k=x['case']
 add('Evidence identity · '+k,f"On the synthetic pair “{k}”, the upstream rule returned {x['upstream']}. The experimental rule returned {x['variant']}, matching the expected label. This is an in-sample regression example.",src,cmd+' Inspect the pair with that label.', 'Apply this change to a new measurement before editing the rule again. Change only '+json.dumps(x['change'],ensure_ascii=False)+'.','False merges, false splits and invalid inputs passed through.',fixture=x)
write('experiments/cards.json',cards)
cards=[]
def gh(i,t,b,v,m,k):
 g=load('evidence/github%d.json'%i)
 add(t,b,'evidence/github%d.json'%i,v,m,k,url=g['display_url'],blob=g['sha'])
gh(0,'Distinguish contradictory claims from judgments about people','The claim auditor separates evidence consistency from judgments about speaker intent. A contradiction report can stay attached to the records it compares.','Check the repository scope and the fields it excludes.','Change a source date while holding the claim fixed. Verify that the output names the evidence gap without making personal inferences.','Unsupported personal inferences and missed conflicts.')
gh(0,'Trace repeated claims to their common origin','The auditor describes source lineage collapse and quote verification. A chain of reposts can look like agreement from independent sources.','Compare underlying source IDs, quoted offsets and claim text.','Add ten mirrors of one source, then one genuinely independent record.','Evidence count after lineage grouping.')
gh(1,'Keep competing judgments on the same example','The evidence kit illustrates how one response can satisfy one review criterion and fail another. Aggregate pass rates cannot show the overlap.','Join both decisions using the original response ID.','Drop a single judgment and confirm the incomplete row remains visible.','Paired rows, disagreements and missing judgments.')
gh(1,'Preserve failed calls in benchmark denominators','The evaluation kit emphasizes tracing each number to original evidence and keeping failures.','Recompute the report from per-request records.','Change a successful run to a timeout and compare completed-only versus all-request figures.','Fraction of all requests completed successfully.')
for title,trigger,mut,metric in [
 ('Collapse repeated alerts without erasing separate outages','alert fingerprint dedupe','Use the same alert for two tenants, then repeat it ten times for one tenant.','Distinct incidents and suppressed repeats'),
 ('Keep a record when traces are sampled','trace sampling policy receipt','Reduce sampling during a burst and verify the missing interval stays visible.','Recorded sampling coverage by interval'),
 ('Check queue age before scaling on count','queue backlog scaling decision','Hold queue depth fixed and shift the oldest job beyond its deadline.','Missed deadlines and worker cost'),
 ('Make a synthetic probe produce evidence','synthetic probe receipt','Keep an old success receipt after a scheduled probe fails to run.','Stale successes incorrectly accepted'),
 ('Isolate telemetry schema drift','telemetry schema drift check','Change milliseconds to seconds while retaining the field name.','Detected unit shifts and false outage alarms'),
 ('Dry-run a response before applying it','runbook execution dry run','Remove an input to one step and inspect the planned actions after the failure.','Subsequent actions wrongly authorized')]:
 gh(2,title,'The public operations catalog lists “'+trigger+'” as a reusable pattern. This card supplies a proposed test for that pattern.','Locate the catalog entry and define one known-good control.',mut,metric)
gh(3,'Separate local packet preparation from review','The experimental ad-claims harness specifies normalization and redaction before retrieval, and requires supporting evidence for high-severity findings.','Inspect input and output verification sections.','Use fictional placeholders and an uncited high-severity claim. Confirm the packet is held.','Unredacted fields leaving preparation and uncited findings accepted.')
gh(4,'Prevent a weighted score from compensating for missing evidence','The review rubric gives grounding 30% and the other dimensions a combined 70%. At a hypothetical 70% acceptance threshold, three perfect dimensions can mask zero grounding.','Compute 0.25 + 0.20 + 0.25 with grounding set to zero.','Compare an explicit minimum on evidence with a weighted score alone.','Uncited reviews admitted at a fixed score threshold.')
gh(5,'Retain the difference between a missing fact and a failed claim','The retrieval policy calls for a named evidence gap when a required component is absent.','Locate the missing-component and unverified-determination rules.','Remove the reference that supports the stated date. Require a request for verification instead of an unconditional determination.','Missing evidence correctly identified by field.')
gh(5,'Two passages can still have one source','The review policy asks for two passages on some control findings. That establishes a passage count, with no guarantee of independent evidence.','Inspect the operational-control rule and the source IDs on retrieved passages.','Return two passages from the same record and compare a distinct-source rule.','Distinct sources per finding.')
write('evidence/cards.json',cards)
