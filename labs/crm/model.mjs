// Synthetic CRM reference, browser-local only.
export const STAGES = ["New", "Qualified", "Proposal", "Won", "Lost"];
export function addLead(leads, input, id) {
  const name = String(input.name ?? "").trim(), company = String(input.company ?? "").trim();
  const amount = Number(input.amount);
  if (!name || name.length > 80 || !company || company.length > 100 || !Number.isSafeInteger(amount) || amount < 0 || amount > 100000000 || !id || leads.some(x=>x.id===id)) throw Error("Invalid lead");
  return [...leads, {id,name,company,amount,stage:"New"}];
}
export function moveLead(leads,id,stage) {
  if (!STAGES.includes(stage) || !leads.some(x=>x.id===id)) throw Error("Invalid stage or lead");
  return leads.map(x=>x.id===id?{...x,stage}:x);
}
export function metrics(leads) {
  return {count:leads.length, pipeline:leads.filter(x=>!["Won","Lost"].includes(x.stage)).reduce((s,x)=>s+x.amount,0), won:leads.filter(x=>x.stage==="Won").reduce((s,x)=>s+x.amount,0)};
}
