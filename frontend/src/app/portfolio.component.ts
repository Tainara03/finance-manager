import {movementLabel} from './shared/movement-label';
import {focusSection} from './shared/focus-section';
import {Component, Input, OnInit, inject} from '@angular/core';
import {CommonModule} from '@angular/common';
import {FormsModule} from '@angular/forms';
import {HttpClient} from '@angular/common/http';

type Destination = {kind:string; category:string; person:string};
type Event = Destination & {id?:number; date:string; operation:string; amount:number; description:string; destination_kind:string|null; destination_category:string|null; destination_person:string|null};
type Contribution = Destination & {date:string; amount:number; description:string};
type Goal = {id?:number; kind:string; category:string; amount:number};
type Param = {group:string; name:string; active:boolean};
@Component({selector:'app-portfolio', standalone:true, imports:[CommonModule,FormsModule], templateUrl:'./portfolio.component.html'})
export class PortfolioComponent implements OnInit {
 kindLabel=movementLabel;
 @Input() params:Param[]=[];
 @Input() today='';
 http=inject(HttpClient); events:Event[]=[]; contributions:Contribution[]=[]; goals:Goal[]=[];
 person=''; error=''; loading=true; saving=false; showForm=false; showGoal=false; value=0; goalValue=0;
 form:Event=this.blank(); goal:Goal={kind:'cofrinho',category:'Outros',amount:0};
 operations:Record<string,string>={opening:'Saldo inicial',withdrawal:'Resgate',adjustment:'Ajuste de saldo',transfer:'Transferência'};
 ngOnInit(){this.form=this.blank();this.load()}
 blank():Event{return {kind:'cofrinho',category:'Outros',person:'',date:this.today,operation:'opening',amount:0,description:'',destination_kind:'cofrinho',destination_category:'Outros',destination_person:''}}
 options(group:string,current=''){return [...new Set([...this.params.filter(p=>p.group===group&&p.active).map(p=>p.name),...(current?[current]:[]),...(group==='person'?[]:['Outros'])])].sort((a,b)=>a==='Outros'?1:b==='Outros'?-1:a.localeCompare(b,'pt-BR'))}
 get people(){return [...new Set([...this.options('person'),...this.events.flatMap(e=>[e.person,e.destination_person||e.person]),...this.contributions.map(c=>c.person)])].sort()}
 load(){this.loading=true;this.http.get<{events:Event[];contributions:Contribution[];goals:Goal[]}>('/api/portfolio').subscribe({next:d=>{this.events=d.events;this.contributions=d.contributions;this.goals=d.goals;this.loading=false;this.error=''},error:()=>{this.loading=false;this.error='Não foi possível carregar o patrimônio.'}})}
 money(v:number){return (v/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})}
 parseMoney(raw:string,allowNegative=false){const cents=Number(raw.replace(/\D/g,''));return (allowNegative&&raw.includes('-')?-1:1)*cents/100}
 get validValue(){return Number.isFinite(this.value)&&(this.form.operation==='adjustment'?this.value!==0&&this.value>=-1000000000:this.value>0)}
 get validGoal(){return Number.isFinite(this.goalValue)&&this.goalValue>0}
 get movements(){const result=this.contributions.map(c=>({...c,operation:'aporte'}));for(const e of this.events){result.push({...e,amount:e.operation==='withdrawal'||e.operation==='transfer'?-e.amount:e.amount});if(e.operation==='transfer')result.push({kind:e.destination_kind!,category:e.destination_category!,person:e.destination_person!,date:e.date,amount:e.amount,description:e.description,operation:'transfer'})}return result.filter(r=>r.date<=this.today&&(!this.person||r.person===this.person))}
 get balances(){const map=new Map<string,{kind:string;category:string;amount:number}>();for(const r of this.movements){const key=JSON.stringify([r.kind,r.category]);const item=map.get(key)||{kind:r.kind,category:r.category,amount:0};item.amount+=r.amount;map.set(key,item)}return [...map.values()].sort((a,b)=>b.amount-a.amount)}
 total(kind?:string){return this.balances.filter(b=>!kind||b.kind===kind).reduce((s,b)=>s+b.amount,0)}
 get aportes(){return this.movements.filter(m=>m.operation==='aporte').reduce((s,m)=>s+m.amount,0)}
 goalBalance(g:Goal){return this.balances.find(b=>b.kind===g.kind&&b.category===g.category)?.amount||0}
 get history(){const ms=this.movements;const keys=[...new Set(ms.map(m=>m.date.slice(0,7)))].sort();return keys.map(m=>({month:m,total:ms.filter(r=>r.date.slice(0,7)<=m).reduce((s,r)=>s+r.amount,0)})).slice(-12)}
 get maxHistory(){return Math.max(1,...this.history.map(h=>Math.abs(h.total)))}
 get visibleEvents(){return this.events.filter(e=>!this.person||e.person===this.person||e.destination_person===this.person).slice().reverse()}
 edit(e:Event){this.form={...e};this.value=e.amount/100;this.showForm=true;focusSection('portfolio-form')}
 openForm(){this.showForm=true;focusSection('portfolio-form')}
 openGoal(){this.showGoal=true;focusSection('portfolio-goal')}
 reset(){this.form=this.blank();this.value=0;this.showForm=false}
 save(){if(this.saving||!this.validValue)return;this.saving=true;const body={...this.form,amount:Math.round(this.value*100)};const req=body.id?this.http.put('/api/portfolio/events/'+body.id,body):this.http.post('/api/portfolio/events',body);req.subscribe({next:()=>{this.saving=false;this.reset();this.load()},error:e=>{this.saving=false;this.error=typeof e.error?.detail==='string'?e.error.detail:'Verifique os campos.'}})}
 saveGoal(){if(this.saving||!this.validGoal)return;this.saving=true;this.http.post('/api/portfolio/goals',{...this.goal,amount:Math.round(this.goalValue*100)}).subscribe({next:()=>{this.saving=false;this.showGoal=false;this.load()},error:()=>{this.saving=false;this.error='Não foi possível salvar a meta.'}})}
 duplicateGoal(g:Goal){this.goal={kind:g.kind,category:'',amount:g.amount};this.goalValue=g.amount/100;this.showGoal=true;focusSection('portfolio-goal')}
 editGoal(g:Goal){this.goal={...g};this.goalValue=g.amount/100;this.showGoal=true;focusSection('portfolio-goal')}
 remove(type:string,id?:number){if(!id||!confirm('Excluir este registro?'))return;this.http.delete('/api/portfolio/'+type+'/'+id).subscribe({next:()=>this.load(),error:()=>this.error='Não foi possível excluir.'})}
}
