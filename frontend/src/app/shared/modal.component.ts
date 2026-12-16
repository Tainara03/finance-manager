import {AfterViewInit, Component, ElementRef, EventEmitter, Input, OnDestroy, Output, ViewChild} from '@angular/core';

@Component({
  selector: 'app-modal',
  standalone: true,
  template: `<dialog #dialog class="app-modal" aria-labelledby="modal-title" (cancel)="onCancel($event)">
    <header class="modal-header"><h2 id="modal-title">{{title}}</h2><button type="button" class="modal-close" aria-label="Fechar" (click)="dismiss.emit()">×</button></header>
    <ng-content></ng-content>
  </dialog>`
})
export class ModalComponent implements AfterViewInit, OnDestroy {
  @Input() title = '';
  @Output() dismiss = new EventEmitter<void>();
  @ViewChild('dialog', {static: true}) dialog!: ElementRef<HTMLDialogElement>;
  private previousOverflow = '';
  private previousFocus: HTMLElement | null = null;

  ngAfterViewInit() {
    this.previousFocus = document.activeElement as HTMLElement | null;
    this.previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    this.dialog.nativeElement.showModal();
  }

  onCancel(event: Event) {
    event.preventDefault();
    this.dismiss.emit();
  }

  ngOnDestroy() {
    this.dialog.nativeElement.close();
    document.body.style.overflow = this.previousOverflow;
    this.previousFocus?.focus({preventScroll: true});
  }
}
