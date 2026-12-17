import {movementLabel} from './shared/movement-label';
import {focusSection} from './shared/focus-section';
import {PortfolioComponent} from './portfolio.component';
import {ModalComponent} from './shared/modal.component';
import {DateFieldComponent} from './shared/date-field.component';
import {Component,inject} from '@angular/core';
import {CommonModule} from '@angular/common';
import {FormsModule} from '@angular/forms';
import {PlanningComponent} from './planning.component';
import {HttpClient} from '@angular/common/http';
type Card={id?:number;name:string;owner:string;closing_day:number;due_day:number;active:boolean};
type Entry={card_id?:number|null;installments?:number;first_installment?:number;first_invoice?:string|null;installment_group?:string;installment_number?:number;installment_count?:number;purchase_date?:string;id?:number;description:string;kind:string;person:string;category:string;necessity:string;subcategory:string;payment:string|null;date:string;reference_month?:string;reference_offset:number;amount:number;series?:string;repeat:string;count:number;end_mode?:string;end_date?:string|null};
type Recurring=Entry & {rule_id:string;status:string;generated:number;next_id:number|null;next_date:string|null};
type Param={id?:number;group:string;name:string;active:boolean};
@Component({selector:'app-root',standalone:true,imports:[ModalComponent,DateFieldComponent,CommonModule,FormsModule,PlanningComponent,PortfolioComponent],templateUrl:'./app.component.html'})
export class AppComponent {
 http=inject(HttpClient); today=this.localDate(); month=this.today.slice(0,7); start=this.today.slice(0,4)+'-01'; end=this.today.slice(0,4)+'-12'; rows:Entry[]=[]; recurring:Recurring[]=[]; recurrenceFilter='ativa'; showRecurring=false; params:Param[]=[]; tab='Visão geral'; advanced=false; report='Mensal'; mode='all'; error=''; kinds=['receita','despesa','cofrinho','investimento']; form=this.blank(); value=0; scope='one'; pg='despesa'; pn=''; paramGroup='all'; search=''; sortKey:'group'|'name'|'active'='group'; ascending=true; editing:Param|null=null; groupsList=['person','receita','despesa','cofrinho','investimento','necessity','payment']; subKind='despesa'; subCategory='';
 cards:Card[]=[]; cardForm:Card=this.blankCard(); cardFilter=0; paymentFilter=''; categoryFilter=''; entryPerson=''; budget:any=null; budgetError=false; budgetRequest=0;
 overviewPerson='';
 theme=localStorage.getItem('finance-theme')||'system';
 setTheme(value:string){this.theme=value;localStorage.setItem('finance-theme',value);document.documentElement.dataset['theme']=value}
 page=1; pageSize=20; necessityFilter=''; kindFilter=''; entryRange=false;
 get pageCount(){return Math.max(1,Math.ceil(this.filtered.length/this.pageSize))}
 get currentPage(){return Math.min(this.page,this.pageCount)}
 get pagedRows(){return this.filtered.slice((this.currentPage-1)*this.pageSize,this.currentPage*this.pageSize)}
 get entryCategories(){return [...new Set(this.rows.filter(r=>!this.kindFilter||this.matchesKind(r,this.kindFilter)).map(r=>r.category))].sort()}
 parcelled=false;
 toggleParcelled(value:boolean){this.parcelled=value;this.form.installments=value?2:1;this.form.first_installment=1;this.form.first_invoice=null}
 get installmentValid(){return !this.parcelled||!!this.form.id||(Number.isInteger(this.form.installments)&&Number(this.form.installments)>=2&&Number(this.form.installments)<=120&&Number(this.form.first_installment)>=1&&Number(this.form.first_installment)<=Number(this.form.installments))}
 

 blankCard():Card{return {name:'',owner:'',closing_day:23,due_day:30,active:true}}
 loadCards(){this.http.get<Card[]>('/api/cards').subscribe({next:c=>this.cards=c,error:()=>this.error='Falha ao consultar cartões.'})}
 cardName(id?:number|null){return this.cards.find(c=>c.id===id)?.name||''}
 cardDeleteTarget:Card|null=null; cardDeletePending=false; cardDeleteError='';
 removeCard(c:Card){this.cardDeleteTarget=c;this.cardDeleteError=''}
 closeCardDelete(){if(!this.cardDeletePending)this.cardDeleteTarget=null}
 confirmCardDelete(){const c=this.cardDeleteTarget;if(!c?.id||this.cardDeletePending)return;this.cardDeletePending=true;this.http.delete('/api/cards/'+c.id).subscribe({next:()=>{this.cardDeletePending=false;this.cardDeleteTarget=null;if(this.cardForm.id===c.id)this.cardForm=this.blankCard();if(this.cardFilter===c.id)this.cardFilter=0;this.loadCards()},error:e=>{this.cardDeletePending=false;this.cardDeleteError=e.error?.detail||'Falha ao excluir cartão.'}})}
 editCard(c:Card){this.cardForm={...c};focusSection('card-form')}
 saveCard(){const c=this.cardForm;const req=c.id?this.http.put('/api/cards/'+c.id,c):this.http.post('/api/cards',c);req.subscribe({next:()=>{this.cardForm=this.blankCard();this.loadCards()},error:()=>this.error='Cartão inválido.'})}
 get expenseOperation(){return ["despesa","estorno"].includes(this.form.kind)}
 get movementKinds(){return [...this.kinds,"estorno"]}
 kindLabel=movementLabel;
 matchesKind(r:Entry,k:string){return r.kind===k||(k==="despesa"&&r.kind==="estorno")}
 suggestInvoice(){const c=this.cards.find(c=>c.id===this.form.card_id);if(!c||!this.form.date)return '';const [y,m,d]=this.form.date.split('-').map(Number);const offset=Number(d>=Math.min(c.closing_day,new Date(y,m,0).getDate()))+Number(c.due_day<=c.closing_day);const n=y*12+m-1+offset+(this.parcelled?Math.max(0,(Number(this.form.first_installment)||1)-1):0);return `${Math.floor(n/12)}-${String(n%12+1).padStart(2,'0')}`}
 constructor(){this.setTheme(this.theme);this.load();this.loadParams();this.loadCards()}
 localDate(){const d=new Date();return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,10)}
 blank():Entry{return {description:'',kind:'despesa',person:'',category:'Outros',necessity:'Outros',subcategory:'',payment:'Outros',card_id:null,installments:1,first_installment:1,first_invoice:null,date:this.localDate(),reference_offset:0,amount:0,repeat:'none',count:12,end_mode:'never',end_date:null}}
 load(){this.today=this.localDate();if(this.tab==='Visão geral'&&this.report==='Mensal')this.loadBudget();this.http.get<Entry[]>('/api/transactions',{params:{through:[this.month,this.end].filter(x=>x<'9999-01').sort().pop()||this.month}}).subscribe({next:r=>{this.rows=r;this.error=''},error:()=>this.error='Falha ao consultar lançamentos.'})}
 loadParams(){this.http.get<Param[]>('/api/parameters').subscribe({next:p=>{this.params=p;if(!this.form.id&&!p.some(x=>x.group==='person'&&x.active&&x.name===this.form.person))this.form.person='';if(!this.cardForm.id&&!p.some(x=>x.group==='person'&&x.active&&x.name===this.cardForm.owner))this.cardForm.owner=''},error:()=>this.error='Falha ao consultar parâmetros.'})}
 options(g:string,current:string|null){if(g==='person')return [...new Set([...this.params.filter(p=>p.group===g&&p.active).map(p=>p.name),...(current?[current]:[])])].sort((a,b)=>a.localeCompare(b,'pt-BR'));return [...new Set([...this.params.filter(p=>p.group===g&&p.active&&p.name!=='Outros').map(p=>p.name),...(current&&this.form.id&&current!=='Outros'?[current]:[]),'Outros'])]}
 referenceMonth(r:Entry){return r.reference_month || r.date.slice(0,7)}
 monthFor(r:Entry){return this.referenceMonth(r)}
 get selected(){return this.rows.filter(r=>((this.tab==='Lançamentos'&&!this.entryRange)||(this.tab!=='Lançamentos'&&this.report==='Mensal'))?this.monthFor(r)===this.month:this.monthFor(r)>=this.start&&this.monthFor(r)<=this.end&&(this.report!=='Projeções'||this.monthFor(r)>=this.today.slice(0,7)))}
 get formReference(){if(!this.form.date)return '';const [y,m]=this.form.date.split('-').map(Number);const n=y*12+m-1+Number(this.form.reference_offset||0);return `${Math.floor(n/12)}-${String(n%12+1).padStart(2,'0')}`}
 setReference(value:string){if(!value||!this.form.date)return;const [y,m]=value.split('-').map(Number);const [dy,dm]=this.form.date.split('-').map(Number);this.form.reference_offset=(y-dy)*12+m-dm}
 actualFilter=(r:Entry)=>r.date<=this.today;
 get filtered(){return this.selected.filter(r=>(this.tab!=='Lançamentos'||((!this.kindFilter||this.matchesKind(r,this.kindFilter))&&(!this.necessityFilter||r.necessity===this.necessityFilter)&&(!this.entryPerson||r.person===this.entryPerson)&&(!this.categoryFilter||r.category===this.categoryFilter)&&(!this.cardFilter||r.card_id===this.cardFilter)&&(!this.paymentFilter||r.payment===this.paymentFilter)))&&(this.mode==='all'||(this.mode==='actual'?r.date<=this.today:r.date>this.today))).filter(r=>this.tab!=='Visão geral'||!this.overviewPerson||r.person===this.overviewPerson).sort((a,b)=>b.date.localeCompare(a.date)||(b.purchase_date||b.date).localeCompare(a.purchase_date||a.date)||(b.id??0)-(a.id??0))}
 total(k:string,rows=this.filtered){return rows.filter(r=>this.matchesKind(r,k)).reduce((s,r)=>s+(k==="despesa"&&r.kind==="estorno"?-r.amount:r.amount),0)}
 balance(rows=this.filtered){return this.total('receita',rows)-this.kinds.slice(1).reduce((s,k)=>s+this.total(k,rows),0)}
 groups(field:'category'|'necessity'|'payment'){const m=new Map<string,number>();for(const r of this.filtered.filter(r=>this.matchesKind(r,'despesa'))){const key=field==='payment'&&r.card_id?'Crédito · '+this.cardName(r.card_id):(r[field]||'Outros');m.set(key,(m.get(key)||0)+(r.kind==="estorno"?-r.amount:r.amount))};return [...m.entries()].sort((a,b)=>b[1]-a[1])}
 get trend(){let acc=0;return this.periodMonths.map(m=>{const rs=this.filtered.filter(r=>this.monthFor(r)===m);acc+=this.balance(rs);return {m,fixed:this.total('despesa',rs.filter(r=>!!r.series&&!r.installment_group)),installments:this.total('despesa',rs.filter(r=>!!r.installment_group)),other:this.total('despesa',rs.filter(r=>!r.series&&!r.installment_group)),balance:this.balance(rs),r:this.total('receita',rs),d:this.total('despesa',rs),c:this.total('cofrinho',rs),i:this.total('investimento',rs),acc}})}
 get maxTrend(){return Math.max(1,...this.trend.flatMap(t=>[t.r,t.d,t.c,t.i,Math.abs(t.acc)]))}
 get overviewRows(){return this.selected.filter(r=>!this.overviewPerson||r.person===this.overviewPerson)}
 get periodMonths(){if(this.report==='Mensal')return [this.month];const keys=this.filtered.map(r=>this.monthFor(r)).sort();const a=this.start==='0001-01'?keys[0]:this.start;const b=this.end==='9999-12'?keys.at(-1):this.end;if(!a||!b||a>b)return [];const result:string[]=[];let m=a;while(m<=b&&result.length<1200){if(this.report!=='Projeções'||m>=this.today.slice(0,7))result.push(m);m=this.shiftMonth(m,1)}return result}
 shiftMonth(m:string,n:number){const [y,mo]=m.split('-').map(Number);const x=y*12+mo-1+n;return `${Math.floor(x/12).toString().padStart(4,'0')}-${String(x%12+1).padStart(2,'0')}`}
 changeReport(r:string){this.report=r;this.mode='all';if(r==='Projeções'){this.start=this.today.slice(0,7);this.end=this.shiftMonth(this.start,11)}else if(r==='Acumulado'){this.start=this.today.slice(0,4)+'-01';this.end=this.today.slice(0,7)}this.load()}
 percent(v:number,base:number){return base>0?v/base*100:0}
 get people(){return [...new Set([...this.params.filter(p=>p.group==='person'&&p.active).map(p=>p.name),...this.rows.map(r=>r.person)])].sort((a,b)=>a==='Outros'?(b==='Outros'?0:1):b==='Outros'?-1:a.localeCompare(b,'pt-BR'))}
 get previousExpenses(){return this.total('despesa',this.rows.filter(r=>this.referenceMonth(r)===this.shiftMonth(this.month,-1)&&(!this.overviewPerson||r.person===this.overviewPerson)))}
 get commitments(){return this.overviewRows.filter(r=>r.date>this.today&&r.kind==='despesa').sort((a,b)=>a.date.localeCompare(b.date))}
 get endingInstallments(){return this.overviewRows.filter(r=>r.kind==='despesa'&&r.installment_number&&r.installment_number===r.installment_count)}
 loadBudget(){const id=++this.budgetRequest;this.budget=null;this.budgetError=false;this.http.get<any>('/api/budgets/'+this.month).subscribe({next:b=>{if(id===this.budgetRequest)this.budget=b},error:()=>{if(id===this.budgetRequest)this.budgetError=true}})}
 get targets(){if(!this.budget)return [];const result:{name:string;kind:string;target:number;actual:number;planned:number}[]=[];const entries=this.filtered;for(const [key,ds] of Object.entries(this.budget.destinations||{})){const person=key.startsWith('person:')?key.slice(7):'';if(this.budget.mode==='joint'?key!=='household':!person)continue;if(this.overviewPerson&&person&&person!==this.overviewPerson)continue;if(this.overviewPerson&&!person)continue;const rs=entries.filter(r=>!person||r.person===person);const income=this.total('receita',rs);const rules=ds as {name:string;kind:string;category:string;method:string;value:number}[];const allocation=(d:typeof rules[number])=>Math.round(d.method==='fixed'?d.value*100:income*d.value/100);const remainder=Math.max(0,income-rules.filter(d=>d.method!=='remaining').reduce((sum,d)=>sum+allocation(d),0));for(const d of rules){const matching=rs.filter(r=>this.matchesKind(r,d.kind)&&(!d.category||r.category===d.category));result.push({name:d.name+(person?' · '+person:''),kind:d.kind,target:d.method==='remaining'?remainder:allocation(d),actual:this.total(d.kind,matching.filter(this.actualFilter)),planned:this.total(d.kind,matching)})}}return result}
 drill(field:string,key:string){this.page=1;this.entryRange=this.report!=='Mensal';this.kindFilter='despesa';this.necessityFilter=field==='necessity'?key:'';this.entryPerson=this.overviewPerson;this.categoryFilter=field==='category'?key:'';this.paymentFilter=field==='payment'&&!key.startsWith('Crédito · ')?key:'';this.cardFilter=field==='payment'&&key.startsWith('Crédito · ')?this.cards.find(c=>'Crédito · '+c.name===key)?.id||0:0;this.tab='Lançamentos';this.showRecurring=false;this.load();focusSection('entry-list',false)}
 parseMoney(v:string){return Number(String(v).replace(/\D/g,''))/100}
 money(v:number){return (v/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})}
 edit(r:Entry){this.parcelled=false;this.form={...r,end_mode:r.end_mode||'count'};this.value=r.amount/100;this.scope='one';this.showRecurring=false;this.tab='Lançamentos';this.advanced=true;this.month=this.referenceMonth(r);focusSection('entry-form')}
 cancel(){if(confirm('Descartar edição?'))this.reset()}
 get visibleRecurring(){return this.recurring.filter(r=>this.recurrenceFilter==='all'||r.status===this.recurrenceFilter)}
 loadRecurring(){this.http.get<Recurring[]>('/api/recurrences').subscribe({next:r=>this.recurring=r,error:()=>this.error='Falha ao consultar recorrências.'})}
 editRecurring(r:Recurring){const row=this.rows.find(x=>x.id===r.next_id);if(row){this.edit(row);this.scope='future'}}
 duplicate(r:Entry, recurring=false){const {id,series,installment_group,installment_number,installment_count,purchase_date,reference_month,...data}=r;this.form={...this.blank(),...data,date:this.localDate(),first_invoice:null,repeat:recurring?r.repeat:'none',installments:1,first_installment:1};if(recurring&&r.end_mode==='date'&&r.end_date){const duration=Date.parse(r.end_date)-Date.parse(r.date);this.form.end_date=new Date(Date.parse(this.form.date)+Math.max(0,duration)).toISOString().slice(0,10)}if(!recurring&&installment_group){const group=this.rows.filter(x=>x.installment_group===installment_group);this.form.installments=group.length;this.form.amount=group.reduce((n,x)=>n+x.amount,0)}this.parcelled=Number(this.form.installments)>1;this.value=this.form.amount/100;this.scope='one';this.advanced=true;this.showRecurring=false;this.tab='Lançamentos';focusSection('entry-form')}
 recurrenceTarget:Recurring|null=null; recurrenceAction=''; recurrencePending=false; recurrenceError='';
 manageRecurring(r:Recurring){this.recurrenceTarget=r;this.recurrenceAction=r.status==='ativa'?'':'all';this.recurrenceError=''}
 closeRecurring(){if(!this.recurrencePending)this.recurrenceTarget=null}
 confirmRecurring(){if(!this.recurrenceTarget||this.recurrencePending||!this.recurrenceAction)return;this.recurrencePending=true;this.http.delete('/api/recurrences/'+this.recurrenceTarget.rule_id,{params:{scope:this.recurrenceAction}}).subscribe({next:()=>{this.recurrencePending=false;this.recurrenceTarget=null;this.load();this.loadRecurring()},error:e=>{this.recurrencePending=false;this.recurrenceError=e.error?.detail||'Falha ao atualizar recorrência.'}})}
 reset(){this.parcelled=false;this.form=this.blank();this.value=0;this.scope='one'}
 save(){if(!this.installmentValid)return;const body={...this.form,payment:this.expenseOperation?this.form.payment:null,card_id:this.expenseOperation&&this.form.payment==='Crédito'?this.form.card_id:null,installments:this.form.id||this.form.repeat!=='none'||this.form.kind!=='despesa'?1:this.form.installments||1,first_installment:this.form.id||this.form.repeat!=='none'||this.form.kind!=='despesa'?1:this.form.first_installment||1,first_invoice:this.expenseOperation?this.form.first_invoice||null:null,repeat:this.form.kind==='estorno'?'none':this.form.repeat,end_date:this.form.end_mode==='date'?this.form.end_date:null,amount:Math.round(this.value*100),necessity:this.expenseOperation?this.form.necessity:'Não se aplica'};const req=this.form.id?this.http.put('/api/transactions/'+this.form.id,body,{params:{scope:this.scope}}):this.http.post('/api/transactions',body);req.subscribe({next:(r:any)=>{this.month=this.referenceMonth(r||body);this.reset();this.load()},error:()=>this.error='Não foi possível salvar. Verifique os campos.'})}
 deleteTarget:Entry|null=null; deleteScope='one'; deletePending=false; deleteError='';
 remove(r:Entry){this.deleteTarget=r;this.deleteScope='one';this.deleteError=''}
 closeDelete(){if(!this.deletePending)this.deleteTarget=null}
 confirmDelete(){const r=this.deleteTarget;if(!r||this.deletePending)return;this.deletePending=true;this.deleteError='';this.http.delete('/api/transactions/'+r.id,{params:{scope:this.deleteScope}}).subscribe({next:()=>{this.deletePending=false;this.deleteTarget=null;this.load();this.loadRecurring()},error:()=>{this.deletePending=false;this.deleteError='Falha ao excluir. Tente novamente.'}})}
 get allGroups(){return [...this.groupsList,...new Set(this.params.filter(p=>p.group.startsWith('sub:')).map(p=>p.group))]}
 groupLabel(g:string){if(g.startsWith('sub:'))return 'Subcategoria · '+g.split(':').slice(1).join(' / ');if(g==='payment')return 'Forma de pagamento';return g==='person'?'Responsável':g==='necessity'?'Necessidade':'Categoria · '+g.charAt(0).toUpperCase()+g.slice(1)}
 get visibleParams(){return this.params.filter(p=>(this.paramGroup==='all'||p.group===this.paramGroup)&&(`${p.name} ${this.groupLabel(p.group)}`).toLocaleLowerCase().includes(this.search.toLocaleLowerCase())).sort((a,b)=>{const x=this.sortKey==='group'?this.groupLabel(a.group):String(a[this.sortKey]);const y=this.sortKey==='group'?this.groupLabel(b.group):String(b[this.sortKey]);return (this.ascending?1:-1)*x.localeCompare(y,'pt-BR')})}
 sortBy(k:'group'|'name'|'active'){this.ascending=this.sortKey===k?!this.ascending:true;this.sortKey=k}
 removeParam(p:Param){if(!confirm('Excluir '+p.name+'?'))return;this.http.delete('/api/parameters/'+p.id).subscribe({next:()=>{this.error='';this.loadParams()},error:e=>this.error=e.error?.detail||'Falha ao excluir.'})}
 addParam(){this.http.post('/api/parameters',{group:this.pg==='subcategory'?'sub:'+this.subKind+':'+this.subCategory:this.pg,name:this.pn.trim(),active:true}).subscribe({next:()=>{this.pn='';this.loadParams()},error:()=>this.error='Parâmetro inválido ou duplicado.'})}
 cancelParam(){if(confirm('Descartar edição?'))this.editing=null}
 updateParam(p:Param,rename:boolean){const name=rename?this.editing?.name:p.name;if(!name?.trim())return;this.http.put('/api/parameters/'+p.id,{...p,name:name.trim(),active:rename?p.active:!p.active}).subscribe({next:()=>{this.editing=null;this.loadParams();this.load()},error:()=>this.error='Falha ao alterar parâmetro.'})}
}
