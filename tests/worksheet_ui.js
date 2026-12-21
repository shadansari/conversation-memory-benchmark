// Optional smoke test for the generated HTML. Execute with Node from the project root.
// Simulates reviewer actions in memory. No browser, saved ratings or network access.
function exerciseWorksheet(page) {
  const check=(test,why)=>{if(!test)throw Error(why)};
  const data=page.split('id="dataset">')[1].split("</script>")[0];
  const doc=JSON.parse(data);
  const code=page.split("<script>\n")[1].split("</script>")[0];
  const nodes={};
  for(const [,name] of page.matchAll(/\bid="([A-Za-z]+)"/g))
    nodes[name]={focus(){},textContent:"",innerHTML:""};
  nodes.dataset.textContent=data;
  const document={getElementById(id){return nodes[id]}};
  const state=Function("document","window",code+
    "\nreturn {go,csv,parseCSV,get rows(){return ratings}}")(document,{addEventListener(){}});
  const labels={key:["required_source","wording"],evidence:["meaning","first_source"],reply:["meaning_grade","source_grade"],
    messages:["required_source","wording"],support:["meaning","first_source"]};
  const [a,b]=labels[doc.task];
  const delayed=doc.task!=="key"&&doc.task!=="messages";
  const choose=(id,key,n)=>nodes[id].onchange({target:{name:key,value:doc.labels[key][n]}});
  for(let i=0;i<doc.rows.length;i++){
    state.go(i);
    check(nodes.first.innerHTML.includes('name="'+a+'"'),"Wrong first question");
    if(doc.task==="messages")check(nodes.context.innerHTML.includes("M8")&&
      nodes.context.innerHTML.split('class="source"').length===9,"Missing report");
    if(doc.task==="support")check(nodes.context.innerHTML.includes("Reference message")&&
      nodes.context.innerHTML.includes("Question")&&nodes.context.innerHTML.split('class="line"').length===6,
      "Wrong question or evidence list");
    if(delayed){
      check(!nodes.second.innerHTML&&nodes.reveal.disabled,"Links should be withheld");
      check(!nodes.context.innerHTML.includes('class="link"'),"Premature links");
      if(doc.task==="reply")check(nodes.context.innerHTML.includes("Response ·")&&
        !nodes.context.innerHTML.includes("Citations ·"),"Wrong reply presentation");
      nodes.reveal.onclick();
      check(!nodes.second.innerHTML,"Premature second question");
      choose("second",b,0);
      check(!state.rows[i][b],"Recorded hidden choice");
    }
    choose("first",a,0);
    if(delayed){
      check(!nodes.reveal.disabled&&!nodes.reveal.hidden,"Reveal disabled");
      nodes.reveal.onclick();
      check(nodes.reveal.hidden&&nodes.first.innerHTML.includes("disabled"),"Unsealed choice");
      if(doc.task==="reply")check(nodes.context.innerHTML.includes("Citations ·"),"Citations missing");
      choose("first",a,1);
      check(state.rows[i][a]===doc.labels[a][0],"Overwrote choice");
    }
    check(nodes.second.innerHTML.includes('name="'+b+'"'),"Wrong second question");
    choose("second",b,0);
    check(!nodes.advance.disabled,"Completed item not recognized");
  }
  check(nodes.unfinished.disabled,"Incomplete ratings");
  const saved=state.csv(state.rows);
  const restored=state.parseCSV(saved);
  check(restored.length===doc.rows.length&&restored.every((v,i)=>v.item===doc.rows[i].item&&
    v[a]===doc.labels[a][0]&&v[b]===doc.labels[b][0]),"CSV round trip failed");
  let rejected=false;
  try{state.parseCSV(saved.replace(doc.rows[0].item,"different-id"))}catch(e){rejected=true}
  check(rejected,"Accepted modified assignment");
  nodes.clear.onclick();
  check(!nodes.unfinished.disabled&&nodes.advance.disabled,"Could not clear a rating");
  return [doc.task,doc.reviewer,doc.rows.length,a,b];
}

if(typeof require==="function"&&typeof module!=="undefined"&&require.main===module){
  const fs=require("node:fs");
  const folder=process.argv[2]||"rating";
  for(const stem of ["questions","evidence","replies","messages","support"]) for(const reviewer of ["a","b"]){
    const name=stem+"-"+reviewer+".html";
    console.log(exerciseWorksheet(fs.readFileSync(folder+"/"+name,"utf8")));
  }
}
