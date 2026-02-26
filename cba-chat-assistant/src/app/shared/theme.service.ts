import { Injectable, signal, computed } from '@angular/core';

export type Theme = 'dark' | 'light';

const STORAGE_KEY = 'cba-chat-theme';

@Injectable({ providedIn: 'root' })
export class ThemeService {
  private readonly themeSignal = signal<Theme>(this.initTheme());

  private initTheme(): Theme {
    const theme = this.loadInitialTheme();
    this.applyToDocument(theme);
    return theme;
  }

  readonly theme = computed(() => this.themeSignal());
  readonly isDark = computed(() => this.themeSignal() === 'dark');

  toggle(): void {
    const next: Theme = this.themeSignal() === 'dark' ? 'light' : 'dark';
    this.themeSignal.set(next);
    this.applyToDocument(next);
    localStorage.setItem(STORAGE_KEY, next);
  }

  setTheme(theme: Theme): void {
    this.themeSignal.set(theme);
    this.applyToDocument(theme);
    localStorage.setItem(STORAGE_KEY, theme);
  }

  private loadInitialTheme(): Theme {
    const stored = localStorage.getItem(STORAGE_KEY) as Theme | null;
    if (stored === 'dark' || stored === 'light') return stored;
    return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  private applyToDocument(theme: Theme): void {
    document.documentElement.setAttribute('data-theme', theme);
  }
}
