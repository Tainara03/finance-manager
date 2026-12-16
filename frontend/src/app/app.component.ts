import {ModalComponent} from './shared/modal.component';
import {DateFieldComponent} from './shared/date-field.component';
import {Component,inject} from '@angular/core';
import {CommonModule} from '@angular/common';
import {FormsModule} from '@angular/forms';
import {PlanningComponent} from './planning.component';
import {HttpClient} from '@angular/common/http';
type Card={id?:number;name:string;owner:string;closing_day:number;due_day:number;active:boolean};
type Entry={card_id?:number|null;installments?:number;first_installment?:number;first_invoice?:string|null;installment_group?:string;installment_number?:number;installment_count?:number;purchase_date?:string;id?:number;description:string;kind:string;person:string;category:string;necessity:string;subcategory:string;payment:string;date:string;reference_month?:string;reference_offset:number;amount:number;series?:string;repeat:string;count:number;end_mode?:string;end_date?:string|null};
type Param={id?:number;group:string;name:string;active:boolean};
@Component({selector:'app-root',standalone:true,imports:[ModalComponent,DateFieldComponent,CommonModule,FormsModule,PlanningComponent],templateUrl:'./app.component.html'})
export class AppComponent {
 http=inject(HttpClient); today=this.localDate(); month=this.today.slice(0,7); start=this.today.slice(0,4)+'-01'; end=this.today.slice(0,4)+'-12'; rows:Entry[]=[]; recurring:Entry[]=[]; showRecurring=false; params:Param[]=[]; tab='Início'; advanced=false; report='Evolução'; basis='reference'; mode='all'; error=''; kinds=['receita','despesa','cofrinho','investimento']; form=this.blank(); value=0; scope='one'; pg='despesa'; pn=''; paramGroup='all'; search=''; sortKey:'group'|'name'|'active'='group'; ascending=true; editing:Param|null=null; groupsList=['person','receita','despesa','cofrinho','investimento','necessity','payment']; subKind='despesa'; subCategory='';
 cards:Card[]=[]; cardForm:Card=this.blankCard(); cardFilter=0; paymentFilter='';
 blankCard():Card{return {name:'',owner:'Outros',closing_day:23,due_day:30,active:true}}
 loadCards(){this.http.get<Card[]>('/api/cards').subscribe({next:c=>this.cards=c,error:()=>this.error='Falha ao consultar cartões.'})}
 cardName(id?:number|null){return this.cards.find(c=>c.id===id)?.name||''}
 editCard(c:Card){this.cardForm={...c}}
 saveCard(){const c=this.cardForm;const req=c.id?this.http.put('/api/cards/'+c.id,c):this.http.post('/api/cards',c);req.subscribe({next:()=>{this.cardForm=this.blankCard();this.loadCards()},error:()=>this.error='Cartão inválido.'})}
 suggestInvoice(){const c=this.cards.find(c=>c.id===this.form.card_id);if(!c||!this.form.date)return '';const [y,m,d]=this.form.date.split('-').map(Number);const offset=Number(d>=Math.min(c.closing_day,new Date(y,m,0).getDate()))+Number(c.due_day<=c.closing_day);const n=y*12+m-1+offset;return `${Math.floor(n/12)}-${String(n%12+1).padStart(2,'0')}`}
 constructor(){this.load();this.loadParams();this.loadCards()}
 localDate(){const d=new Date();return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,10)}
 blank():Entry{return {description:'',kind:'despesa',person:'Outros',category:'Outros',necessity:'Outros',subcategory:'',payment:'Outros',card_id:null,installments:1,first_installment:1,first_invoice:null,date:this.localDate(),reference_offset:0,amount:0,repeat:'none',count:12,end_mode:'never',end_date:null}}
 load(){this.today=this.localDate();this.http.get<Entry[]>('/api/transactions',{params:{through:[this.month,this.end].filter(x=>x<'9999-01').sort().pop()||this.month}}).subscribe({next:r=>{this.rows=r;this.error=''},error:()=>this.error='Falha ao consultar lançamentos.'})}
 loadParams(){this.http.get<Param[]>('/api/parameters').subscribe({next:p=>this.params=p,error:()=>this.error='Falha ao consultar parâmetros.'})}
 options(g:string,current:string){return [...new Set([...this.params.filter(p=>p.group===g&&p.active&&p.name!=='Outros').map(p=>p.name),...(current&&this.form.id&&current!=='Outros'?[current]:[]),'Outros'])]}
 referenceMonth(r:Entry){return r.reference_month || r.date.slice(0,7)}
 monthFor(r:Entry){return this.tab==='Lançamentos'||(this.tab==='Relatórios'&&this.basis==='date')?r.date.slice(0,7):this.referenceMonth(r)}
 get selected(){return this.rows.filter(r=>['Início','Lançamentos'].includes(this.tab)?this.monthFor(r)===this.month:this.monthFor(r)>=this.start&&this.monthFor(r)<=this.end&&(this.report!=='Projeções'||r.date>this.today))}
 get formReference(){if(!this.form.date)return '';const [y,m]=this.form.date.split('-').map(Number);const n=y*12+m-1+Number(this.form.reference_offset||0);return `${Math.floor(n/12)}-${String(n%12+1).padStart(2,'0')}`}
 setReference(value:string){if(!value||!this.form.date)return;const [y,m]=value.split('-').map(Number);const [dy,dm]=this.form.date.split('-').map(Number);this.form.reference_offset=(y-dy)*12+m-dm}
 actualFilter=(r:Entry)=>r.date<=this.today;
 get filtered(){return this.selected.filter(r=>(this.tab!=='Lançamentos'||((!this.cardFilter||r.card_id===this.cardFilter)&&(!this.paymentFilter||r.payment===this.paymentFilter)))&&(this.mode==='all'||(this.mode==='actual'?r.date<=this.today:r.date>this.today)))}
 total(k:string,rows=this.filtered){return rows.filter(r=>r.kind===k).reduce((s,r)=>s+r.amount,0)}
 balance(rows=this.filtered){return this.total('receita',rows)-this.kinds.slice(1).reduce((s,k)=>s+this.total(k,rows),0)}
 groups(field:'category'|'necessity'|'payment'){const m=new Map<string,number>();for(const r of this.filtered.filter(r=>r.kind==='despesa')){const key=field==='payment'&&r.card_id?'Crédito · '+this.cardName(r.card_id):r[field];m.set(key,(m.get(key)||0)+r.amount)};return [...m.entries()].sort((a,b)=>b[1]-a[1])}
 get trend(){let acc=0;return [...new Set(this.filtered.map(r=>this.monthFor(r)))].sort().map(m=>{const rs=this.filtered.filter(r=>this.monthFor(r)===m);acc+=this.balance(rs);return {m,r:this.total('receita',rs),d:this.total('despesa',rs),c:this.total('cofrinho',rs),i:this.total('investimento',rs),acc}})}
 get maxTrend(){return Math.max(1,...this.trend.flatMap(t=>[t.r,t.d,t.c,t.i,Math.abs(t.acc)]))}
 parseMoney(v:string){return Number(String(v).replace(/\D/g,''))/100}
 money(v:number){return (v/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})}
 edit(r:Entry){this.form={...r,end_mode:r.end_mode||'count'};this.value=r.amount/100;this.scope='one';this.showRecurring=false;this.tab='Lançamentos';this.advanced=true;this.month=r.date.slice(0,7)}
 cancel(){if(confirm('Descartar edição?'))this.reset()}
 loadRecurring(){this.http.get<Entry[]>('/api/recurrences').subscribe({next:r=>this.recurring=r,error:()=>this.error='Falha ao consultar recorrências.'})}
 endRecurring(r:Entry){if(confirm('Encerrar a partir de '+r.date+'? O histórico anterior será mantido.'))this.http.delete('/api/transactions/'+r.id,{params:{scope:'future'}}).subscribe({next:()=>{this.load();this.loadRecurring()},error:()=>this.error='Falha ao encerrar.'})}
 reset(){this.form=this.blank();this.value=0;this.scope='one'}
 save(){const body={...this.form,card_id:this.form.kind==='despesa'&&this.form.payment==='Crédito'?this.form.card_id:null,installments:this.form.id||this.form.repeat!=='none'||this.form.kind!=='despesa'?1:this.form.installments||1,first_installment:this.form.id||this.form.repeat!=='none'||this.form.kind!=='despesa'?1:this.form.first_installment||1,first_invoice:this.form.first_invoice||null,end_date:this.form.end_mode==='date'?this.form.end_date:null,amount:Math.round(this.value*100),necessity:this.form.kind==='despesa'?this.form.necessity:'Não se aplica'};const req=this.form.id?this.http.put('/api/transactions/'+this.form.id,body,{params:{scope:this.scope}}):this.http.post('/api/transactions',body);req.subscribe({next:(r:any)=>{this.month=(r?.date||body.date).slice(0,7);this.reset();this.load()},error:()=>this.error='Não foi possível salvar. Verifique os campos.'})}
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
