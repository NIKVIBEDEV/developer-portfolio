"use strict";
const el=id=>document.getElementById(id);
const money=n=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR"}).format(n/100);
let catalog=[],cart={},requestKey=null,busy=false;
function node(tag,text){const item=document.createElement(tag);item.textContent=text;return item}
function button(text,action,disabled=false){const b=node("button",text);b.disabled=disabled;b.addEventListener("click",action);return b}
function render(){
 const q=el("search").value.toLowerCase();
 el("products").replaceChildren();
 for(const p of catalog.filter(p=>(p.name+" "+p.category).toLowerCase().includes(q))){
  const card=node("article","");card.append(node("small",p.category),node("h2",p.name),node("p",money(p.price)),node("p",p.stock+" available"),button("Add to cart",()=>{cart[p.id]=(cart[p.id]||0)+1;requestKey=null;render()},busy||(cart[p.id]||0)>=p.stock));el("products").append(card);
 }
 el("cart").replaceChildren();let total=0;
 for(const [id,qty] of Object.entries(cart)){const p=catalog.find(p=>p.id===id);if(!p)continue;total+=p.price*qty;const line=node("div","");line.className="line";line.append(node("span",p.name+" × "+qty),button("Remove one",()=>{if(--cart[id]===0)delete cart[id];requestKey=null;render()},busy));el("cart").append(line)}
 el("total").textContent="Total: "+money(total);
 el("checkout").disabled=busy||Object.keys(cart).length===0;
}
async function load(){const r=await fetch("/api/catalog");if(!r.ok)throw Error("Catalog unavailable");catalog=await r.json();render()}
el("search").addEventListener("input",render);
el("checkout").addEventListener("click",async()=>{
 if(busy)return;busy=true;requestKey=requestKey||crypto.randomUUID();render();
 try{const r=await fetch("/api/checkout",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({items:cart,key:requestKey})});const data=await r.json();if(!r.ok)throw Error(data.error||"Order rejected");cart={};requestKey=null;el("status").textContent="Demo order placed · "+money(data.total);await load()}catch(e){el("status").textContent=e.message}finally{busy=false;render()}
});
load().catch(e=>{el("status").textContent=e.message});
