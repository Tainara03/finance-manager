import {movementLabel} from './shared/movement-label';
import {focusSection} from './shared/focus-section';
import {DateFieldComponent} from './shared/date-field.component';
import {Component, Input, OnInit, inject} from '@angular/core';
import {CommonModule} from '@angular/common';
import {FormsModule} from '@angular/forms';
import {HttpClient} from '@angular/common/http';
type Entry = {kind:string; person:string; category:string; date:string; reference_month?:string; amount:number};
type Param = {group:string; name:string; active:boolean};
type Rule = {minimum:number; savings:number; investments:number; savings_split:Record<string,number>; investments_split:Record<string,number>};
type Destination = {name:string;kind:string;category:string;method:string;value:number};
type Config = {mode:'joint'|'individual'; plans:Record<string,Rule[]>; ongoing:boolean;destinations?:Record<string,Destination[]>};
@Component({selector:'app-planning',standalone:true,imports:[DateFieldComponent,CommonModule,FormsModule],templateUrl:'./planning.component.html'})
export class PlanningComponent implements OnInit {
 kindLabel=movementLabel;
 @Input() rows:Entry[]=[]; @Input() params:Param[]=[]; @Input() today='';
 http=inject(HttpClient); month=''; base='all'; person=''; simulation=0; message=''; loading=true; dirty=false;
 config:Config={mode:'joint',plans:{},ongoing:true};
 ngOnInit(){this.month=this.today.slice(0,7);this.load()}
 load(){this.loading=true;this.message='';this.dirty=false;this.http.get<Config>('/api/budgets/'+this.month).subscribe({next:c=>{this.config=c;this.config.destinations??={};this.ensure();this.loading=false},error:()=>{this.message='Falha ao carregar planejamento.';this.loading=false}})}
 changeMonth(value:string){if(this.dirty&&!confirm('Descartar alterações não salvas?'))return;this.month=value;this.load()}
 blank(minimum=0):Rule{return {minimum,savings:0,investments:0,savings_split:{},investments_split:{}}}
 get people(){return [...new Set([...this.params.filter(p=>p.group==='person'&&p.active).map(p=>p.name),...this.rows.filter(r=>(r.reference_month||r.date.slice(0,7))===this.month).map(r=>r.person),...Object.keys(this.config.plans).filter(k=>k.startsWith('person:')).map(k=>k.slice(7))])].sort()}
 get key(){return this.config.mode==='joint'?'household':'person:'+this.person}
 ensure(){if(!this.people.includes(this.person))this.person=this.people[0]||'';if((this.config.mode==='joint'||this.person)&&!this.config.plans[this.key])this.config.plans[this.key]=[this.blank()]}
 get rules(){return this.config.plans[this.key]||[]}
 addRule(){this.rules.push(this.blank(Math.max(0,...this.rules.map(r=>r.minimum))+1000));this.dirty=true}
 categories(kind:string,rule:Rule){const split=kind==='cofrinho'?rule.savings_split:rule.investments_split;return [...new Set([...this.params.filter(p=>p.group===kind&&p.active).map(p=>p.name),...Object.keys(split)])]}
 split(rule:Rule,kind:string){return kind==='cofrinho'?rule.savings_split:rule.investments_split}
 splitTotal(rule:Rule,kind:string){return Object.values(this.split(rule,kind)).reduce((a,b)=>a+(Number(b)||0),0)}
 get valid(){return Object.values(this.config.plans).every(rs=>rs.length>0&&rs.some(r=>r.minimum===0)&&new Set(rs.map(r=>r.minimum)).size===rs.length&&rs.every(r=>[r.minimum,r.savings,r.investments,...Object.values(r.savings_split),...Object.values(r.investments_split)].every(v=>typeof v==='number'&&Number.isFinite(v)&&v>=0)&&r.savings+r.investments<=100&&this.splitTotal(r,'cofrinho')<=100&&this.splitTotal(r,'investimento')<=100))}
 startEditing(){this.editing=true;focusSection(this.destinations.length?'destination-0':'planning-add',this.destinations.length>0)}
 editing=false;
 cancel(){if(this.dirty&&!confirm('Descartar alterações não salvas?'))return;this.editing=false;this.load()}

 get destinations(){this.config.destinations??={};return this.config.destinations[this.key]??=[]}
 duplicateDestination(d:Destination){this.destinations.push({...d,name:d.name+' (cópia)',category:''});this.dirty=true;focusSection('destination-'+(this.destinations.length-1))}
 addDestination(){this.destinations.push({name:'',kind:'despesa',category:'',method:'percent',value:0});this.dirty=true;focusSection('destination-'+(this.destinations.length-1))}
 get destinationValid(){const ds=this.destinations;return ds.every(d=>d.name.trim()&&Number.isFinite(d.value)&&d.value>=0)&&ds.filter(d=>d.method==='percent').reduce((s,d)=>s+d.value,0)<=100.000001&&ds.filter(d=>d.method==='remaining').length<=1}
 get sharedCategories(){return this.destinations.some((d,i)=>this.destinations.slice(0,i).some(o=>o.kind===d.kind&&(!o.category||!d.category||o.category===d.category)))}
 get selectedRows(){return this.rows.filter(r=>(r.reference_month||r.date.slice(0,7))===this.month&&(this.config.mode==='joint'||r.person===this.person)&&(this.base==='all'||(this.base==='actual'?r.date<=this.today:r.date>this.today)))}
 monthlyTotal(kind:string){return this.selectedRows.filter(r=>(r.kind===kind||(kind==='despesa'&&r.kind==='estorno'))).reduce((s,r)=>s+(r.kind==='estorno'?-r.amount:r.amount),0)}
 get balance(){return this.availableIncome-this.monthlyTotal('despesa')-this.monthlyTotal('cofrinho')-this.monthlyTotal('investimento')}
 percent(value:number,base:number){return base>0?value/base*100:null}
 used(d:Destination){return this.selectedRows.filter(r=>(r.kind===d.kind||(d.kind==='despesa'&&r.kind==='estorno'))&&(!d.category||r.category===d.category)).reduce((s,r)=>s+(r.kind==='estorno'?-r.amount:r.amount),0)}
 get availableIncome(){return this.income(this.config.mode==='individual'?this.person:undefined)+Math.round((Number(this.simulation)||0)*100)}
 allocation(d:Destination):number {if(d.method==='remaining')return Math.max(0,this.availableIncome-this.destinations.filter(x=>x.method!=='remaining').reduce((s,x)=>s+this.allocation(x),0));return Math.round(d.method==='fixed'?d.value*100:this.availableIncome*d.value/100)}
 get absRemaining(){return Math.abs(this.availableIncome-this.allocated)}
 goalDifference(d:Destination){return Math.abs(this.allocation(d)-this.used(d))}
 get allocated(){return this.destinations.reduce((s,d)=>s+this.allocation(d),0)}
 save(){if(!this.valid||!this.destinationValid||(this.config.mode==='individual'&&!this.person))return;this.http.put<Config>('/api/budgets/'+this.month,this.config).subscribe({next:()=>{this.message='Planejamento salvo.';this.dirty=false;this.editing=false},error:()=>this.message='Não foi possível salvar. Verifique os percentuais.'})}
 income(person?:string){return this.rows.filter(r=>r.kind==='receita'&&(r.reference_month||r.date.slice(0,7))===this.month&&(!person||r.person===person)&&(this.base==='all'||(this.base==='actual'?r.date<=this.today:r.date>this.today))).reduce((s,r)=>s+(r.kind==='estorno'?-r.amount:r.amount),0)}
 result(person?:string){const income=this.income(person)+(this.config.mode==='joint'||person===this.person?Math.round((Number(this.simulation)||0)*100):0);const rules=this.config.plans[person?'person:'+person:'household']||[];const rule=[...rules].sort((a,b)=>b.minimum-a.minimum).find(r=>r.minimum*100<=income)||this.blank();return {income,rule,savings:Math.round(income*rule.savings/100),investments:Math.round(income*rule.investments/100)}}
 get results(){return this.config.mode==='joint'?[this.result()]:this.people.map(p=>this.result(p))}
 get current(){return this.result(this.config.mode==='individual'?this.person:undefined)}
 total(field:'income'|'savings'|'investments'){return this.results.reduce((s,r)=>s+r[field],0)}
 actual(kind:string,category?:string,person?:string){return this.rows.filter(r=>(r.kind===kind||(kind==='despesa'&&r.kind==='estorno'))&&(r.reference_month||r.date.slice(0,7))===this.month&&r.date<=this.today&&(!category||r.category===category)&&(!person||r.person===person)).reduce((s,r)=>s+(r.kind==='estorno'?-r.amount:r.amount),0)}
 parseMoney(v:string){return Number(String(v).replace(/\D/g,''))/100}
 money(v:number){return (v/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})}
}
