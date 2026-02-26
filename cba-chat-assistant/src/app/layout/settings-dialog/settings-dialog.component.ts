/**
 * Settings dialog: OpenAI API key and Book (ChromaDB) toggle.
 *
 * On Save, updates ApiSettingsService and localStorage. Opened from the key icon in the layout.
 */
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { ApiSettingsService } from '../../shared/api-settings.service';

@Component({
  selector: 'app-settings-dialog',
  standalone: true,
  imports: [
    FormsModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
    MatSlideToggleModule
  ],
  template: `
    <h2 mat-dialog-title>Settings</h2>
    <mat-dialog-content>
      <p class="dialog-desc">OpenAI is used for chat and RAG. Set your API key below.</p>
      <mat-form-field appearance="outline" class="full-width">
        <mat-label>OpenAI API Key</mat-label>
        <input matInput type="password" [(ngModel)]="apiKey" placeholder="sk-..." />
      </mat-form-field>
      <div class="rag-toggle">
        <mat-slide-toggle [(ngModel)]="bookRagEnabled" name="bookRag">Book (ChromaDB)</mat-slide-toggle>
        <p class="rag-hint">When on, answers come from the book PDF (backend/documents/book.pdf) via ChromaDB. Requires OpenAI API key. Run ingestion first.</p>
      </div>
    </mat-dialog-content>
    <mat-dialog-actions align="end">
      <button mat-button mat-dialog-close>Cancel</button>
      <button mat-raised-button color="primary" (click)="save()">Save</button>
    </mat-dialog-actions>
  `,
  styles: [`
    .dialog-desc { margin-bottom: 1rem; color: rgba(0,0,0,0.7); }
    .full-width { width: 100%; }
    .rag-toggle { margin-top: 1rem; }
    .rag-hint { font-size: 0.8rem; color: rgba(0,0,0,0.6); margin: 0.25rem 0 0; }
  `]
})
export class SettingsDialogComponent {
  private dialogRef = inject(MatDialogRef<SettingsDialogComponent>);
  private apiSettings = inject(ApiSettingsService);

  apiKey = this.apiSettings.apiKey();
  bookRagEnabled = this.apiSettings.bookRagEnabled();

  /** Persist API key and Book RAG toggle to settings and close the dialog. */
  save(): void {
    this.apiSettings.setApiKey(this.apiKey);
    this.apiSettings.setBookRagEnabled(this.bookRagEnabled);
    this.dialogRef.close();
  }
}
