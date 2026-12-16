import {Component, Input, forwardRef} from '@angular/core';
import {ControlValueAccessor, NG_VALUE_ACCESSOR, NG_VALIDATORS, Validator, AbstractControl} from '@angular/forms';
import {CommonModule} from '@angular/common';

@Component({selector:'app-date-field',standalone:true,imports:[CommonModule],providers:[{provide:NG_VALUE_ACCESSOR,useExisting:forwardRef(()=>DateFieldComponent),multi:true},{provide:NG_VALIDATORS,useExisting:forwardRef(()=>DateFieldComponent),multi:true}],template:`
<div class="date-navigation" [class.compact]="compact" [class.no-arrows]="!showArrows">
<button *ngIf="showArrows" type="button" aria-label="Anterior" [disabled]="disabled || !canMove(-1)" (click)="move(-1)">‹</button>
<input [type]="mode" [value]="value" [min]="min" [max]="'9999-'+(mode==='month'?'12':'12-31')" [disabled]="disabled" (change)="choose($event)" (blur)="touch()" [attr.aria-label]="mode==='month'?'Mês e ano':'Data'">
<button *ngIf="showArrows" type="button" aria-label="Próximo" [disabled]="disabled || !canMove(1)" (click)="move(1)">›</button>
<button *ngIf="showToday" type="button" class="date-today" [disabled]="disabled || !allowed(current())" (click)="commit(current())">{{mode==='month'?'Mês atual':'Hoje'}}</button>
</div>`})
export class DateFieldComponent implements ControlValueAccessor, Validator {
 @Input() mode:'date'|'month'='date'; @Input() min=''; @Input() compact=false; @Input() showArrows=true; @Input() showToday=true;
 value=''; disabled=false;
 private change:(value:string)=>void=()=>{}; touch=()=>{};
 writeValue(value:string|null){this.value=value||''}
 registerOnChange(fn:(value:string)=>void){this.change=fn}
 registerOnTouched(fn:()=>void){this.touch=fn}
 setDisabledState(value:boolean){this.disabled=value}
 validate(control:AbstractControl){return !control.value||this.allowed(control.value)?null:{dateRange:true}}
 current(){const d=new Date();return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,this.mode==='month'?7:10)}
 allowed(value:string){return (this.mode==='month'? /^\d{4}-(0[1-9]|1[0-2])$/: /^\d{4}-(0[1-9]|1[0-2])-\d{2}$/).test(value)&&value.slice(0,4)!=='0000'&&(!this.min||value>=this.min)}
 next(step:number){const base=this.value||this.current();const d=new Date(base+(this.mode==='month'?'-01':'')+'T12:00:00Z');if(this.mode==='month')d.setUTCMonth(d.getUTCMonth()+step);else d.setUTCDate(d.getUTCDate()+step);return Number.isFinite(d.getTime())?d.toISOString().slice(0,this.mode==='month'?7:10):''}
 canMove(step:number){return this.allowed(this.next(step))}
 move(step:number){this.commit(this.next(step))}
 choose(event:Event){const input=event.target as HTMLInputElement;this.commit(input.value);input.value=this.value}
 commit(value:string){if(!this.allowed(value))return;this.value=value;this.change(value);this.touch()}
}
