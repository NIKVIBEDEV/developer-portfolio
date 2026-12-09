import {STAGES,addLead,moveLead,metrics} from "./model.mjs";
const el=id=>document.getElementById(id),money=n=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:0}).format(n);
const make=(tag,text="")=>{const node=document.createElement(tag);node.textContent=text;return node};
let leads=[{id:"a",name:"Demo contact A",company:"Example studio",amount:25000,stage:"Qualified"},{id:"b",name:"Demo contact B",company:"Sample retail",amount:18000,stage:"Proposal"}];
for(const stage of STAGES){const o=make("option",stage);o.value=stage;el("filter").append(o)}
function render(){
 const m=metrics(leads);el("metrics").replaceChildren();
 for(const [k,v] of [["Leads",m.count],["Open pipeline",money(m.pipeline)],["Won value",money(m.won)]]){const c=make("article");c.append(make("small",k),make("h2",String(v)));el("metrics").append(c)}
 el("leads").replaceChildren();for(const l of leads.filter(x=>!el("filter").value||x.stage===el("filter").value)){
  const card=make("article"),info=make("div"),select=make("select");info.append(make("h3",l.name),make("p",l.company+" · "+money(l.amount)));select.setAttribute("aria-label","Stage for "+l.name);
  for(const stage of STAGES){const o=make("option",stage);o.value=stage;select.append(o)}select.value=l.stage;select.addEventListener("change",()=>{leads=moveLead(leads,l.id,select.value);render()});card.append(info,select);el("leads").append(card);
 }
}
el("filter").addEventListener("change",render);
el("form").addEventListener("submit",e=>{e.preventDefault();try{leads=addLead(leads,{name:el("name").value,company:el("company").value,amount:el("amount").value},crypto.randomUUID());el("form").reset();el("status").textContent="Synthetic lead added";render()}catch(e){el("status").textContent=e.message}});
render();
