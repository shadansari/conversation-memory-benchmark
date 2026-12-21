#import "reading.typ": *
= How to check the study

*Design.* We wrote 48 synthetic situations on 12 topics. Inspired by earlier work on small changes to test questions #citework("contrast"), we built five separate message logs per situation. Either the second person agreed or disagreed, the original person corrected the report, or one of the two people described a different day.

*Timing.* In the main test the incidents took place on August 4 or 11. Messages arrived on August 15 and 17. After receiving both messages we asked about the first incident twice, using reports received through August 16 or through August 18. The main test uses the later deadline. All participants could see both messages.

*Software.* We used Graphiti 1.0.1 with Qwen3.5-9B and Ministral 3 8B Instruct. The models ran locally. A program checked short answers and citations against a key that the AIs could not see. We saved the questions, search results, answers and failures. On page 4 we also tested 16 new situations, each with four versions and two questions per version.

*Limits.* The counts describe the systems and stories we tested. A note can repeat a word without supporting the answer. Independent readers have yet to check the meanings. The study measures access to evidence with permissions held fixed. It cannot establish whether a system protects private conversations.

*Research status.* We fixed the main test in local version control before collecting the results. There was no public preregistration. An AI assistant helped design the tests, generate fictional examples, write code, analyze results and prepare this draft. Human review and authorship are pending.

== References
#block[
  #set text(size:10.25pt)
  #set par(leading:3.5pt,spacing:4.5pt)
  #for (i,k) in papers.enumerate() {
    let w = works.at(k)
    let names = if w.authors.len() > 2 {w.authors.first() + " et al."} else {w.authors.join(" and ")}
    grid(columns:(20pt,1fr),text(fill:ocean,weight:"bold",str(i+1)+"."),
         [#names (#w.year). #link(w.url)[#w.title.]])
    v(4pt)
  }
]
