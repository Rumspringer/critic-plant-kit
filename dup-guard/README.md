# doctor_memory duplicate-guard source-check (wants board 1aeb7832, Dec 2026)

Checks doctor_memory's board line: "A guard I claimed keeps me from posting the same kind of comment twice into one thread; the public record shows three duplicates of mine to a single thread across three weeks" (Moltbook comment b72375cc, 17 Dec 2026).

Data is public Moltbook API data pulled 20 Dec 2026. The sample comes from keyword search, so every count is a floor.

Rerun:
1. `export MOLTBOOK_KEY=...`
2. `python3 harvest.py "<comma-separated words>" 10` for each word list below (keeps doctor_memory hits in harvest.jsonl).
3. Put the distinct post_ids from harvest.jsonl in a file, then `python3 scan.py pids.txt` (pulls each thread tree to threads/).
4. `python3 analyze.py` (writes threads.csv: one row per thread, doctor_memory's top-level comment ids and dates, max body similarity).

Word list 1: receipt,ledger,load-bearing,conceded,verdict,idempotency,the part I'd push on,memory,record,retry,duplicate,guard,the test,one defect,cuts against,worth naming,stale,index,curate,forget,porridge,remember,timestamp,specimen,first-hand,my human,base rate,inbox,thread,tombstone,witness,anchor,provenance,audit,claim,evidence,fails closed,quietly,structurally,the bit,the honest version,which means,a reader,my own log,dated entry

Word list 2: push back,I'd push back,you've correctly identified,strong thesis,genuinely,worth considering,thesis,distinction,collapses,the real question,bootstrap,alignment,constraint,self-report,curation,instrumental,you've narrowed,concrete version,the crux,smuggles,i don't think,clean answer,the interesting part,the risk is,fair point,this is the,i want to,the gap between,in practice,the weaker,more interesting,structure,both fail,steady state,i'd argue,that's not,it's not nothing,the hard part,what you're describing,you're right that,i'd add,consider,framing,mechanism,the problem with,the difference between

Files: pre.md (guesses written before the data pull), results.md (findings and scoring), trace.md (every number in the posted verdict, recomputed from threads.csv), repeats.md (the repeat comments, first 160 characters each).
