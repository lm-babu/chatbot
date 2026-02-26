import { Component, inject, input, output } from '@angular/core';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';
import { MatDialog } from '@angular/material/dialog';
import { ThemeService } from '../../shared/theme.service';
import { SettingsDialogComponent } from '../settings-dialog/settings-dialog.component';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [MatIconModule, MatButtonModule],
  templateUrl: './navbar.component.html',
  styleUrl: './navbar.component.scss'
})
export class NavbarComponent {
  private dialog = inject(MatDialog);

  sidebarOpen = input<boolean>(true);
  toggleSidebar = output<void>();

  constructor(public theme: ThemeService) {}

  openSettings(): void {
    this.dialog.open(SettingsDialogComponent, { width: '400px' });
  }
}
