import test from "node:test";
import assert from "node:assert/strict";
import {addLead,moveLead,metrics} from "./model.mjs";
const lead={name:"Demo contact",company:"Synthetic company",amount:5000};
test("valid lead and immutable transition",()=>{const rows=addLead([],lead,"1");const next=moveLead(rows,"1","Won");assert.equal(rows[0].stage,"New");assert.equal(next[0].stage,"Won");assert.equal(metrics(next).won,5000)});
test("invalid values",()=>{assert.throws(()=>addLead([],{...lead,amount:-1},"1"));assert.throws(()=>addLead([],{...lead,name:" "},"1"));assert.throws(()=>moveLead([],"1","Won"))});
test("duplicate identifier rejected",()=>{assert.throws(()=>addLead(addLead([],lead,"1"),lead,"1"))});
test("pipeline excludes terminal leads",()=>{let rows=addLead(addLead([],lead,"1"),{...lead,amount:1000},"2");rows=moveLead(rows,"1","Lost");assert.deepEqual(metrics(rows),{count:2,pipeline:1000,won:0})});
