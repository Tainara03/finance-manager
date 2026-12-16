import {Component,inject} from '@angular/core';
import {CommonModule} from '@angular/common';
import {FormsModule} from '@angular/forms';
import {HttpClient} from '@angular/common/http';
type Entry={id?:number;description:string;kind:string;person:string;category:string;necessity:string;month:string;planned:number;actual:number};
@Component({selector:'app-root',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./app.component.html'})
export class AppComponent {
 http=inject(HttpClient); month=new Date().toISOString().slice(0,7); rows:Entry[]=[]; person=''; mode:'planned'|'actual'='actual'; error=''; kinds=['receita','despesa','cofrinho','investimento']; form=this.blank(); planned=0; actual=0;
 constructor(){this.load()}
 blank():Entry{return {description:'',kind:'despesa',person:'',category:'',necessity:'Essencial',month:this.month,planned:0,actual:0}}
 load(){this.http.get<Entry[]>('/api/transactions',{params:{month:this.month}}).subscribe({next:r=>{this.rows=r;this.error=''},error:()=>this.error='Não foi possível conectar ao backend.'})}
 get filtered(){return this.rows.filter(r=>!this.person||r.person===this.person)}
 get people(){return [...new Set(this.rows.map(r=>r.person))]}
 total(k:string){return this.filtered.filter(r=>r.kind===k).reduce((s,r)=>s+r[this.mode],0)}
 get balance(){return this.total('receita')-this.kinds.slice(1).reduce((s,k)=>s+this.total(k),0)}
 groups(field:'category'|'necessity'){const m=new Map<string,number>();for(const r of this.filtered.filter(r=>r.kind==='despesa'))m.set(r[field],(m.get(r[field])||0)+r[this.mode]);return [...m.entries()].sort((a,b)=>b[1]-a[1])}
 money(v:number){return (v/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})}
 edit(r:Entry){this.form={...r};this.planned=r.planned/100;this.actual=r.actual/100}
 reset(){this.form=this.blank();this.planned=0;this.actual=0}
 save(){const body={...this.form,month:this.month,planned:Math.round(this.planned*100),actual:Math.round(this.actual*100),necessity:this.form.kind==='despesa'?this.form.necessity:'Não se aplica'};const req=this.form.id?this.http.put('/api/transactions/'+this.form.id,body):this.http.post('/api/transactions',body);req.subscribe({next:()=>{this.reset();this.load()},error:()=>this.error='Não foi possível salvar. Verifique os campos.'})}
 remove(r:Entry){if(confirm('Excluir lançamento?'))this.http.delete('/api/transactions/'+r.id).subscribe({next:()=>this.load(),error:()=>this.error='Falha ao excluir.'})}
}
