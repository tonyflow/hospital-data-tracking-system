import { CdkDragDrop, DragDropModule, moveItemInArray, transferArrayItem } from '@angular/cdk/drag-drop';
import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';

import { Category, Patient, PatientService } from './patient.service';

interface CategoryBucket {
  key: Category;
  title: string;
  patients: Patient[];
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, DragDropModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent implements OnInit {
  isLoading = false;
  saveMessage = '';
  selectedFile: File | null = null;
  unassignedPatients: Patient[] = [];

  readonly categories: CategoryBucket[] = [
    { key: 'expected_good', title: 'Expected Good', patients: [] },
    { key: 'unexpected_good', title: 'Unexpected Good', patients: [] },
    { key: 'expected_bad', title: 'Expected Bad', patients: [] },
    { key: 'unexpected_bad', title: 'Unexpected Bad', patients: [] }
  ];

  constructor(private readonly patientService: PatientService) {}

  ngOnInit(): void {
    this.loadPatients();
  }

  get connectedDropLists(): string[] {
    return ['unassigned-list', ...this.categories.map((bucket) => this.bucketDropId(bucket.key))];
  }

  bucketDropId(category: Category): string {
    return `bucket-${category}`;
  }

  drop(event: CdkDragDrop<Patient[]>): void {
    this.saveMessage = '';
    if (event.previousContainer === event.container) {
      moveItemInArray(event.container.data, event.previousIndex, event.currentIndex);
      return;
    }

    transferArrayItem(
      event.previousContainer.data,
      event.container.data,
      event.previousIndex,
      event.currentIndex
    );
  }

  save(): void {
    const assignments = this.categories.flatMap((bucket) =>
      bucket.patients.map((patient) => ({
        patient_id: patient.id,
        category: bucket.key
      }))
    );

    if (assignments.length === 0) {
      this.saveMessage = 'Drag at least one patient into a category before saving.';
      return;
    }

    this.isLoading = true;
    this.patientService.saveAssignments(assignments).subscribe({
      next: (result) => {
        this.saveMessage = `Saved ${result.updated} patient categorization(s).`;
        this.isLoading = false;
      },
      error: () => {
        this.saveMessage = 'Could not save right now. Please try again.';
        this.isLoading = false;
      }
    });
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.selectedFile = input.files?.[0] ?? null;
  }

  importCsv(): void {
    if (!this.selectedFile) {
      this.saveMessage = 'Choose a CSV file before importing.';
      return;
    }

    this.isLoading = true;
    this.saveMessage = '';

    this.patientService.importPatientsCsv(this.selectedFile).subscribe({
      next: (result) => {
        this.saveMessage = `Imported ${result.imported} patient(s).`;
        this.selectedFile = null;
        this.loadPatients();
      },
      error: () => {
        this.saveMessage = 'Could not import CSV. Check the headers and try again.';
        this.isLoading = false;
      }
    });
  }

  private loadPatients(): void {
    this.isLoading = true;
    this.patientService.listPatients().subscribe({
      next: (patients) => {
        this.unassignedPatients = [];
        this.categories.forEach((bucket) => {
          bucket.patients = [];
        });

        patients.forEach((patient) => {
          const categoryBucket = this.categories.find((bucket) => bucket.key === patient.classification);
          if (categoryBucket) {
            categoryBucket.patients.push(patient);
            return;
          }
          this.unassignedPatients.push(patient);
        });
        this.isLoading = false;
      },
      error: () => {
        this.saveMessage = 'Could not load patients.';
        this.isLoading = false;
      }
    });
  }
}
