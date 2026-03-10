import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export type Category =
  | 'expected_good'
  | 'unexpected_good'
  | 'expected_bad'
  | 'unexpected_bad';

export interface Patient {
  id: number;
  name: string;
  surgical_operation: string;
  classification: Category | null;
}

export interface SaveAssignment {
  patient_id: number;
  category: Category;
}

@Injectable({ providedIn: 'root' })
export class PatientService {
  private readonly apiBase = 'http://localhost:8000';

  constructor(private readonly http: HttpClient) {}

  listPatients(): Observable<Patient[]> {
    return this.http.get<Patient[]>(`${this.apiBase}/patients`);
  }

  saveAssignments(assignments: SaveAssignment[]): Observable<{ updated: number }> {
    return this.http.post<{ updated: number }>(`${this.apiBase}/categorizations`, {
      assignments
    });
  }

  importPatientsCsv(file: File): Observable<{ imported: number }> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post<{ imported: number }>(`${this.apiBase}/patients/import-csv`, formData);
  }
}
