import { Component, ChangeDetectorRef } from '@angular/core';
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient, HttpClientModule } from '@angular/common/http';
@Component({
  selector: 'app-root',
  imports: [CommonModule, HttpClientModule],
  templateUrl: './app.html',
  styleUrls: ['./app.css'],
standalone: true
})
export class App {
  selectedFiles: File[] = [];
  results: any[] = [];
  loading = false;

  private apiUrl = 'http://127.0.0.1:8000';

  constructor(private http: HttpClient, private cdr: ChangeDetectorRef) {}

  onFileSelected(event: any) {
    const files = Array.from(event.target.files) as File[];
    this.selectedFiles = [...this.selectedFiles, ...files];
  }

  onDragOver(event: DragEvent) {
    event.preventDefault();
  }

  onDrop(event: DragEvent) {
    event.preventDefault();
    const files = Array.from(event.dataTransfer?.files || []) as File[];
    this.selectedFiles = [...this.selectedFiles, ...files];
  }

  analyzeInvoices() {
    if (this.selectedFiles.length === 0) return;

    this.loading = true;
    this.results = [];

    const formData = new FormData();
    this.selectedFiles.forEach(file => {
      formData.append('files', file);
    });

    this.http.post<any>(`${this.apiUrl}/upload-invoices`, formData).subscribe({
      next: (response) => {
        console.log('Response:',response);
        this.results = response.analyses;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        console.error(err);
        this.loading = false;
        alert('Error analyzing invoices. Make sure the backend is running.');
      }
    });
  }

  exportExcel() {
    window.open(`${this.apiUrl}/export-excel`, '_blank');
  }
}